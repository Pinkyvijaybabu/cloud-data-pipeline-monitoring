
from pathlib import Path
import pandas as pd
import json
from datetime import datetime, timezone


# =====================================================
# 1. PROJECT PATHS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
CONFIG_PATH = PROJECT_ROOT / "config" / "rules.json"

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. EXPECTED SCHEMA
# =====================================================

EXPECTED_COLUMNS = [
    "record_id",
    "pipeline_name",
    "customer_id",
    "transaction_amount",
    "record_count",
    "created_at",
    "region"
]

REQUIRED_COLUMNS = [
    "record_id",
    "pipeline_name",
    "customer_id",
    "transaction_amount"
]


# =====================================================
# 3. LOAD CONFIGURATION
# =====================================================

def load_rules():

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        rules = json.load(file)

    for section in ["thresholds", "validation", "severity"]:
        if section not in rules:
            raise ValueError(
                f"Missing configuration section: {section}"
            )

    return rules


# =====================================================
# 4. LOAD DATA
# =====================================================

def load_data():

    business_path = RAW_DATA_DIR / "business_records.csv"
    logs_path = RAW_DATA_DIR / "pipeline_logs.csv"

    if not business_path.exists() or not logs_path.exists():
        raise FileNotFoundError(
            "Required CSV files are missing. "
            "Run generate_data.py first."
        )

    business_df = pd.read_csv(business_path)
    logs_df = pd.read_csv(logs_path)

    return business_df, logs_df


# =====================================================
# 5. CREATE VALIDATION RESULT
# =====================================================

def create_issue(
    pipeline_name,
    check_name,
    issue_type,
    affected_records,
    severity,
    description
):

    return {
        "pipeline_name": pipeline_name,
        "check_name": check_name,
        "issue_type": issue_type,
        "affected_records": int(affected_records),
        "severity": severity,
        "description": description,
        "detected_at": datetime.now(timezone.utc).isoformat()
    }


# =====================================================
# 6. GET CONFIGURED SEVERITY
# =====================================================

def get_severity(rule_name):

    rules = load_rules()

    return rules["severity"].get(rule_name, "MEDIUM")


# =====================================================
# 7. VALIDATE MISSING VALUES
# =====================================================

def check_missing_values(df):

    issues = []

    for column in REQUIRED_COLUMNS:

        if column not in df.columns:
            continue

        missing_count = df[column].isna().sum()

        if missing_count > 0:

            issues.append(
                create_issue(
                    "multiple_pipelines",
                    "Missing Value Check",
                    "MISSING_VALUES",
                    missing_count,
                    get_severity("missing_values"),
                    f"{column} contains {missing_count} missing values"
                )
            )

    return issues


# =====================================================
# 8. VALIDATE DUPLICATES
# =====================================================

def check_duplicates(df):

    if "record_id" not in df.columns:
        return []

    duplicate_count = df.duplicated(
        subset=["record_id"]
    ).sum()

    issues = []

    if duplicate_count > 0:

        issues.append(
            create_issue(
                "multiple_pipelines",
                "Duplicate Record Check",
                "DUPLICATE_RECORDS",
                duplicate_count,
                get_severity("duplicate_records"),
                "Duplicate record IDs detected"
            )
        )

    return issues


# =====================================================
# 9. VALIDATE INVALID VALUES
# =====================================================

def check_invalid_values(df):

    issues = []

    if "transaction_amount" in df.columns:

        invalid_amounts = (
            df["transaction_amount"] < 0
        ).sum()

        if invalid_amounts > 0:

            issues.append(
                create_issue(
                    "multiple_pipelines",
                    "Transaction Amount Validation",
                    "INVALID_VALUES",
                    invalid_amounts,
                    get_severity("invalid_values"),
                    "Negative transaction amounts detected"
                )
            )

    if "record_count" in df.columns:

        invalid_record_counts = (
            df["record_count"] < 0
        ).sum()

        if invalid_record_counts > 0:

            issues.append(
                create_issue(
                    "multiple_pipelines",
                    "Record Count Validation",
                    "INVALID_VALUES",
                    invalid_record_counts,
                    get_severity("invalid_values"),
                    "Negative record counts detected"
                )
            )

    return issues


# =====================================================
# 10. VALIDATE SCHEMA CHANGES
# =====================================================

def check_schema_changes(df):

    actual_columns = set(df.columns)
    expected_columns = set(EXPECTED_COLUMNS)

    missing_columns = expected_columns - actual_columns
    unexpected_columns = actual_columns - expected_columns

    issues = []

    if missing_columns:

        issues.append(
            create_issue(
                "multiple_pipelines",
                "Schema Validation",
                "MISSING_SCHEMA_COLUMNS",
                len(missing_columns),
                get_severity("schema_changes"),
                f"Missing columns: {sorted(missing_columns)}"
            )
        )

    if unexpected_columns:

        issues.append(
            create_issue(
                "multiple_pipelines",
                "Schema Validation",
                "SCHEMA_CHANGE",
                len(unexpected_columns),
                get_severity("schema_changes"),
                f"Unexpected columns: {sorted(unexpected_columns)}"
            )
        )

    return issues


# =====================================================
# 11. VALIDATE PIPELINE EXECUTION LOGS
# =====================================================

def check_pipeline_logs(logs_df):

    issues = []

    rules = load_rules()

    validation_settings = rules["validation"]

    max_duration = rules["thresholds"][
        "max_pipeline_duration_seconds"
    ]

    check_failures = validation_settings.get(
        "check_pipeline_failures", True
    )

    check_missing = validation_settings.get(
        "check_missing_records", True
    )

    check_delays = validation_settings.get(
        "check_pipeline_delays", True
    )

    for _, row in logs_df.iterrows():

        pipeline = row["pipeline_name"]

        # Check failed pipeline runs

        if check_failures and row["status"] == "FAILED":

            issues.append(
                create_issue(
                    pipeline,
                    "Pipeline Execution Check",
                    "PIPELINE_FAILURE",
                    1,
                    get_severity("pipeline_failures"),
                    f"Pipeline run {row['run_id']} failed"
                )
            )

        # Check missing records

        if check_missing and (
            row["actual_records"] < row["expected_records"]
        ):

            missing_count = (
                row["expected_records"] - row["actual_records"]
            )

            issues.append(
                create_issue(
                    pipeline,
                    "Record Count Check",
                    "MISSING_RECORDS",
                    missing_count,
                    get_severity("missing_records"),
                    f"Missing records in run {row['run_id']}"
                )
            )

        # Check delayed execution

        if check_delays and (
            row["duration_seconds"] > max_duration
        ):

            issues.append(
                create_issue(
                    pipeline,
                    "Execution Duration Check",
                    "PIPELINE_DELAY",
                    1,
                    get_severity("pipeline_delays"),
                    f"Run {row['run_id']} exceeded {max_duration} seconds"
                )
            )

    return issues


# =====================================================
# 12. VALIDATE DATA COMPLETENESS RATE
# =====================================================

def check_completeness_rate(logs_df):

    rules = load_rules()

    if not rules["validation"].get(
        "check_completeness_rate", True
    ):
        return []

    minimum_rate = rules["thresholds"][
        "minimum_completeness_rate"
    ]

    total_expected = pd.to_numeric(
        logs_df["expected_records"],
        errors="coerce"
    ).fillna(0).sum()

    total_actual = pd.to_numeric(
        logs_df["actual_records"],
        errors="coerce"
    ).fillna(0).sum()

    if total_expected <= 0:
        raise ValueError(
            "Expected record total must be greater than zero."
        )

    completeness_rate = (
        total_actual / total_expected
    ) * 100

    missing_records = max(
        0,
        total_expected - total_actual
    )

    print(
        f"Data completeness rate: {completeness_rate:.2f}%"
    )

    issues = []

    if completeness_rate < minimum_rate:

        issues.append(
            create_issue(
                "all_pipelines",
                "Data Completeness Monitoring",
                "LOW_COMPLETENESS_RATE",
                missing_records,
                get_severity("completeness_rate"),
                (
                    f"Completeness rate is {completeness_rate:.2f}%, "
                    f"below the required {minimum_rate:.2f}%"
                )
            )
        )

    return issues


# =====================================================
# 13. VALIDATE PIPELINE FAILURE RATE
# =====================================================

def check_failure_rate(logs_df):

    rules = load_rules()

    if not rules["validation"].get(
        "check_failure_rate", True
    ):
        return []

    maximum_rate = rules["thresholds"][
        "maximum_failure_rate"
    ]

    if logs_df.empty:
        raise ValueError(
            "Cannot calculate failure rate without pipeline runs."
        )

    failed_runs = (
        logs_df["status"].astype(str).str.upper() == "FAILED"
    ).sum()

    total_runs = len(logs_df)

    failure_rate = (
        failed_runs / total_runs
    ) * 100

    print(
        f"Pipeline failure rate: {failure_rate:.2f}%"
    )

    issues = []

    if failure_rate > maximum_rate:

        issues.append(
            create_issue(
                "all_pipelines",
                "Pipeline Failure Rate Monitoring",
                "HIGH_FAILURE_RATE",
                failed_runs,
                get_severity("failure_rate"),
                (
                    f"Failure rate is {failure_rate:.2f}%, "
                    f"above the allowed {maximum_rate:.2f}%"
                )
            )
        )

    return issues


# =====================================================
# 14. RUN ALL VALIDATION CHECKS
# =====================================================

def run_all_validations():

    print("\nLoading configuration...")

    rules = load_rules()

    print("Loading datasets...")

    business_df, logs_df = load_data()

    all_issues = []

    validation_settings = rules["validation"]

    # Business data validation

    checks = [
        (
            "check_missing_values",
            "Checking missing values...",
            check_missing_values,
            business_df
        ),
        (
            "check_duplicate_records",
            "Checking duplicate records...",
            check_duplicates,
            business_df
        ),
        (
            "check_invalid_values",
            "Checking invalid values...",
            check_invalid_values,
            business_df
        ),
        (
            "check_schema_changes",
            "Checking schema changes...",
            check_schema_changes,
            business_df
        )
    ]

    for setting, message, function, dataframe in checks:

        if validation_settings.get(setting, True):

            print(message)

            all_issues.extend(
                function(dataframe)
            )

        else:

            print(f"Skipping disabled check: {setting}")

    # Pipeline execution validation

    pipeline_settings = [
        "check_pipeline_failures",
        "check_missing_records",
        "check_pipeline_delays"
    ]

    if any(
        validation_settings.get(setting, True)
        for setting in pipeline_settings
    ):

        print("Checking pipeline execution logs...")

        all_issues.extend(
            check_pipeline_logs(logs_df)
        )

    else:

        print("Skipping pipeline execution checks.")

    # Completeness monitoring

    if validation_settings.get(
        "check_completeness_rate", True
    ):

        print("Checking data completeness rate...")

        all_issues.extend(
            check_completeness_rate(logs_df)
        )

    # Failure rate monitoring

    if validation_settings.get(
        "check_failure_rate", True
    ):

        print("Checking overall pipeline failure rate...")

        all_issues.extend(
            check_failure_rate(logs_df)
        )

    # Create validation DataFrame

    issues_df = pd.DataFrame(
        all_issues,
        columns=[
            "pipeline_name",
            "check_name",
            "issue_type",
            "affected_records",
            "severity",
            "description",
            "detected_at"
        ]
    )

    # Save detailed validation report

    issues_df.to_csv(
        PROCESSED_DATA_DIR / "validation_issues.csv",
        index=False
    )

    # Generate validation summary

    summary = {
        "total_issues": len(issues_df),

        "critical_issues": int(
            (issues_df["severity"] == "CRITICAL").sum()
        ),

        "high_issues": int(
            (issues_df["severity"] == "HIGH").sum()
        ),

        "medium_issues": int(
            (issues_df["severity"] == "MEDIUM").sum()
        ),

        "total_affected_records": int(
            issues_df["affected_records"].sum()
        )
    }

    # Save summary JSON

    with open(
        PROCESSED_DATA_DIR / "validation_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(summary, file, indent=4)

    # Display results

    print("\n======================================")
    print("VALIDATION COMPLETED")
    print("======================================")

    print(f"Total issues detected: {summary['total_issues']}")
    print(f"Critical issues: {summary['critical_issues']}")
    print(f"High issues: {summary['high_issues']}")
    print(f"Medium issues: {summary['medium_issues']}")

    print(
        "\nDetailed report saved to:",
        PROCESSED_DATA_DIR / "validation_issues.csv"
    )

    print(
        "\nSummary saved to:",
        PROCESSED_DATA_DIR / "validation_summary.json"
    )

    return issues_df


# =====================================================
# 15. MAIN EXECUTION
# =====================================================

if __name__ == "__main__":

    run_all_validations()
