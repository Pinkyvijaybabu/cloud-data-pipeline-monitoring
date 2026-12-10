
from pathlib import Path
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta, timezone


# =====================================================
# 1. PROJECT PATHS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. CONFIGURATION
# =====================================================

np.random.seed(42)

NUM_RECORDS = 1000

PIPELINES = [
    "customer_pipeline",
    "orders_pipeline",
    "payments_pipeline",
    "inventory_pipeline"
]

RUN_STATUSES = ["SUCCESS", "FAILED", "WARNING"]

# Fixed UTC reference time makes the dataset reproducible.
BASE_TIME = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


# =====================================================
# 3. GENERATE BUSINESS DATA
# =====================================================

def generate_business_data():

    records = []

    for pipeline in PIPELINES:

        for i in range(NUM_RECORDS):

            record = {
                "record_id": f"{pipeline}_{i + 1}",
                "pipeline_name": pipeline,
                "customer_id": np.random.randint(1000, 9999),
                "transaction_amount": round(
                    np.random.uniform(100, 50000), 2
                ),
                "record_count": np.random.randint(1, 100),
                "created_at": BASE_TIME - timedelta(
                    minutes=np.random.randint(0, 10000)
                ),
                "region": np.random.choice(
                    ["Chennai", "Bangalore", "Mumbai", "Delhi", "Hyderabad"]
                )
            }

            records.append(record)

    df = pd.DataFrame(records)

    # -------------------------------------------------
    # Introduce missing values
    # -------------------------------------------------

    missing_indices = np.random.choice(
        df.index, size=80, replace=False
    )

    df.loc[missing_indices, "customer_id"] = np.nan

    # -------------------------------------------------
    # Introduce duplicate records
    # -------------------------------------------------

    duplicate_rows = df.sample(
        n=40, random_state=42
    )

    df = pd.concat(
        [df, duplicate_rows],
        ignore_index=True
    )

    # -------------------------------------------------
    # Introduce invalid transaction amounts
    # -------------------------------------------------

    invalid_indices = np.random.choice(
        df.index, size=30, replace=False
    )

    df.loc[
        invalid_indices, "transaction_amount"
    ] = -999

    # -------------------------------------------------
    # Introduce schema changes
    # -------------------------------------------------

    df["unexpected_column"] = np.random.choice(
        ["A", "B", "C"], size=len(df)
    )

    return df


# =====================================================
# 4. GENERATE PIPELINE EXECUTION LOGS
# =====================================================

def generate_pipeline_logs():

    logs = []

    for pipeline in PIPELINES:

        for run_number in range(1, 101):

            start_time = BASE_TIME - timedelta(
                minutes=np.random.randint(0, 10000)
            )

            duration = int(np.random.randint(30, 900))

            status = np.random.choice(
                RUN_STATUSES,
                p=[0.85, 0.10, 0.05]
            )

            end_time = start_time + timedelta(
                seconds=duration
            )

            expected_records = 1000
            actual_records = expected_records

            # Simulate missing records
            if np.random.random() < 0.10:
                actual_records = np.random.randint(
                    700, expected_records
                )

            logs.append({
                "run_id": f"{pipeline}_run_{run_number}",
                "pipeline_name": pipeline,
                "run_number": run_number,
                "start_time": start_time,
                "end_time": end_time,
                "duration_seconds": duration,
                "status": status,
                "expected_records": expected_records,
                "actual_records": actual_records,
                "missing_records": max(
                    expected_records - actual_records, 0
                ),
                "error_message": (
                    "Simulated pipeline failure"
                    if status == "FAILED"
                    else None
                )
            })

    return pd.DataFrame(logs)


# =====================================================
# 5. GENERATE DATA QUALITY EVENTS
# =====================================================

def generate_quality_events(business_df):

    events = []

    duplicate_count = int(
        business_df.duplicated(subset=["record_id"]).sum()
    )

    missing_customer_count = int(
        business_df["customer_id"].isna().sum()
    )

    invalid_amount_count = int(
        (business_df["transaction_amount"] < 0).sum()
    )

    unexpected_column = "unexpected_column"

    quality_checks = [
        {
            "check_name": "Duplicate Record Check",
            "issue_type": "DUPLICATE_RECORDS",
            "affected_records": duplicate_count
        },
        {
            "check_name": "Missing Customer ID Check",
            "issue_type": "MISSING_VALUES",
            "affected_records": missing_customer_count
        },
        {
            "check_name": "Invalid Transaction Amount Check",
            "issue_type": "INVALID_VALUES",
            "affected_records": invalid_amount_count
        },
        {
            "check_name": "Unexpected Schema Column Check",
            "issue_type": "SCHEMA_CHANGE",
            "affected_records": len(business_df)
        }
    ]

    for event_number, check in enumerate(
        quality_checks, start=1
    ):

        events.append({
            "event_id": f"QUALITY_{event_number}",
            "pipeline_name": "multiple_pipelines",
            "check_name": check["check_name"],
            "issue_type": check["issue_type"],
            "affected_records": check["affected_records"],
            "severity": (
                "CRITICAL"
                if check["issue_type"] in [
                    "SCHEMA_CHANGE",
                    "INVALID_VALUES"
                ]
                else "HIGH"
            ),
            "detected_at": BASE_TIME
        })

    return pd.DataFrame(events)


# =====================================================
# 6. SAVE DATASETS
# =====================================================

def save_datasets():

    print("\nGenerating business pipeline data...")

    business_df = generate_business_data()

    print("Generating pipeline execution logs...")

    logs_df = generate_pipeline_logs()

    print("Generating data quality events...")

    events_df = generate_quality_events(business_df)

    # Save CSV datasets

    business_df.to_csv(
        RAW_DATA_DIR / "business_records.csv",
        index=False
    )

    logs_df.to_csv(
        RAW_DATA_DIR / "pipeline_logs.csv",
        index=False
    )

    events_df.to_csv(
        RAW_DATA_DIR / "quality_events.csv",
        index=False
    )

    # Generate summary

    summary = {
        "project": "Cloud Data Pipeline Monitoring",
        "generated_at": BASE_TIME.isoformat(),
        "business_records": len(business_df),
        "pipeline_runs": len(logs_df),
        "quality_events": len(events_df),
        "pipelines": PIPELINES,
        "duplicate_records": int(
            business_df.duplicated(
                subset=["record_id"]
            ).sum()
        ),
        "missing_customer_ids": int(
            business_df["customer_id"].isna().sum()
        ),
        "invalid_amounts": int(
            (business_df["transaction_amount"] < 0).sum()
        )
    }

    with open(
        RAW_DATA_DIR / "generation_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(summary, file, indent=4)

    print("\n======================================")
    print("DATA GENERATION COMPLETED")
    print("======================================")

    print(f"Business records: {len(business_df)}")
    print(f"Pipeline runs: {len(logs_df)}")
    print(f"Quality events: {len(events_df)}")

    print("\nDetected injected issues:")

    print(
        "Duplicate records:",
        summary["duplicate_records"]
    )

    print(
        "Missing customer IDs:",
        summary["missing_customer_ids"]
    )

    print(
        "Invalid transaction amounts:",
        summary["invalid_amounts"]
    )

    print("\nFiles saved in:")
    print(RAW_DATA_DIR)


# =====================================================
# 7. MAIN EXECUTION
# =====================================================

if __name__ == "__main__":
    save_datasets()
