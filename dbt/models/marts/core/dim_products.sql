{{ config(
    materialized='table',
    contract={
        'enforced': true,
        'columns': {
            'product_id': 'integer',
            'name': 'text',
            'category': 'text',
            'unit_price': 'numeric',
            'updated_at': 'timestamp'
        }
    }
) }}

select
    product_id,
    name,
    category,
    unit_price,
    updated_at
from {{ ref('int_products') }}