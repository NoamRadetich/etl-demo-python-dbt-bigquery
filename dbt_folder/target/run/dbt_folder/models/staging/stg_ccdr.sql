

  create or replace view `connection-123`.`economy_crime_dev_staging`.`stg_ccdr`
  OPTIONS(
      description="""Staged CCDR data"""
    )
  as with source as (
    select * from `connection-123`.`economy_raw`.`credit_card_delinquency`
),

renamed as (
    select
        Date AS date_,
        credit_card_delinquency_rate AS ccdr
    from source
)

select * from renamed;

