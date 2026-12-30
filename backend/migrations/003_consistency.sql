-- owner: portfolio
-- Acquire the same row protection as book_id's foreign key before locking a session.
-- The API has no UPDATE privilege on books. No caller-supplied SQL or search path.
CREATE FUNCTION public.hold_book_key(target uuid) RETURNS boolean
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
  SELECT EXISTS (SELECT 1 FROM public.book WHERE id = target FOR KEY SHARE)
$$;
REVOKE ALL ON FUNCTION public.hold_book_key(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.hold_book_key(uuid) TO ami_api;

-- owner: identity
DELETE FROM owner_session; -- previews cascade, historical receipts and audit remain

-- owner: operations
CREATE UNIQUE INDEX one_consumption ON receipt(preview_id) WHERE preview_id IS NOT NULL;
ALTER TABLE pulse ADD COLUMN boundary_count bigint NOT NULL DEFAULT 0 CHECK(boundary_count >= 0);
UPDATE pulse SET boundary_count=(SELECT count(*) FROM worker_boundary);
ALTER TABLE schema_revision ADD COLUMN legacy_seen timestamptz,
  ADD COLUMN legacy_gap_start timestamptz, ADD COLUMN legacy_gap_end timestamptz;
UPDATE schema_revision SET version=3,
  legacy_seen=(SELECT previous_seen FROM worker_boundary ORDER BY id LIMIT 1);
-- A v1 pulse can precede the first v2 restart. Retain a preceding gap only
-- when the first observed boundary independently identifies that prefix.
UPDATE schema_revision SET legacy_gap_start=p.gap_start, legacy_gap_end=p.gap_end
 FROM pulse p WHERE legacy_seen IS NOT NULL AND p.gap_end<=legacy_seen;

-- A valid chain starts at sign-in. Each following fact must agree with the
-- immediately preceding fact, including changes back to an earlier book.
CREATE OR REPLACE VIEW control_history AS
WITH events AS (
  SELECT a.*, lag(event) OVER w AS prior, lag(book_id) OVER w AS prior_book,
    lag(context_version) OVER w AS prior_version, lag(authenticated) OVER w AS prior_auth
  FROM audit a WHERE session_id IS NOT NULL
  WINDOW w AS (PARTITION BY session_id ORDER BY seq)
), transitions AS (
  SELECT r.*, a.seq, a.session_id, a.authenticated, a.at_time, a.issued, a.expires,
    lag(a.seq) OVER w AS prior_seq, lag(r.operation) OVER w AS prior_op
  FROM receipt r LEFT JOIN audit a
    ON a.reference=r.id AND a.event=r.operation AND a.actor='owner'
  WINDOW w AS (ORDER BY r.generation)
)
SELECT s.deployment, count(t.id) AS generation,
  coalesce((array_agg(t.operation ORDER BY t.generation DESC))[1]='stop',false) AS stopped
FROM schema_revision s LEFT JOIN transitions t ON true
WHERE s.version=3 AND (SELECT count(*) FROM schema_revision)=1
  AND (SELECT count(*) FROM audit WHERE event='bootstrap')=1
  AND EXISTS(SELECT 1 FROM audit WHERE event='bootstrap' AND reference=s.deployment AND actor='owner')
  AND NOT EXISTS (
    SELECT 1 FROM events WHERE (
      actor='owner' AND book_id IS NOT NULL AND authenticated IS NOT NULL
      AND authenticated<=at_time AND at_time<authenticated+interval '8 hours'
      AND CASE WHEN event='sign-in' THEN
        prior IS NULL AND context_version=1 AND reference=book_id
      ELSE
        prior IS NOT NULL AND prior<>'sign-out' AND authenticated=prior_auth
        AND CASE WHEN event='select' THEN
          context_version=prior_version+1 AND reference=book_id
        ELSE event IN ('stop','release','sign-out') AND context_version=prior_version
          AND book_id=prior_book AND (event<>'sign-out' OR reference=book_id)
        END
      END
    ) IS NOT TRUE
  )
GROUP BY s.deployment,s.legacy_through
HAVING count(t.id)=count(t.seq)
  AND count(t.id)=(SELECT count(*) FROM audit WHERE event IN ('stop','release'))
  AND count(t.preview_id)=count(DISTINCT t.preview_id)
  AND count(t.id)=coalesce(max(t.generation),0) AND coalesce(min(t.generation),1)=1
  AND s.legacy_through BETWEEN 0 AND count(t.id)
  AND bool_and(t.id IS NULL OR (
    t.deployment=s.deployment
    AND (t.generation=1 OR t.seq>t.prior_seq)
    AND (t.operation='stop' OR t.prior_op IS NOT DISTINCT FROM 'stop')
    AND CASE WHEN t.generation<=s.legacy_through THEN t.session_id IS NULL
        ELSE t.session_id IS NOT NULL AND
          CASE WHEN t.operation='stop' THEN t.issued IS NULL AND t.expires IS NULL
          ELSE t.issued IS NOT NULL AND t.expires IS NOT NULL
            AND t.authenticated<=t.issued AND t.issued<=t.at_time AND t.at_time<t.expires
            AND t.expires<=t.authenticated+interval '10 minutes'
            AND t.expires<=t.issued+interval '2 minutes'
          END
        END
  ) IS TRUE);
