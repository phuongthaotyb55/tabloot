WITH snapshots AS (
    SELECT *
    FROM {{ ref('stg_snapshots') }}
),
successful_checks AS (
    SELECT
        check_id,
        ROW_NUMBER() OVER(PARTITION BY venue_id, slot_date, party_size ORDER BY checked_at, check_id) AS check_number
    FROM {{ ref('stg_checks') }}
    WHERE status = 'ok'
),
numbered_snapshots AS (
    SELECT
        snapshots.*,
        successful_checks.check_number
    FROM snapshots
    LEFT JOIN successful_checks
        ON snapshots.check_id = successful_checks.check_id
),
lag_snapshots AS (
    SELECT
        numbered_snapshots.*,
        LAG(checked_at) OVER(PARTITION BY venue_id, slot_date, slot_time, party_size ORDER BY checked_at, snapshot_id) AS lag_1_checked_at,
        LAG(check_number) OVER(PARTITION BY venue_id, slot_date, slot_time, party_size ORDER BY checked_at, snapshot_id) AS lag_1_check_number
    FROM numbered_snapshots
),
gap_between_snapshots AS (
    SELECT
        lag_snapshots.*,
        CASE
            WHEN lag_1_checked_at IS NULL THEN 1
            WHEN check_number - lag_1_check_number > 1 THEN 1
            WHEN check_number - lag_1_check_number <= 1 THEN 0
            WHEN (checked_at AT TIME ZONE 'Europe/London')::date > (lag_1_checked_at AT TIME ZONE 'Europe/London')::date
                AND checked_at - lag_1_checked_at <= INTERVAL '8 hours 20 minutes' THEN 0
            WHEN checked_at - lag_1_checked_at > INTERVAL '45 minutes' THEN 1
            ELSE 0
        END AS flagged_gap_between_snapshots
    FROM lag_snapshots
),
numbered_openings AS (
    SELECT
        gap_between_snapshots.*,
        SUM(flagged_gap_between_snapshots) OVER(PARTITION BY venue_id, slot_date, slot_time, party_size ORDER BY checked_at, snapshot_id) AS opening_number
    FROM gap_between_snapshots
),
final AS (
    SELECT
        venue_id,
        slot_date,
        slot_time,
        party_size,
        opening_number,
        MIN(checked_at) AS opened_at,
        MAX(checked_at)  AS last_seen_at,
        ROUND(EXTRACT(EPOCH FROM MAX(checked_at) - MIN(checked_at))/60, 2) AS open_minutes,
        COUNT(*) AS sightings,
        COUNT(DISTINCT checked_at) AS check_runs
    FROM numbered_openings
    GROUP BY 
        venue_id,
        slot_date,
        slot_time,
        party_size,
        opening_number
)

SELECT *
FROM final