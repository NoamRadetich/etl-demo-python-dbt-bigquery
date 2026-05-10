import pandas as pd
from google.cloud import bigquery
from typing import TypedDict
from pandas import DataFrame
import logging
from fredapi import Fred
from tenacity import retry, stop_after_attempt, wait_exponential, before_sleep_log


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


destination_table = "consumer_confidence_index"

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    before_sleep=before_sleep_log(logger, logging.WARNING),
)
def fetch_consumer_confidence(api_key) -> TransactionFetchResult:

    fred = Fred(api_key=api_key)
    # UMCSENT is the University of Michigan Consumer Sentiment Index
    cci_data = fred.get_series("UMCSENT")

    df = pd.DataFrame(cci_data, columns=["consumer_confidence_index"])
    df.index.name = "Date"

    bytes_processed = df.memory_usage(deep=True).sum()

    return {"dataframe": df, "bytes_processed": bytes_processed}


def schema() -> list[SchemaField]:
    table_schema: list[SchemaField] = [
        {
            "name": "Date",
            "type": "DATE",
            "description": "The date of the consumer confidence observation (monthly frequency)",
        },
        {
            "name": "consumer_confidence_index",
            "type": "FLOAT64",
            "description": "University of Michigan Consumer Sentiment Index (UMCSENT), not seasonally adjusted",
        },
    ]
    return table_schema


def run_etl(credentials: str, dataset: str, api_key: str) -> int:
    etl_info: RunEtl = {"credentials": credentials, "dataset": dataset}

    project = "connection"
    client = bigquery.Client(credentials=etl_info["credentials"], project=project)
    result = fetch_consumer_confidence(api_key=api_key)
    table_schema = schema()

    job_config = bigquery.LoadJobConfig(
        schema=table_schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY, field="date"
        ),
        destination_table_description="figures for the US Consumer Confidence Index",
    )

    table_ref = etl_info["dataset"] + "." + destination_table

    job = client.load_table_from_dataframe(
        result["dataframe"], table_ref, job_config=job_config
    )

    job.result()

    return result["bytes_processed"]
