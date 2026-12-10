# Cloud Data Pipeline Monitoring & Data Quality Analytics

## Project Overview

This project monitors data pipeline execution and evaluates data quality using Python, Pandas, SQL and SQLite.

It uses simulated business records and pipeline execution logs to identify pipeline failures, execution delays, missing records, duplicate records and invalid values.

The project generates monitoring reports and SQL analysis results to help understand pipeline performance and data quality.

## Technologies Used

- Python
- Pandas
- NumPy
- SQL
- SQLite
- Pytest
- Power BI (planned dashboard)

## Project Features

- Synthetic business data generation
- Pipeline execution monitoring
- Missing value detection
- Duplicate record detection
- Invalid value validation
- Schema validation
- Pipeline failure monitoring
- Execution duration monitoring
- Data completeness analysis
- SQL-based performance analysis
- Automated CSV and JSON reports

## Project Results

The generated sample dataset contains:

| Metric | Result |
|---|---:|
| Business records | 4,040 |
| Pipeline runs | 400 |
| Successful runs | 343 |
| Failed runs | 34 |
| Warning runs | 23 |
| Pipeline success rate | 85.75% |
| Data completeness | 98.46% |
| Validation issues | 214 |

These results are from the simulated dataset and are not measurements from a live production system.

## Project Structure

```text
cloud_data_pipeline_monitoring/
│
├── config/
│   └── rules.json
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│   └── sql_analysis/
│
├── sql/
│   └── monitoring_queries.sql
│
├── src/
│   ├── generate_data.py
│   ├── validators.py
│   ├── run_monitoring.py
│   ├── load_to_sqlite.py
│   └── run_sql_analysis.py
│
├── tests/
│   └── test_validators.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## How to Run the Project

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd cloud_data_pipeline_monitoring
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Generate sample data

```bash
python src/generate_data.py
```

### 5. Run data validation

```bash
python -m src.validators
```

### 6. Generate monitoring reports

```bash
python src/run_monitoring.py
```

### 7. Load data into SQLite

```bash
python src/load_to_sqlite.py
```

### 8. Execute SQL analysis

```bash
python src/run_sql_analysis.py
```

### 9. Run tests

```bash
python -m pytest tests/ -v
```

## Testing

The project currently includes nine validation tests covering missing values, duplicates, invalid values, schema changes, pipeline failures, missing records, execution delays, completeness and failure rates.

All nine existing tests passed during development.

## Future Enhancement

- Power BI monitoring dashboard
- Additional historical performance analysis

## Disclaimer

This is an educational portfolio project using simulated data. It is not connected to live cloud infrastructure or production pipelines.
