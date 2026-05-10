# ETL Demo: Python-based Data Pipeline with DBT & BigQuery

## Table of Contents
- [Project Overview](#project-overview)
- [What This Project Does](#what-this-project-does)
- [Skills Demonstrated](#skills-demonstrated)
- [Project Structure](#project-structure)
- [Technical Implementation](#technical-implementation)
- [Running the Project](#running-the-project)
- [Technologies Used](#technologies-used)
- [Portfolio Value](#portfolio-value)

---

## Project Overview

This is a comprehensive Extract-Transform-Load (ETL) demonstration project that showcases a modern data engineering workflow. The project ingests data from multiple public sources, loads it into Google BigQuery, and transforms it using DBT for analytics-ready outputs.

---

## What This Project Does

### Data Extraction
The pipeline automatically fetches data from diverse sources:

- **Austin Crime Data** – Public crime incidents from BigQuery's public datasets
- **Bike Share Networks** – Global bike-sharing system information via CityBikes API
- **Economic Indicators** – Consumer Price Index (CPI), Consumer Confidence Index, and Credit Card Delinquency rates from the FRED API
- **Energy Consumption** – Real-time US energy demand data from the EIA API

### Data Transformation
Raw data is staged and transformed using DBT:

- **Staging Models** – Standardize and clean raw data
- **Mart Models** – Create business-ready aggregations and analytical views
- **Data Quality Tests** – Automated testing ensures accuracy and completeness

### Data Loading
All processed data is persisted in Google BigQuery with:

- Proper schema definitions and documentation
- Time-based partitioning for query optimization
- Separation between raw, staging, and mart datasets

---

## Skills Demonstrated

### 🔧 Data Engineering
- ETL pipeline architecture and orchestration
- Multi-source data integration and validation
- Error handling and retry logic (Tenacity library)
- Data schema design and BigQuery optimization

### 🐍 Python Development
- Type hints and TypedDict for robust code
- API integration (FRED, EIA, CityBikes)
- Pandas data manipulation and transformation
- Logging and monitoring best practices
- Service account authentication with Google Cloud

### 📊 BigQuery & Google Cloud
- BigQuery client SDK usage
- Service account credential management
- Batch data loading with LoadJobConfig
- Time-partitioned tables for performance

### 🧮 DBT (Data Build Tool)
- Modular SQL transformation models
- Staging and mart layer architecture
- Automated data quality testing
- Dynamic target configuration (dev/prod)
- Documentation generation

### 🔄 CI/CD & Automation
- GitHub Actions workflow configuration
- Automated pull request validation
- Multi-environment deployment (testing vs. production)
- Artifact management and logging

### 📈 Data Validation
- Schema validation with Pydantic models
- Job result validation and error handling
- Data quality checks and assertions
- Execution monitoring with detailed logging

---

## Project Structure

```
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
```

---

## Technical Implementation

### Data Validation with Pydantic

Pydantic models ensure data quality before loading:

```python
from pydantic import BaseModel

class Location(BaseModel):
    latitude: float
    longitude: float

class MeasurementRow(BaseModel):
    id: str
    name: str
    location: Location
    company: list[str]
```

### Retry Logic & Error Handling

Automatic retries with exponential backoff for resilience:

```python
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logger = logging.getLogger(__name__)

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    before_sleep=before_sleep_log(logger, logging.WARNING),
)
def fetch_data():
    # Fetch data with automatic retry logic
    pass
```

### Environment-Aware Configuration

- **Production Mode:** Full ETL + dbt run + tests
- **Testing Mode:** dbt compile + tests + documentation generation
- **Automatic Detection:** Via GitHub Actions context

### Comprehensive Logging

- Detailed execution logs with timestamps
- Job performance metrics
- Data quality validation results

---

## Running the Project

### Local Setup

1. **Install dependencies:**
   ```bash
   uv sync
   ```

2. **Set up credentials:**
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="connection-24f.json"
   export FRED_API_KEY_FILE="fred_api.txt"
   export EIA_API_KEY_FILE="eia_api.txt"
   ```

3. **Run the pipeline:**
   ```bash
   uv run python main.py
   ```

### Automated (GitHub Actions)

- Triggers on PR creation/update for validation
- Scheduled runs for production data refresh
- Manual workflow dispatch available

---

## Technologies Used

| Category | Tools |
|----------|-------|
| **Languages** | Python 3.13 |
| **Data Processing** | Pandas |
| **Cloud Platform** | Google Cloud Platform (BigQuery) |
| **Transformation** | DBT |
| **APIs** | FRED, EIA, CityBikes |
| **Package Management** | uv |
| **CI/CD** | GitHub Actions |
| **Data Validation** | Pydantic |
| **Resilience** | Tenacity |

---

## Portfolio Value

This project demonstrates:

✅ End-to-end data pipeline design from ingestion to analytics  
✅ Production-grade Python with type safety and error handling  
✅ Cloud data warehouse expertise (BigQuery)  
✅ Modern data stack knowledge (DBT, Python, BigQuery)  
✅ CI/CD and automation skills  
✅ Data quality and testing best practices  
✅ API integration experience  
✅ Code organization and maintainability
