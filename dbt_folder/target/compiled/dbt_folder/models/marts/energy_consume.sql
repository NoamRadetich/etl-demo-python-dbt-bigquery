

with staging as (
    select * from `connection-123`.`economy_crime_dev_staging`.`stg_energy_consume`
)

select
    date_,
    timezone,
    reading,
    value_units
from staging


    where date_ not in (select date_ from `connection-123`.`economy_crime_dev_marts`.`energy_consume`)
