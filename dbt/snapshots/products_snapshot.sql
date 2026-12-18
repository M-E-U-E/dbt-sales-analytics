{% snapshot products_snapshot %}

{{
    config(
        target_schema='snapshots',
        unique_key='product_id',
        strategy='timestamp',
        updated_at='updated_at',
    )
}}

select
    product_id,
    name,
    category,
    unit_price,
    updated_at
from {{ source('raw', 'products') }}

{% endsnapshot %}