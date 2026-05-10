

  create or replace view `connection-123`.`economy_crime_dev_staging`.`stg_cpi`
  OPTIONS(
      description="""Staged CPI data"""
    )
  as with source as (
    select * from `connection-123`.`economy_raw`.`cpi`
),

renamed as (
    select
        Date AS date_,
        CPI AS cpi
    from source
)

select * from renamed;

