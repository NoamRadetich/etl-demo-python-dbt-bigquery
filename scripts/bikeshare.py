from typing import TypedDict, Optional
from pandas import DataFrame
import requests
import logging
import pandas as pd
from google.cloud import bigquery
from tenacity import retry, stop_after_attempt, wait_exponential, before_sleep_log
from pydantic import BaseModel, ValidationError
from google.oauth2.service_account import Credentials

logger = logging.getLogger(__name__)
destination_table = "bike_share_raw"


class TransactionFetchResult(TypedDict):
    dataframe: DataFrame
    bytes_processed: int
    city: str


class SchemaField(TypedDict, total=False):
    name: str
    type: str
    description: str
    mode: str


class RunEtl(TypedDict):
    credentials: Credentials
    dataset: str


class Location(BaseModel):
    latitude: float
    longitude: float
    city: Optional[str] = None
    country: Optional[str] = None


class MeasurementRow(BaseModel):
    id: str
    name: str
    location: Location
    href: str
    company: list[str]
    gbfs_href: Optional[str] = None


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    before_sleep=before_sleep_log(logger, logging.WARNING),
)
def fetch_data() -> TransactionFetchResult:
    response = requests.get("https://api.citybik.es/v2/networks")
    response.raise_for_status()
    data = response.json()

    validated = []
    failed = 0

    for i, record in enumerate(data["networks"]):
        try:
            validated.append(MeasurementRow.model_validate(record))
        except ValidationError as e:
            failed += 1
            logger.error(
                f"Row {i} failed validation (id={record.get('id', 'unknown')}): {e}"
            )

    logger.info(
        f"Validation complete: {len(validated)} passed, {failed} failed out of {len(data['networks'])} records"
    )

    if not validated:
        raise ValueError("All records failed validation — aborting ETL")

    df = pd.DataFrame(
        [
            {
                **row.model_dump(exclude={"location"}),
                "latitude": row.location.latitude,
                "longitude": row.location.longitude,
                "location_city": row.location.city,
                "location_country": row.location.country,
            }
            for row in validated
        ]
    )

    bytes_processed = df.memory_usage(deep=True).sum()

    return {"dataframe": df, "bytes_processed": bytes_processed}


def schema() -> list[SchemaField]:
    table_schema: list[SchemaField] = [
        {
            "name": "id",
            "type": "STRING",
            "description": "Unique identifier for the bike share network",
        },
        {
            "name": "name",
            "type": "STRING",
            "description": "Name of the bike share network",
        },
        {
            "name": "href",
            "type": "STRING",
            "description": "Relative API path for the network",
        },
        {
            "name": "company",
            "type": "STRING",
            "mode": "REPEATED",
            "description": "List of companies operating the network",
        },
        {
            "name": "gbfs_href",
            "type": "STRING",
            "description": "GBFS feed URL for the network (nullable)",
        },
        {
            "name": "latitude",
            "type": "FLOAT64",
            "description": "Latitude of the network location",
        },
        {
            "name": "longitude",
            "type": "FLOAT64",
            "description": "Longitude of the network location",
        },
        {
            "name": "location_city",
            "type": "STRING",
            "description": "City where the network operates (nullable)",
        },
        {
            "name": "location_country",
            "type": "STRING",
            "description": "Country code where the network operates (nullable)",
        },
    ]
    return table_schema


def run_etl(credentials: str, dataset: str) -> int:
    etl_info: RunEtl = {"credentials": credentials, "dataset": dataset}

    project = "connection"
    client = bigquery.Client(credentials=etl_info["credentials"], project=project)
    result = fetch_data()
    table_schema = schema()

    job_config = bigquery.LoadJobConfig(
        schema=table_schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        destination_table_description="Global bike share network directory sourced from CityBikes API (citybik.es). Contains one row per network with operator details, geographic coordinates, and optional GBFS feed links. Updated on a full refresh basis.",
    )

    table_ref = etl_info["dataset"] + "." + destination_table

    job = client.load_table_from_dataframe(
        result["dataframe"], table_ref, job_config=job_config
    )

    job.result()

    return result["bytes_processed"]
