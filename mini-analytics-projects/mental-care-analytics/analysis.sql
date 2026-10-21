-- Median wait should be calculated with a percentile function in PostgreSQL.
SELECT region, urgency, COUNT(*) AS referrals, ROUND(AVG(wait_days), 1) AS avg_wait_days
FROM referrals r JOIN patients p USING (patient_id)
GROUP BY region, urgency ORDER BY region, urgency;

SELECT channel, COUNT(*) AS sessions,
       ROUND(100.0 * AVG(CASE WHEN attended THEN 1.0 ELSE 0.0 END), 1) AS attendance_rate_pct
FROM sessions GROUP BY channel ORDER BY sessions DESC;

WITH scored AS (
  SELECT referral_id,
         FIRST_VALUE(wellbeing_score) OVER (PARTITION BY referral_id ORDER BY session_date) AS first_score,
         FIRST_VALUE(wellbeing_score) OVER (PARTITION BY referral_id ORDER BY session_date DESC) AS last_score
  FROM sessions WHERE attended = 1
)
SELECT ROUND(AVG(first_score - last_score), 2) AS avg_score_improvement
FROM (SELECT DISTINCT referral_id, first_score, last_score FROM scored);

