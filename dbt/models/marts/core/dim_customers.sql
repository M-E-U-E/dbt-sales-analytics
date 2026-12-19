{{ config(
    materialized='table',
    contract={
        'enforced': true,
        'columns': {
            'customer_id': 'integer',
            'name': 'text',
            'email': 'text',
            'city': 'text',
            'created_at': 'timestamp',
            'updated_at': 'timestamp'
        }
    }
) }}

select
    customer_id,
    name,
    email,
    city,
    created_at,
    updated_at
from {{ ref('int_customers') }}