with source as (
    select * from `connection-123`.`economy_raw`.`energy_consumption`
),

renamed as (
    select
        period AS date_,
        timezone,
        round(value, 2) as reading,
        value_units

    from source
)

select * from renamed