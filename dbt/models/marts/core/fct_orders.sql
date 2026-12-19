{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='delete+insert',
    on_schema_change='fail',
    contract={
        'enforced': true,
        'columns': {
            'order_id': 'integer',
            'customer_id': 'integer',
            'status': 'text',
            'ordered_at': 'timestamp',
            'updated_at': 'timestamp',
            'order_total': 'numeric'
        }
    }
) }}

with base as (
    select
        o.order_id,
        o.customer_id,
        o.status,
        o.ordered_at,
        o.updated_at,
        sum(oi.line_total) as order_total
    from {{ ref('int_order_totals') }} o
    join {{ ref('int_order_items') }} oi
        on o.order_id = oi.order_id
    {% if is_incremental() %}
    where o.updated_at >= (select max(updated_at) from {{ this }})
    {% endif %}
    group by
        o.order_id,
        o.customer_id,
        o.status,
        o.ordered_at,
        o.updated_at
)
select * from base