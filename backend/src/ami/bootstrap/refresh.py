"""Compose a recorded reader with short, claim-fenced transactions."""

from uuid import uuid4

from ami.modules.market_data.infrastructure import Catalogue
from ami.modules.operations.infrastructure import Refreshes
from ami.modules.portfolio.application import (
    AccountObservationReader,
    CursorExpired,
    Interrupted,
    check_product,
    check_scope,
    download,
    reconcile,
)
from ami.modules.portfolio.infrastructure import Observations, RecordedKraken
from ami.modules.portfolio.public import OBSERVATION
from ami.shared import Refused, utcnow
from ami.workflows import publish_spot


def pages(config, job, clock, reader, feed):
    with config.open() as db:
        store = Observations(db)
        staged = store.pages(job["id"], feed)
        scope = store.inputs(job["id"])["scope"]

    def save(record):
        with config.open() as db:
            Refreshes(db, OBSERVATION).validate(job, clock)
            Observations(db).stage(job["id"], feed, record)

    return download(reader, feed, scope, staged, save, clock)


def run_refresh(config, clock=utcnow, factory=RecordedKraken, worker=None):
    with config.open() as db:
        job = Refreshes(db, OBSERVATION).claim(clock(), worker or uuid4())
        if not job:
            return
        prior = Observations(db).view(job["base"])["spot"]

    def reserve():
        with config.open() as db:
            jobs = Refreshes(db, OBSERVATION)
            jobs.validate(job, clock)
            return jobs.reserve(clock())

    gap = None
    try:
        scenario = job["scenario"]
        if scenario == "interrupt" and job["generation"] > 1:
            scenario = "normal"
        reader: AccountObservationReader = factory(bool(prior), scenario, reserve)
        scope = reader.inspect()
        check_scope(scope)
        with config.open() as db:
            check_product(Catalogue(db).hold(scope["instrument"]), scope)
        evidence = reader.snapshot(scope)
        with config.open() as db:
            Refreshes(db, OBSERVATION).validate(job, clock)
            Observations(db).pin(job["id"], evidence)

        trades = pages(config, job, clock, reader, "trades")
        fees = pages(config, job, clock, reader, "fees")
        if reader.snapshot(scope) != evidence or reader.inspect() != scope:
            raise Refused("Source capability or comparison changed")
        facts = reconcile(prior, evidence, trades, fees)
        with config.open() as db:
            publish_spot(
                Observations(db),
                Refreshes(db, OBSERVATION),
                job,
                clock,
                facts,
                lambda: check_product(Catalogue(db).hold(scope["instrument"]), scope),
            )
        return
    except Interrupted:
        state, reason = "paused", "Ledger page interrupted. Resume to finish comparison."
    except Refused as exc:
        state, reason = "failed", exc.reason
        gap = getattr(exc, "gap", None)
    except KeyError, TypeError, ValueError, AttributeError, CursorExpired:
        state, reason = "failed", "Malformed recorded response"
    try:
        with config.open() as db:
            Refreshes(db, OBSERVATION).finish(job, state, clock, reason=reason, gap=gap)
    except Refused:
        # Expired or replaced. No outcome belongs to the old claimant.
        return
