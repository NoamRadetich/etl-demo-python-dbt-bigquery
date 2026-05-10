
  
    

    create or replace table `connection-123`.`economy_crime_dev_marts`.`energy_consume`
      
    partition by date_
    

    
    OPTIONS(
      description="""Mart US daily energy consumption"""
    )
    as (
      

with staging as (
    select * from `connection-123`.`economy_crime_dev_staging`.`stg_energy_consume`
)

select
    date_,
    timezone,
    reading,
    value_units
from staging


    );
  