-- owner: identity
DELETE FROM owner_session;

-- owner: operations
-- 006 never saved a binding or the opening and comparison inputs.
-- Keep the source offline instead of inventing those facts during upgrade.
DO $$
BEGIN
 IF EXISTS (SELECT FROM refresh WHERE state IN ('running','paused','complete'))
    OR EXISTS (SELECT FROM observed_revision WHERE scope='spot')
    OR EXISTS (SELECT FROM staged_page WHERE run_id IN
               (SELECT id FROM refresh WHERE state<>'failed')) THEN
   RAISE EXCEPTION 'Unverified 006 spot history. Preserve the original offline for forward repair.';
 END IF;
END $$;
ALTER TABLE refresh ADD COLUMN gap jsonb;

-- owner: market_data
ALTER TABLE instrument ADD COLUMN eligibility text NOT NULL DEFAULT 'unverified',
 ADD COLUMN pricing text NOT NULL DEFAULT 'unavailable',
 ADD COLUMN route text NOT NULL DEFAULT 'disabled',
 ADD COLUMN terms jsonb;
UPDATE instrument SET eligibility='restricted' WHERE capability='restricted';
UPDATE instrument SET eligibility='synthetic', terms=
 '{"pair":"COINUSD","base":"COIN","quote":"USD","lot":"0.00000001","tick":"0.01","status":"online","account":"synthetic-spot","revision":1}'
 WHERE id='fixture:large-coin';

-- Serialize publication with capability edits without granting catalogue writes.
CREATE FUNCTION hold_product(key text) RETURNS SETOF instrument
 LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
 SELECT * FROM public.instrument WHERE id=key FOR SHARE
$$;
REVOKE ALL ON FUNCTION hold_product(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION hold_product(text) TO ami_worker;

-- owner: portfolio
CREATE TABLE observation_input (
 run_id uuid PRIMARY KEY REFERENCES refresh,
 evidence jsonb NOT NULL
);
GRANT SELECT,INSERT ON observation_input TO ami_worker;
ALTER TABLE staged_page ADD COLUMN restart boolean NOT NULL DEFAULT false,
 DROP CONSTRAINT staged_page_pkey,
 ADD PRIMARY KEY (run_id,feed,restart,cursor_in);

-- owner: operations
UPDATE schema_revision SET version=7 WHERE version=6;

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
WHERE s.version=7 AND (SELECT count(*) FROM schema_revision)=1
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
