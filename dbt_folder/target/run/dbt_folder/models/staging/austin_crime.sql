

  create or replace view `connection-123`.`economy_crime_dev_staging`.`austin_crime`
  OPTIONS()
  as with source as (
    select * from `connection-123`.`economy_crime_raw`.`austin_crime`
),

renamed as (
    select
        unique_key,
        description,
        primary_type,
        timestamp,
        date_,
        year
    from source
)

select * from renamed;

