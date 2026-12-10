
from pathlib import Path
import pandas as pd
import json


# =====================================================
# 1. PROJECT PATHS
# =====================================================

ROOT = Path(__file__).resolve().parent.parent

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. LOAD DATASETS
# =====================================================

def load_datasets():

    logs = pd.read_csv(
        RAW / "pipeline_logs.csv"
    )

    issues = pd.read_csv(
        PROCESSED / "validation_issues.csv"
    )

    return logs, issues


# =====================================================
# 3. CALCULATE OVERALL KPIs
# =====================================================

def calculate_overall_kpis(logs, issues):

    total_runs = len(logs)

    successful_runs = (
        logs["status"] == "SUCCESS"
    ).sum()

    failed_runs = (
        logs["status"] == "FAILED"
    ).sum()

    warning_runs = (
        logs["status"] == "WARNING"
    ).sum()

    success_rate = (
        successful_runs / total_runs * 100
        if total_runs > 0 else 0
    )

    total_expected = logs["expected_records"].sum()
    total_actual = logs["actual_records"].sum()
    total_missing = logs["missing_records"].sum()

    record_completeness = (
        total_actual / total_expected * 100
        if total_expected > 0 else 0
    )

    average_duration = logs[
        "duration_seconds"
    ].mean()

    total_issues = len(issues)

    critical_issues = (
        issues["severity"] == "CRITICAL"
    ).sum()

    high_issues = (
        issues["severity"] == "HIGH"
    ).sum()

    medium_issues = (
        issues["severity"] == "MEDIUM"
    ).sum()

    return {
        "total_pipeline_runs": int(total_runs),
        "successful_runs": int(successful_runs),
        "failed_runs": int(failed_runs),
        "warning_runs": int(warning_runs),
        "pipeline_success_rate": round(success_rate, 2),
        "total_expected_records": int(total_expected),
        "total_actual_records": int(total_actual),
        "total_missing_records": int(total_missing),
        "record_completeness_rate": round(
            record_completeness, 2
        ),
        "average_duration_seconds": round(
            average_duration, 2
        ),
        "total_validation_issues": int(total_issues),
        "critical_issues": int(critical_issues),
        "high_issues": int(high_issues),
        "medium_issues": int(medium_issues)
    }


# =====================================================
# 4. PIPELINE LEVEL PERFORMANCE
# =====================================================

def calculate_pipeline_performance(logs):

    performance = logs.groupby(
        "pipeline_name"
    ).agg(
        total_runs=("run_id", "count"),
        successful_runs=(
            "status",
            lambda x: (x == "SUCCESS").sum()
        ),
        failed_runs=(
            "status",
            lambda x: (x == "FAILED").sum()
        ),
        expected_records=(
            "expected_records",
            "sum"
        ),
        actual_records=(
            "actual_records",
            "sum"
        ),
        missing_records=(
            "missing_records",
            "sum"
        ),
        average_duration=(
            "duration_seconds",
            "mean"
        )
    ).reset_index()

    performance["success_rate"] = (
        performance["successful_runs"]
        / performance["total_runs"] * 100
    ).round(2)

    performance["completeness_rate"] = (
        performance["actual_records"]
        / performance["expected_records"] * 100
    ).round(2)

    performance["average_duration"] = (
        performance["average_duration"]
    ).round(2)

    return performance


# =====================================================
# 5. ISSUE TYPE SUMMARY
# =====================================================

def calculate_issue_summary(issues):

    issue_summary = issues.groupby(
        ["issue_type", "severity"]
    ).agg(
        issue_events=("issue_type", "count"),
        affected_records=("affected_records", "sum")
    ).reset_index()

    return issue_summary


# =====================================================
# 6. SAVE REPORTS
# =====================================================

def save_reports(overall, performance, issue_summary):

    with open(
        PROCESSED / "overall_kpis.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(overall, file, indent=4)

    performance.to_csv(
        PROCESSED / "pipeline_performance.csv",
        index=False
    )

    issue_summary.to_csv(
        PROCESSED / "issue_summary.csv",
        index=False
    )


# =====================================================
# 7. MAIN MONITORING EXECUTION
# =====================================================

def run_monitoring():

    print("\nLoading monitoring datasets...")

    logs, issues = load_datasets()

    print("Calculating overall KPIs...")

    overall = calculate_overall_kpis(
        logs, issues
    )

    print("Calculating pipeline performance...")

    performance = calculate_pipeline_performance(
        logs
    )

    print("Summarizing validation issues...")

    issue_summary = calculate_issue_summary(
        issues
    )

    print("Saving monitoring reports...")

    save_reports(
        overall,
        performance,
        issue_summary
    )

    print("\n======================================")
    print("MONITORING REPORT COMPLETED")
    print("======================================")

    print("\nOVERALL KPIs")

    for key, value in overall.items():
        print(f"{key}: {value}")

    print("\nPIPELINE PERFORMANCE")

    print(performance.to_string(index=False))

    print("\nISSUE SUMMARY")

    print(issue_summary.to_string(index=False))

    print("\nReports saved in:")
    print(PROCESSED)


if __name__ == "__main__":
    run_monitoring()
