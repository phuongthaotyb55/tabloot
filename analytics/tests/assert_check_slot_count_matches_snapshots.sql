WITH checks AS (
    SELECT 
        check_id,
        slot_count
    FROM {{ ref('stg_checks') }}
),
snapshots AS (
    SELECT
        check_id,
        COUNT(snapshot_id) AS snapshot_count
    FROM {{ ref('stg_snapshots') }}
    GROUP BY check_id
),
joinedtable AS (
    SELECT 
        *
    FROM checks AS c
    LEFT JOIN  snapshots AS s
        ON c.check_id = s.check_id
    WHERE c.slot_count != COALESCE(s.snapshot_count, 0) 
)
SELECT * FROM joinedtable