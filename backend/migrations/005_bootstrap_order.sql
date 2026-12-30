-- owner: identity
-- Invalidate transient authority. The FK also removes pending policy previews.
DELETE FROM owner_session;

-- owner: operations
-- Keep grants, the inherited prefix, and all original evidence in place.
UPDATE schema_revision SET version=5 WHERE version=4;

-- Order across sessions by generation and sequence only. Within a session,
-- a review requires all earlier recorded facts and no intervening clock reversal.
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
WHERE s.version=5 AND (SELECT count(*) FROM schema_revision)=1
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
