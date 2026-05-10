

  create or replace view `connection-123`.`economy_crime_dev_staging`.`stg_energy_consume`
  OPTIONS(
      description="""Staged data for US energy consumption"""
    )
  as with source as (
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

select * from renamed;

