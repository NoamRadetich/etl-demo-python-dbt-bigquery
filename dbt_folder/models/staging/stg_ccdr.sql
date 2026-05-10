with source as (
    select * from {{ source('economy_raw', 'credit_card_delinquency') }}
),

renamed as (
    select
        Date AS date_,
        credit_card_delinquency_rate AS ccdr
    from source
)

select * from renamed