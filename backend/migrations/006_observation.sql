-- owner: identity
DELETE FROM owner_session;

-- owner: market_data
CREATE TABLE instrument (
 id text PRIMARY KEY, kind text NOT NULL, alias text NOT NULL, capability text NOT NULL,
 UNIQUE(kind,alias)
);
INSERT INTO instrument VALUES
 ('fixture:large-coin','crypto','COIN','recorded spot'),
 ('fixture:protected-share','stock','TECH','statement only'),
 ('fixture:tech-fund','etf','FUND','statement only'),
 ('fixture:token','token','TECH','restricted'),
 ('fixture:restricted','crypto','OTHER','unverified');
GRANT SELECT ON instrument TO ami_api,ami_worker;

-- owner: portfolio
INSERT INTO book VALUES ('02000000-0000-4000-8000-000000000002','Synthetic observation');
CREATE TABLE observation (
 book_id uuid PRIMARY KEY REFERENCES book CHECK(book_id='02000000-0000-4000-8000-000000000002'),
 revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0)
);
INSERT INTO observation(book_id) SELECT id FROM book WHERE label='Synthetic observation';
CREATE TABLE observed_revision (
 book_id uuid REFERENCES observation, revision bigint NOT NULL CHECK(revision>0),
 scope text NOT NULL CHECK(scope IN ('spot','statement')), evidence jsonb NOT NULL,
 source_id uuid NOT NULL UNIQUE, published timestamptz NOT NULL,
 PRIMARY KEY(book_id,revision)
);
CREATE TABLE statement_preview (
 id uuid PRIMARY KEY, book_id uuid NOT NULL REFERENCES observation, session_id uuid NOT NULL,
 context_version bigint NOT NULL, base bigint NOT NULL, issued timestamptz NOT NULL,
 expires timestamptz NOT NULL, evidence jsonb NOT NULL
);
GRANT SELECT ON observation,observed_revision TO ami_api,ami_worker;
GRANT UPDATE(revision) ON observation TO ami_api,ami_worker;
GRANT INSERT ON observed_revision TO ami_api,ami_worker;
GRANT SELECT,INSERT ON statement_preview TO ami_api;

-- owner: operations
CREATE TABLE refresh (
 seq bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
 id uuid PRIMARY KEY, book_id uuid NOT NULL REFERENCES observation, base bigint NOT NULL,
 scenario text NOT NULL CHECK(scenario IN ('normal','interrupt','missing','excess','unknown','paid','malformed','unsupported','liability','vanished','alias','rate','cursor','provider','rotated')),
 started timestamptz NOT NULL,
 state text NOT NULL CHECK(state IN ('queued','running','paused','failed','complete')),
 claimant uuid, generation bigint NOT NULL DEFAULT 0, deadline timestamptz,
 reason text, result bigint, finished timestamptz,
 FOREIGN KEY(book_id,result) REFERENCES observed_revision,
 CHECK((state='running')=(deadline IS NOT NULL AND claimant IS NOT NULL)),
 CHECK((state='complete')=(result IS NOT NULL)),
 CHECK((state IN ('failed','complete'))=(finished IS NOT NULL)),
 CHECK(base>=0 AND generation>=0)
);
CREATE UNIQUE INDEX refresh_active ON refresh(book_id) WHERE state IN ('queued','running','paused');
CREATE TABLE account_receipt (
 id uuid PRIMARY KEY, book_id uuid NOT NULL REFERENCES observation, session_id uuid NOT NULL,
 context_version bigint NOT NULL, terms text NOT NULL, outcome jsonb NOT NULL, created timestamptz NOT NULL
);
CREATE UNIQUE INDEX one_preview_receipt ON account_receipt(terms) WHERE terms LIKE 'confirm:%';
CREATE TABLE read_budget (
 source text PRIMARY KEY, nonce bigint NOT NULL, window_start timestamptz NOT NULL, used int NOT NULL
);
GRANT SELECT,INSERT ON refresh TO ami_api;
GRANT UPDATE(state,reason) ON refresh TO ami_api;
GRANT SELECT,UPDATE ON refresh TO ami_worker;
GRANT SELECT,INSERT ON account_receipt TO ami_api;
GRANT SELECT,INSERT,UPDATE ON read_budget TO ami_worker;

-- owner: portfolio
CREATE TABLE staged_page (
 run_id uuid REFERENCES refresh, feed text NOT NULL CHECK(feed IN ('TradesHistory','Ledgers')), cursor_in text NOT NULL,
 cursor_out text, facts jsonb NOT NULL, received timestamptz NOT NULL,
 PRIMARY KEY(run_id,feed,cursor_in)
);
GRANT SELECT,INSERT ON staged_page TO ami_worker;

-- owner: operations
UPDATE schema_revision SET version=6 WHERE version=5;

-- Preserve the 005 history checks with the new schema version.
CREATE OR REPLACE VIEW control_history AS
WITH events AS (
  SELECT a.*, lag(event) OVER w AS prior, lag(book_id) OVER w AS prior_book,
    lag(context_version) OVER w AS prior_version, lag(authenticated) OVER w AS prior_auth,
    max(at_time) OVER (w ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prior_time,
    max(seq) FILTER (WHERE event='release') OVER (PARTITION BY session_id) AS last_release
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
WHERE s.version=6 AND (SELECT count(*) FROM schema_revision)=1
  AND (SELECT count(*) FROM audit WHERE event='bootstrap')=1
  AND EXISTS(SELECT 1 FROM audit WHERE event='bootstrap' AND reference=s.deployment
             AND actor='owner' AND seq=(SELECT min(seq) FROM audit))
  AND NOT EXISTS (
    SELECT 1 FROM events WHERE (
      actor='owner' AND book_id IS NOT NULL AND authenticated IS NOT NULL
      AND (event<>'release' OR issued>=prior_time)
      AND (last_release IS NULL OR seq>=last_release OR prior IS NULL OR at_time>=prior_time)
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
