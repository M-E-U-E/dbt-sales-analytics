-- Daily revenue must equal revenue from completed orders only.
with
mart as (
    select
        revenue_date,
        daily_revenue
    from {{ ref('mart_daily_revenue') }}
),
completed as (
    select
        ordered_at::date as revenue_date,
        sum(order_total) as completed_revenue
    from {{ ref('fct_orders') }}
    where status = 'completed'
    group by ordered_at::date
)
select
    m.revenue_date,
    m.daily_revenue,
    c.completed_revenue
from mart m
left join completed c using (revenue_date)
where c.completed_revenue is null
   or m.daily_revenue != c.completed_revenue
