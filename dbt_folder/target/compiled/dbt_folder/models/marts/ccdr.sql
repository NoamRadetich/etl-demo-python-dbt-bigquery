

with staging as (
    select * from `connection-123`.`economy_crime_dev_staging`.`stg_ccdr`
)

select
    date_,
    ccdr
from staging


    where date_ not in (select date_ from `connection-123`.`economy_crime_dev_marts`.`ccdr`)
