{{ config(
    materialized='incremental',
    unique_key='date_',
    on_schema_change='fail',
    partition_by={
        "field": "date_",
        "data_type": "date",
        "granularity": "day"
    }
) }}

with staging as (
    select * from {{ ref('stg_energy_consume') }}
)

select
    date_,
    timezone,
    reading,
    value_units
from staging

{% if is_incremental() %}
    where date_ not in (select date_ from {{ this }})
{% endif %}