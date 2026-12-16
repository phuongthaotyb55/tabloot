WITH snapshots AS (
    SELECT *
    FROM {{ ref('stg_snapshots') }}
),
lag_snapshots AS (
    SELECT
        snapshots.*,
        LAG(checked_at,1) OVER(PARTITION BY venue_id, slot_date, slot_time, party_size ORDER BY checked_at ASC) AS lag_1_checked_at
    FROM snapshots
),
gap_between_snapshots AS (
    SELECT
        lag_snapshots.*,
        (CASE WHEN lag_1_checked_at IS NULL
                OR (checked_at - lag_1_checked_at) > INTERVAL '45 minutes' 
                THEN 1 ELSE 0 END) AS flagged_gap_between_snapshots
    FROM lag_snapshots
),
numbered_openings AS (
    SELECT
        gap_between_snapshots.*,
        SUM(flagged_gap_between_snapshots) OVER(PARTITION BY venue_id, slot_date, slot_time, party_size ORDER BY checked_at ASC) AS opnening_number
    FROM gap_between_snapshots
),
final AS (
    SELECT
        venue_id,
        slot_date,
        slot_time,
        party_size,
        opnening_number,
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
        opnening_number
)

SELECT *
FROM final