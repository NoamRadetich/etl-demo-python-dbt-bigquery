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


destination_table = "credit_card_delinquency"

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    before_sleep=before_sleep_log(logger, logging.WARNING),
)
def fetch_credit_card_delinquency(api_key) -> TransactionFetchResult:

    fred = Fred(api_key=api_key)
    # DRCCLACBS is the Delinquency Rate on Credit Card Loans, All Commercial Banks (quarterly)
    delinquency_data = fred.get_series("DRCCLACBS")

    df = pd.DataFrame(delinquency_data, columns=["credit_card_delinquency_rate"])
    df.index.name = "Date"

    bytes_processed = df.memory_usage(deep=True).sum()

    return {"dataframe": df, "bytes_processed": bytes_processed}


def schema() -> list[SchemaField]:
    table_schema: list[SchemaField] = [
        {
            "name": "Date",
            "type": "DATE",
            "description": "The date of the credit card delinquency observation (quarterly frequency)",
        },
        {
            "name": "credit_card_delinquency_rate",
            "type": "FLOAT64",
            "description": "Delinquency Rate on Credit Card Loans, All Commercial Banks (DRCCLACBS), seasonally adjusted, percent",
        },
    ]
    return table_schema


def run_etl(credentials: str, dataset: str, api_key: str) -> int:
    etl_info: RunEtl = {"credentials": credentials, "dataset": dataset}

    project = "connection"
    client = bigquery.Client(credentials=etl_info["credentials"], project=project)
    result = fetch_credit_card_delinquency(api_key=api_key)
    table_schema = schema()

    job_config = bigquery.LoadJobConfig(
        schema=table_schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY, field="date"
        ),
        destination_table_description="figures for US Credit Card Delinquency Rate",
    )

    table_ref = etl_info["dataset"] + "." + destination_table

    job = client.load_table_from_dataframe(
        result["dataframe"], table_ref, job_config=job_config
    )

    job.result()

    return result["bytes_processed"]
