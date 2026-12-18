-- Every order's order_total must equal the sum of its line item totals.
with
order_totals as (
    select
        order_id,
        order_total
    from {{ ref('fct_orders') }}
),
line_totals as (
    select
        order_id,
        sum(line_total) as line_total
    from {{ ref('fct_order_items') }}
    group by order_id
)
select
    o.order_id,
    o.order_total,
    l.line_total
from order_totals o
left join line_totals l using (order_id)
where l.line_total is null
   or o.order_total != l.line_total
