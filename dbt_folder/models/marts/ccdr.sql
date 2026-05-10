{{ config(
    materialized='incremental',
    unique_key='date_',
    on_schema_change='fail',
    partition_by={
        "field": "date_",
        "data_type": "date",
        "granularity": "month"
    }
) }}

with staging as (
    select * from {{ ref('stg_ccdr') }}
)

select
    date_,
    ccdr
from staging

{% if is_incremental() %}
    where date_ not in (select date_ from {{ this }})
{% endif %}