{{ config(materialized='table') }}

select
    customer_id,
    name,
    email,
    city,
    created_at,
    updated_at
from {{ ref('stg_customers') }}