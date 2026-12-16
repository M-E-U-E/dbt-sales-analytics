{{ config(materialized='view') }}

with ranked as (
    select
        customer_id,
        trim(name) as name,
        lower(trim(email)) as email,
        trim(city) as city,
        created_at,
        updated_at,
        row_number() over (partition by customer_id order by updated_at desc) as rn
    from {{ source('raw', 'customers') }}
)
select
    customer_id,
    name,
    email,
    city,
    created_at,
    updated_at
from ranked
where rn = 1