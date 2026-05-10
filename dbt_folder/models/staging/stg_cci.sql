with source as (
    select * from {{ source('economy_raw', 'consumer_confidence_index') }}
),

renamed as (
    select
        Date AS date_,
        consumer_confidence_index AS cci
    from source
)

select * from renamed