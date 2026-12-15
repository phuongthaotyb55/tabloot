WITH checks AS (
    SELECT *
    FROM {{ ref('stg_checks') }}
),
venues AS (
    SELECT *
    FROM {{ ref('stg_venues') }}
),
final AS (
    SELECT 
        checks.check_id,
        checks.checked_at,
        checks.venue_id,
        venues.venue_name, 
        venues.platform,
        checks.slot_date,
        checks.party_size,
        checks.status,
        checks.slot_count,
        checks.error_message,
        (CASE WHEN checks.status = 'error' THEN TRUE ELSE FALSE END) AS is_error,
        (CASE WHEN checks.status = 'ok' AND checks.slot_count = 0 THEN TRUE ELSE FALSE END) AS is_fully_booked,
        (checks.slot_date - checks.checked_at::date) AS days_ahead
    FROM checks 
    LEFT JOIN venues 
        ON checks.venue_id = venues.venue_id
)

SELECT *
FROM final