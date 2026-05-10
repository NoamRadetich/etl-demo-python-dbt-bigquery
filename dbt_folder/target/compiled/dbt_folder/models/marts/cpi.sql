

with staging as (
    select * from `connection-123`.`economy_crime_dev_staging`.`stg_cpi`
)

select
    date_,
    cpi
from staging


    where date_ not in (select date_ from `connection-123`.`economy_crime_dev_marts`.`cpi`)
