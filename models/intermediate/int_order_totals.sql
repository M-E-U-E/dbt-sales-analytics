{{ config(materialized='view') }}

select
    o.order_id,
    o.customer_id,
    o.status,
    o.ordered_at,
    o.updated_at,
    sum(oi.quantity * oi.unit_price) as order_total
from {{ ref('stg_orders') }} o
left join {{ ref('stg_order_items') }} oi
    on o.order_id = oi.order_id
group by
    o.order_id,
    o.customer_id,
    o.status,
    o.ordered_at,
    o.updated_at