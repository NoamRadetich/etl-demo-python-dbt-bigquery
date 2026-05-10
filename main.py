# Python ETL (extract)
#     ↓
# economy_raw (BigQuery) ← raw source, never touched by dbt
#     ↓
# dbt staging models (stg_cpi.sql etc.)
#      ↓
# economy_crime_staging  (prod)  /  economy_crime_dev_staging  (testing) currently empty -> mode == compile
#      ↓
# dbt mart models (cpi.sql etc.)
#      ↓
# economy_crime_marts  (prod)  /  economy_crime_dev_marts  (testing) currently empty -> mode == compile

import subprocess
import logging
from pathlib import Path
from google.oauth2 import service_account
from scripts import (
    austin_crime,
    cpi,
    consumer_confidence_index,
    credit_card_delinquency,
    eia_energy,
    bikeshare,
)
from typing import TypedDict
import os
import json
import time
import webbrowser


class Job(TypedDict):
    job_name: str
    bytes_processed: int


logging.basicConfig(
    filename="logfile.txt",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


DBT_PROJECT_DIR = Path(
    os.environ.get("DBT_PROJECT_DIR", Path(__file__).parent / "dbt_folder")
)
GCP_PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "connection")

current_dir = Path(__file__).parent
api_key_path = current_dir / "fred_api.txt"
api_key_str = str(api_key_path.read_text().strip())

eia_api_key_path = current_dir / "eia_api.txt"
eia_api_key_str = str(eia_api_key_path.read_text().strip())

DATASET_CRIME = "economy_crime_raw"
DATASET_ECONOMY = "economy_raw"
DATASET_MISC = "misc_raw"


def mode_run() -> str:
    if os.getenv("GITHUB_ACTIONS") == "true":
        event = os.getenv("GITHUB_EVENT_NAME")
        ###remote runs
        if event == "schedule":
            target = "prod"
            logging.info("Running on schedule")
        elif event == "workflow_dispatch":
            target = "prod"
            logging.info("Triggered manually")
        else:
            target = "testing"
            logging.info("testing PR")
    else:
        ###local machine runs
        target = "testing"

    return target


def validate_job_result(job_data: Job) -> bool:
    """Validate that job returns expected data types and values."""
    job_name = job_data["job_name"]
    bytes_processed = job_data["bytes_processed"]

    # Validate job_name
    if not job_name or not isinstance(job_name, str):
        logger.error(f"Invalid job_name: Expected non-empty string, got {job_name}")
        return False

    # Check if bytes_processed is non-negative
    if bytes_processed < 0:
        logger.error(f"{job_name}: Expected non-negative result, got {bytes_processed}")
        return False

    # Check if result is reasonable
    if bytes_processed > 1e6:  # 1 megabyte
        logger.warning(
            f"{job_name}: Unusually large bytes processed: {bytes_processed / 1000000:.2f} MB"
        )

    logger.debug(f"{job_name}: Validation passed - {bytes_processed} bytes processed")
    return True


def extract():
    credentials = service_account.Credentials.from_service_account_file(
        "connection-24f.json"
    )

    total_bytes_processed = 0
    total_execution_time = 0

    jobs = {
        "crimes": {"scripts": [austin_crime], "dataset": DATASET_CRIME},
        "fred": {
            "scripts": [
                cpi,
                consumer_confidence_index,
                credit_card_delinquency,
            ],
            "dataset": DATASET_ECONOMY,
            "api": api_key_str,
        },
        "eia": {
            "scripts": [eia_energy],
            "dataset": DATASET_ECONOMY,
            "api": eia_api_key_str,
        },
        "misc": {
            "scripts": [bikeshare],
            "dataset": DATASET_MISC,
        },
    }

    ###run the cities air quality scripts
    for job_key, job_config in jobs.items():
        for job in job_config["scripts"]:
            try:
                job_name = job.__name__.title()

                start_time = time.time()

                extra = {"api_key": job_config["api"]} if "api" in job_config else {}

                bytes_processed = job.run_etl(
                    credentials=credentials, dataset=job_config["dataset"], **extra
                )

                job_data: Job = {
                    "job_name": job_name,
                    "bytes_processed": bytes_processed,
                }

                # Validate the result
                if validate_job_result(job_data):
                    total_bytes_processed += bytes_processed

                    end_time = time.time()
                    execution_time = end_time - start_time
                    total_execution_time += execution_time

                    logger.info(f"Completed {job_name} in {execution_time:.2f} seconds")

                else:
                    logger.error(f"Failed validation for {job_name}")

            except Exception as e:
                logger.critical(f"Unexpected error: {e}", exc_info=True)

    logger.info(
        f"Total bytes processed across all jobs: {total_bytes_processed / 1024 / 1024:.2f} MB)"
    )
    logger.info(
        f"Total execution time: {total_execution_time:.2f} seconds ({total_execution_time / 60:.2f} minutes)"
    )


def transform():
    """Run dbt transformations"""
    logger.info("Starting dbt run...")
    target = mode_run()
    env = os.environ.copy()
    env["GCP_PROJECT_ID"] = GCP_PROJECT_ID
    env["GOOGLE_APPLICATION_CREDENTIALS"] = "connection-24f.json"

    mode = (
        "run" if target == "prod" else "compile"
    )

    subprocess.run(
        [
            "uv",
            "run",
            "dbt",
            mode,
            "--project-dir",
            str(DBT_PROJECT_DIR),
            "--profiles-dir",
            str(DBT_PROJECT_DIR),
            "--target",
            target,
        ],
        check=True,
        env=env,
    )


def test():
    """Run dbt tests"""
    logger.info("Starting dbt tests...")
    target = mode_run()
    env = os.environ.copy()
    env["GCP_PROJECT_ID"] = GCP_PROJECT_ID
    env["GOOGLE_APPLICATION_CREDENTIALS"] = "connection-24f.json"
    subprocess.run(
        [
            "uv",
            "run",
            "dbt",
            "test",
            "--project-dir",
            str(DBT_PROJECT_DIR),
            "--profiles-dir",
            str(DBT_PROJECT_DIR),
            "--target",
            target,
        ],
        check=True,
        env=env,
    )


def generate_doc():
    """Generate DBT docs"""
    logger.info("Starting dbt docs...")
    target = mode_run()
    start_time = time.time()
    env = os.environ.copy()
    env["GCP_PROJECT_ID"] = GCP_PROJECT_ID
    env["GOOGLE_APPLICATION_CREDENTIALS"] = "connection-24f.json"

    completed = subprocess.run(
        [
            "uv",
            "run",
            "dbt",
            "docs",
            "generate",
            "--project-dir",
            str(DBT_PROJECT_DIR),
            "--profiles-dir",
            str(DBT_PROJECT_DIR),
            "--target",
            target,
        ],
        text=True,
        capture_output=True,
        check=False,
        env=env,
    )

    if completed.returncode == 0:
        elapsed = time.time() - start_time
        logger.info("dbt docs generate succeeded in %.2f seconds", elapsed)
        logger.info("dbt output:\n%s", completed.stdout)

        target_dir = DBT_PROJECT_DIR / "target"
        catalog_path = target_dir / "catalog.json"
        manifest_path = target_dir / "manifest.json"
        index_path = target_dir / "index.html"

        # Validate key artifacts exist
        artifacts = {
            "catalog.json": catalog_path,
            "manifest.json": manifest_path,
            "index.html": index_path,
        }

        for artifact_name, artifact_path in artifacts.items():
            if artifact_path.exists():
                size_kb = artifact_path.stat().st_size / 1024
                logger.info(
                    f"{artifact_name} generated successfully ({size_kb:.2f} KB)"
                )
            else:
                logger.warning(f"{artifact_name} not found at: {artifact_path}")

        # Parse and log catalog details
        if catalog_path.exists():
            try:
                with catalog_path.open("r", encoding="utf-8") as f:
                    catalog_data = json.load(f)
                nodes = catalog_data.get("nodes", {})
                logger.info(f"catalog.json: {len(nodes)} nodes documented")
                total_columns = sum(
                    len(node.get("columns", {})) for node in nodes.values()
                )
                logger.info(f"Total documented columns: {total_columns}")
            except json.JSONDecodeError as e:
                logger.error("catalog.json is not valid JSON: %s", e)

        # Parse and log manifest details
        if manifest_path.exists():
            try:
                with manifest_path.open("r", encoding="utf-8") as f:
                    manifest_data = json.load(f)
                metadata = manifest_data.get("metadata", {})
                logger.info(
                    "dbt project info - models: %s, tests: %s, macros: %s",
                    metadata.get("dbt_schema_version"),
                    len(manifest_data.get("nodes", {})),
                    len(manifest_data.get("macros", {})),
                )
            except json.JSONDecodeError as e:
                logger.error("manifest.json is not valid JSON: %s", e)

        # Start HTTP server and log browser link
        if index_path.exists():
            logger.info("Starting local HTTP server for docs...")
            # Start Python HTTP server in the target directory
            subprocess.Popen(
                ["python", "-m", "http.server", "8000", "--directory", str(target_dir)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            time.sleep(1)
            webbrowser.open("http://localhost:8000")
            logger.info("View documentation at: http://localhost:8000")

    else:
        logger.error("dbt docs generate failed (code=%d)", completed.returncode)
        logger.error("stdout: %s", completed.stdout)
        logger.error("stderr: %s", completed.stderr)


def pipeline():
    if mode_run() == "prod":
        extract()
        transform()

    elif mode_run() == "testing":
        logging.info(
            "starting testing pipeline...the data will be loaded in demo version of bigquery and dbt will run in compile mode..."
        )
        transform()
        logger.info("dbt compile mode executed...")
        test()
        generate_doc()


if __name__ == "__main__":
    pipeline()
