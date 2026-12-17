WITH source AS (
    SELECT *
    FROM {{ source('tabloot', 'snapshots') }}
),
renamed AS (
    SELECT
        id AS snapshot_id,
        check_id,
        venue_id,
        slot_date,
        slot_time,
        party_size,
        time_checked AS checked_at
    FROM source
)

SELECT
   *
FROM renamed