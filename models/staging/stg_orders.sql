{{ config(materialized='view') }}

select
    order_id,
    customer_id,
    lower(trim(status)) as status,
    ordered_at,
    updated_at
from {{ source('raw', 'orders') }}