import pandas as pd
from google.cloud import bigquery
from typing import TypedDict
from pandas import DataFrame
import logging
from fredapi import Fred
from tenacity import retry, stop_after_attempt, wait_exponential, before_sleep_log
import requests


class TransactionFetchResult(TypedDict):
    dataframe: DataFrame
    bytes_processed: int


class SchemaField(TypedDict):
    name: str
    type: str
    description: str


class RunEtl(TypedDict):
    credentials: str
    dataset: str


destination_table = "energy_consumption"

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    before_sleep=before_sleep_log(logger, logging.WARNING),
)
def fetch_energy_consumption(api_key) -> TransactionFetchResult:

    url = "https://api.eia.gov/v2/electricity/rto/daily-region-data/data"

    params = {
        "api_key": api_key,
        "offset": 0,
        "data[]": "value",
        "start": "2024-01-01",
        "end": "2024-12-31",
        "facets[respondent][]": "US48",
        "facets[type][]": "D",  # 'D' = Demand (consumption)
        "length": 5000,
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()
    records = data.get("response", {}).get("data", [])

    df = pd.DataFrame(records)

    df = df.rename(
        columns={
            "respondent-name": "respondent_name",
            "type-name": "type_name",
            "value-units": "value_units",
        }
    )

    df["period"] = pd.to_datetime(df["period"]).dt.date
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    bytes_processed = df.memory_usage(deep=True).sum()

    return {"dataframe": df, "bytes_processed": bytes_processed}


def schema() -> list[SchemaField]:
    table_schema: list[SchemaField] = [
        {
            "name": "period",
            "type": "DATE",
            "description": "The date of the energy consumption observation (daily frequency)",
        },
        {
            "name": "respondent",
            "type": "STRING",
            "description": "Respondent short code (e.g. US48 for contiguous US)",
        },
        {
            "name": "respondent_name",
            "type": "STRING",
            "description": "Full name of the respondent/balancing authority",
        },
        {
            "name": "type",
            "type": "STRING",
            "description": "Data type code (e.g. D for Demand)",
        },
        {
            "name": "type_name",
            "type": "STRING",
            "description": "Full name of the data type (e.g. Demand)",
        },
        {
            "name": "value",
            "type": "FLOAT64",
            "description": "Energy consumption value in megawatt-hours",
        },
        {
            "name": "value_units",
            "type": "STRING",
            "description": "Unit of measurement for the value (e.g. megawatthours)",
        },
    ]
    return table_schema


def run_etl(credentials: str, dataset: str, api_key: str) -> int:
    etl_info: RunEtl = {"credentials": credentials, "dataset": dataset}

    project = "connection"
    client = bigquery.Client(credentials=etl_info["credentials"], project=project)
    result = fetch_energy_consumption(api_key=api_key)
    table_schema = schema()

    job_config = bigquery.LoadJobConfig(
        schema=table_schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY, field="period"
        ),
        destination_table_description="Daily energy consumption figures for the contiguous US (US48) from EIA's API, measured in megawatt-hours",
    )

    table_ref = etl_info["dataset"] + "." + destination_table

    job = client.load_table_from_dataframe(
        result["dataframe"], table_ref, job_config=job_config
    )

    job.result()

    return result["bytes_processed"]
