{{ config(materialized='table') }}

select
    ordered_at::date as revenue_date,
    sum(order_total) as daily_revenue,
    count(distinct order_id) as order_count,
    count(distinct customer_id) as customer_count
from {{ ref('fct_orders') }}
where status != 'cancelled'
group by ordered_at::date
order by revenue_date