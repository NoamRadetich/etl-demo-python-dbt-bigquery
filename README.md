ETL Demo: Python-based Data Pipeline with DBT & BigQuery
Project Overview
This is a comprehensive Extract-Transform-Load (ETL) demonstration project that showcases a modern data engineering workflow. The project ingests data from multiple public sources, loads it into Google BigQuery, and transforms it using DBT (data build tool) for analytics-ready datasets.

What This Project Does
Data Extraction
The pipeline automatically fetches data from diverse sources:

Austin Crime Data – Public crime incidents from BigQuery's public datasets
Bike Share Networks – Global bike-sharing system information via CityBikes API
Economic Indicators – Consumer Price Index (CPI), Consumer Confidence Index, and Credit Card Delinquency rates from the FRED API
Energy Consumption – Real-time US energy demand data from the EIA API
Data Transformation
Raw data is staged and transformed using DBT:

Staging Models – Standardize and clean raw data
Mart Models – Create business-ready aggregations and analytical views
Automated data quality tests ensure accuracy and completeness
Data Loading
All processed data is persisted in Google BigQuery with:

Proper schema definitions and documentation
Time-based partitioning for query optimization
Separation between raw, staging, and mart datasets
Skills Demonstrated
🔧 Data Engineering
ETL pipeline architecture and orchestration
Multi-source data integration and validation
Error handling and retry logic (Tenacity library)
Data schema design and BigQuery optimization
🐍 Python Development
Type hints and TypedDict for robust code
API integration (FRED, EIA, CityBikes)
Pandas data manipulation and transformation
Logging and monitoring best practices
Service account authentication with Google Cloud
📊 BigQuery & Google Cloud
BigQuery client SDK usage
Service account credential management
Batch data loading with LoadJobConfig
Time-partitioned tables for performance
🧮 DBT (Data Build Tool)
Modular SQL transformation models
Staging and mart layer architecture
Automated data quality testing
Dynamic target configuration (dev/prod)
Documentation generation
🔄 CI/CD & Automation
GitHub Actions workflow configuration
Automated pull request validation
Multi-environment deployment (testing vs. production)
Artifact management and logging
📈 Data Validation
Schema validation with Pydantic models
Job result validation and error handling
Data quality checks and assertions
Execution monitoring with detailed logging
Project Structure
Code
etl-demo-python-dbt-bigquery/
├── scripts/                          # Data extraction modules
│   ├── austin_crime.py              # Crime data ETL
│   ├── bikeshare.py                 # Bike share ETL
│   ├── cpi.py                       # CPI data ETL
│   ├── consumer_confidence_index.py  # Consumer sentiment ETL
│   ├── credit_card_delinquency.py   # Credit card delinquency ETL
│   └── eia_energy.py                # Energy consumption ETL
├── dbt_folder/                       # DBT project
│   ├── models/                      # dbt transformation models
│   ├── tests/                       # data quality tests
│   └── profiles.yml                 # dbt configuration
├── workflows/                        # GitHub Actions
│   └── PR_review.yml                # Automated PR validation
├── main.py                          # Pipeline orchestration
└── pyproject.toml                   # Python dependencies
Key Technical Highlights
1. Robust Data Validation
Python
# Pydantic models ensure data quality before loading
class MeasurementRow(BaseModel):
    id: str
    name: str
    location: Location
    company: list[str]
2. Retry Logic & Error Handling
Python
# Automatic retries with exponential backoff
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    before_sleep=before_sleep_log(logger, logging.WARNING),
)
def fetch_data():
    ...
3. Environment-Aware Configuration
Production Mode: Full ETL + dbt run + tests
Testing Mode: dbt compile + tests + documentation generation
Automatic detection via GitHub Actions context
4. Comprehensive Logging
Detailed execution logs with timestamps
Job performance metrics
Data quality validation results
Running the Project
Local Setup
bash
# Install dependencies
uv sync

# Set up credentials
export GOOGLE_APPLICATION_CREDENTIALS="connection-24f.json"
export FRED_API_KEY_FILE="fred_api.txt"
export EIA_API_KEY_FILE="eia_api.txt"

# Run pipeline
uv run python main.py
Automated (GitHub Actions)
Triggers on PR creation/update for validation
Scheduled runs for production data refresh
Manual workflow dispatch available
Technologies Used
Category	Tools
Languages	Python 3.13
Data Processing	Pandas
Cloud Platform	Google Cloud Platform (BigQuery)
Transformation	DBT
APIs	FRED, EIA, CityBikes
Package Management	uv
CI/CD	GitHub Actions
Data Validation	Pydantic
Resilience	Tenacity
Portfolio Value
This project demonstrates: ✅ End-to-end data pipeline design from ingestion to analytics
✅ Production-grade Python with type safety and error handling
✅ Cloud data warehouse expertise (BigQuery)
✅ Modern data stack knowledge (DBT, Python, BigQuery)
✅ CI/CD and automation skills
✅ Data quality and testing best practices
✅ API integration experience
✅ Code organization and maintainability
