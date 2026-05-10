

  create or replace view `connection-123`.`economy_crime_dev_staging`.`stg_cci`
  OPTIONS(
      description="""Staged CCI data"""
    )
  as with source as (
    select * from `connection-123`.`economy_raw`.`consumer_confidence_index`
),

renamed as (
    select
        Date AS date_,
        consumer_confidence_index AS cci
    from source
)

select * from renamed;

