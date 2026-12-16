{{ config(materialized='view') }}

select
    product_id,
    trim(name) as name,
    trim(category) as category,
    unit_price,
    updated_at
from {{ source('raw', 'products') }}