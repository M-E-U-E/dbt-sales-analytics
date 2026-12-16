{{ config(materialized='table') }}

select
    product_id,
    name,
    category,
    unit_price,
    updated_at
from {{ ref('stg_products') }}