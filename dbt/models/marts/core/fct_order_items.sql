{{ config(
    materialized='table',
    contract={
        'enforced': true,
        'columns': {
            'order_item_id': 'integer',
            'order_id': 'integer',
            'product_id': 'integer',
            'quantity': 'integer',
            'unit_price': 'numeric',
            'line_total': 'numeric',
            'ordered_at': 'timestamp'
        }
    }
) }}

select
    oi.order_item_id,
    oi.order_id,
    oi.product_id,
    oi.quantity,
    oi.unit_price,
    oi.line_total,
    o.ordered_at
from {{ ref('int_order_items') }} oi
join {{ ref('int_order_totals') }} o
    on oi.order_id = o.order_id