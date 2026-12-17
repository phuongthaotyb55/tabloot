WITH source AS (
    SELECT *
    FROM {{ source('tabloot', 'checks') }}
),
renamed AS(
    SELECT
        id AS check_id,
        venue_id,
        slot_date,
        party_size,
        status,
        slot_count,
        error AS error_message,
        checked_at
    FROM source
)

SELECT *
FROM renamed