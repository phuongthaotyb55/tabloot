WITH totals AS (
    SELECT (SELECT COUNT(*) FROM {{ref('fct_checks')}})              AS fct_rows,
           (SELECT SUM(total_checks) FROM {{ ref('mart_venue_daily')}}) AS daily_total
)
SELECT * FROM totals WHERE fct_rows IS DISTINCT FROM daily_total