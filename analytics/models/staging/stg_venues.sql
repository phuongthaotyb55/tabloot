WITH source AS(
    SELECT *
    FROM {{ source('tabloot','venues') }}
),
renamed AS(
    SELECT 
        id AS venue_id,
        name AS venue_name,
        platform,
        external_id 
    FROM source
)

SELECT *
FROM renamed 