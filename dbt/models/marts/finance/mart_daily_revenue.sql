{{ config(
    materialized='table',
    contract={
        'enforced': true,
        'columns': {
            'revenue_date': 'date',
            'daily_revenue': 'numeric',
            'order_count': 'bigint',
            'customer_count': 'bigint'
        }
    }
) }}

select
    ordered_at::date as revenue_date,
    sum(order_total) as daily_revenue,
    count(distinct order_id) as order_count,
    count(distinct customer_id) as customer_count
from {{ ref('fct_orders') }}
where status = 'completed'
group by ordered_at::date
order by revenue_date