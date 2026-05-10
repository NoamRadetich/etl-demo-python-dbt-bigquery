with source as (
    select * from {{ source('economy_raw', 'cpi') }}
),

renamed as (
    select
        Date AS date_,
        CPI AS cpi
    from source
)

select * from renamed