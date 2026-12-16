WITH checks AS (
    SELECT *
    FROM {{ ref('fct_checks') }}
),
daily AS (
    SELECT 
        venue_id,
        venue_name,
        platform,
        (checked_at AT TIME ZONE 'Europe/London')::date  AS check_date,
        COUNT(*) AS total_checks,
        SUM(CASE WHEN status = 'ok' THEN 1 ELSE 0 END) AS ok_checks,
        SUM(CASE WHEN is_error IS TRUE THEN 1 ELSE 0 END) AS error_checks,
        SUM(CASE WHEN is_fully_booked IS TRUE THEN 1 ELSE 0 END) AS fully_booked_checks,
        SUM(slot_count) AS slots_seen,
        MIN(checked_at) AS first_checked_at,
        MAX(checked_at ) AS last_checked_at
    FROM checks
    GROUP BY
        venue_id,
        venue_name,
        platform,
        check_date
),
final AS (
    SELECT
        daily.*,
        ROUND(error_checks::numeric / NULLIF(total_checks ,0), 3) AS error_rate,
        ROUND(fully_booked_checks::numeric/ NULLIF(ok_checks,0), 3) AS fully_booked_rate
    FROM daily
)

SELECT *
FROM final