from typing import TypedDict
from pandas import DataFrame
import logging
import pandas as pd
from google.oauth2.service_account import Credentials
from google.cloud import bigquery


logger = logging.getLogger(__name__)


class TransactionFetchResult(TypedDict):
    dataframe: DataFrame
    bytes_processed: int


class SchemaField(TypedDict):
    name: str
    type: str
    description: str


class RunEtl(TypedDict):
    credentials: Credentials
    dataset: str


destination_table = "austin_crime"


def import_austin_crime(
    credentials: Credentials,
) -> TransactionFetchResult:

    client = bigquery.Client(credentials=credentials, project=credentials.project_id)

    query = """
        SELECT 
          unique_key,
          description,
          primary_type,
          timestamp,
          DATE(timestamp) AS date_,
          year
        FROM  bigquery-public-data.austin_crime.crime 
        WHERE unique_key IS NOT NULL
    """

    query_job = client.query(query)
    results = query_job.result()
    df = results.to_dataframe()

    logger.info(f"imported {len(df)} rows of data")

    bytes_processed = df.memory_usage(deep=True).sum()

    return {"dataframe": df, "bytes_processed": bytes_processed}


def schema() -> list[SchemaField]:
    """
    create the schema for the bq table
    """
    table_schema: list[SchemaField] = [
        {
            "name": "unique_key",
            "type": "INTEGER",
            "description": "A unique identifier for each crime incident",
            "mode": "REQUIRED",
        },
        {
            "name": "description",
            "type": "STRING",
            "description": "A description of the crime incident",
        },
        {
            "name": "primary_type",
            "type": "STRING",
            "description": "The primary type of crime incident",
        },
        {
            "name": "timestamp",
            "type": "TIMESTAMP",
            "description": "The date and time when the crime incident occurred",
        },
        {
            "name": "date_",
            "type": "DATE",
            "description": "The date when the crime incident occurred",
        },
        {
            "name": "year",
            "type": "INTEGER",
            "description": "The year when the crime incident occurred",
        },
    ]
    return table_schema


def run_etl(credentials: Credentials, dataset: str) -> int:
    etl_info: RunEtl = {"credentials": credentials, "dataset": dataset}

    client = bigquery.Client(credentials=credentials, project=credentials.project_id)

    result = import_austin_crime(credentials)
    table_schema = schema()

    job_config = bigquery.LoadJobConfig(
        schema=table_schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY, field="date_"
        ),
        destination_table_description="raw data for austin crimes",
    )

    table_ref = etl_info["dataset"] + "." + destination_table

    job = client.load_table_from_dataframe(
        result["dataframe"], table_ref, job_config=job_config
    )

    job.result()

    return result["bytes_processed"]
