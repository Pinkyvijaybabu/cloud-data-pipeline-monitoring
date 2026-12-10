
import pandas as pd

from src.validators import (
    check_missing_values,
    check_duplicates,
    check_invalid_values,
    check_schema_changes,
    check_pipeline_logs
)


# =====================================================
# TEST 1: MISSING VALUES
# =====================================================

def test_missing_values():

    df = pd.DataFrame({
        "record_id": [1, 2],
        "pipeline_name": ["customer", "customer"],
        "customer_id": [None, "C002"],
        "transaction_amount": [100, 200]
    })

    issues = check_missing_values(df)

    assert len(issues) == 1
    assert issues[0]["issue_type"] == "MISSING_VALUES"
    assert issues[0]["affected_records"] == 1


# =====================================================
# TEST 2: DUPLICATE RECORDS
# =====================================================

def test_duplicate_records():

    df = pd.DataFrame({
        "record_id": [1, 2, 2],
        "pipeline_name": ["customer"] * 3,
        "customer_id": ["C001", "C002", "C002"],
        "transaction_amount": [100, 200, 200]
    })

    issues = check_duplicates(df)

    assert len(issues) == 1
    assert issues[0]["issue_type"] == "DUPLICATE_RECORDS"
    assert issues[0]["affected_records"] == 1


# =====================================================
# TEST 3: INVALID VALUES
# =====================================================

def test_invalid_values():

    df = pd.DataFrame({
        "transaction_amount": [100, -50, 200],
        "record_count": [10, 20, -5]
    })

    issues = check_invalid_values(df)

    assert len(issues) == 2

    assert issues[0]["issue_type"] == "INVALID_VALUES"
    assert issues[0]["affected_records"] == 1

    assert issues[1]["issue_type"] == "INVALID_VALUES"
    assert issues[1]["affected_records"] == 1


# =====================================================
# TEST 4: SCHEMA CHANGES
# =====================================================

def test_schema_changes():

    df = pd.DataFrame({
        "record_id": [1],
        "pipeline_name": ["customer"],
        "customer_id": ["C001"],
        "transaction_amount": [100],
        "record_count": [1],
        "created_at": ["2026-01-01"],
        "region": ["South"],
        "unexpected_column": ["extra"]
    })

    issues = check_schema_changes(df)

    assert len(issues) == 1
    assert issues[0]["issue_type"] == "SCHEMA_CHANGE"


# =====================================================
# TEST 5: PIPELINE FAILURE
# =====================================================

def test_pipeline_failure():

    logs = pd.DataFrame({
        "pipeline_name": ["customer"],
        "run_id": ["RUN001"],
        "status": ["FAILED"],
        "expected_records": [100],
        "actual_records": [100],
        "duration_seconds": [100]
    })

    issues = check_pipeline_logs(logs)

    failure_issues = [
        issue for issue in issues
        if issue["issue_type"] == "PIPELINE_FAILURE"
    ]

    assert len(failure_issues) == 1
    assert failure_issues[0]["severity"] == "CRITICAL"


# =====================================================
# TEST 6: MISSING PIPELINE RECORDS
# =====================================================

def test_missing_pipeline_records():

    logs = pd.DataFrame({
        "pipeline_name": ["orders"],
        "run_id": ["RUN002"],
        "status": ["SUCCESS"],
        "expected_records": [100],
        "actual_records": [90],
        "duration_seconds": [100]
    })

    issues = check_pipeline_logs(logs)

    missing_issues = [
        issue for issue in issues
        if issue["issue_type"] == "MISSING_RECORDS"
    ]

    assert len(missing_issues) == 1
    assert missing_issues[0]["affected_records"] == 10


# =====================================================
# TEST 7: PIPELINE DELAY
# =====================================================

def test_pipeline_delay():

    logs = pd.DataFrame({
        "pipeline_name": ["payments"],
        "run_id": ["RUN003"],
        "status": ["SUCCESS"],
        "expected_records": [100],
        "actual_records": [100],
        "duration_seconds": [700]
    })

    issues = check_pipeline_logs(logs)

    delay_issues = [
        issue for issue in issues
        if issue["issue_type"] == "PIPELINE_DELAY"
    ]

    assert len(delay_issues) == 1
    assert delay_issues[0]["severity"] == "MEDIUM"


# =====================================================
# TEST 8: DATA COMPLETENESS RATE
# =====================================================

def test_completeness_rate():

    logs = pd.DataFrame({
        "expected_records": [1000, 1000],
        "actual_records": [990, 980]
    })

    from src.validators import check_completeness_rate

    issues = check_completeness_rate(logs)

    assert len(issues) == 0


# =====================================================
# TEST 9: PIPELINE FAILURE RATE
# =====================================================

def test_failure_rate():

    logs = pd.DataFrame({
        "status": ["FAILED"] * 10 + ["SUCCESS"] * 90
    })

    from src.validators import check_failure_rate

    issues = check_failure_rate(logs)

    assert len(issues) == 1
    assert issues[0]["issue_type"] == "HIGH_FAILURE_RATE"
    assert issues[0]["affected_records"] == 10
    assert issues[0]["severity"] == "CRITICAL"
