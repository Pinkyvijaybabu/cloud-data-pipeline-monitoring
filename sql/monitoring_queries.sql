
-- =====================================================
-- CLOUD DATA PIPELINE MONITORING
-- SQL BUSINESS ANALYSIS
-- Database: pipeline_monitoring.db
-- =====================================================


-- QUERY 1: Overall pipeline execution statistics

SELECT
    COUNT(*) AS total_runs,
    SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END)
        AS successful_runs,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END)
        AS failed_runs,
    SUM(CASE WHEN status = 'WARNING' THEN 1 ELSE 0 END)
        AS warning_runs,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS success_rate
FROM pipeline_logs;


-- QUERY 2: Pipeline-wise reliability ranking

SELECT
    pipeline_name,
    COUNT(*) AS total_runs,
    SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END)
        AS successful_runs,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END)
        AS failed_runs,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS success_rate
FROM pipeline_logs
GROUP BY pipeline_name
ORDER BY success_rate ASC;


-- QUERY 3: Pipeline-wise missing record analysis

SELECT
    pipeline_name,
    SUM(expected_records) AS expected_records,
    SUM(actual_records) AS actual_records,
    SUM(missing_records) AS missing_records,
    ROUND(
        100.0 * SUM(actual_records)
        / SUM(expected_records), 2
    ) AS completeness_percentage
FROM pipeline_logs
GROUP BY pipeline_name
ORDER BY missing_records DESC;


-- QUERY 4: Pipeline execution duration analysis

SELECT
    pipeline_name,
    ROUND(AVG(duration_seconds), 2)
        AS average_duration_seconds,
    MAX(duration_seconds)
        AS maximum_duration_seconds,
    MIN(duration_seconds)
        AS minimum_duration_seconds
FROM pipeline_logs
GROUP BY pipeline_name
ORDER BY average_duration_seconds DESC;


-- QUERY 5: Most common data-quality issues

SELECT
    issue_type,
    severity,
    SUM(issue_events) AS total_issue_events,
    SUM(affected_records) AS affected_records
FROM issue_summary
GROUP BY issue_type, severity
ORDER BY affected_records DESC;


-- QUERY 6: Failed pipeline execution details

SELECT
    run_id,
    pipeline_name,
    start_time,
    duration_seconds,
    status,
    error_message
FROM pipeline_logs
WHERE status = 'FAILED'
ORDER BY start_time DESC;


-- QUERY 7: Duplicate record analysis

SELECT
    record_id,
    COUNT(*) AS occurrence_count
FROM business_records
GROUP BY record_id
HAVING COUNT(*) > 1
ORDER BY occurrence_count DESC;


-- QUERY 8: Invalid transaction analysis

SELECT
    pipeline_name,
    COUNT(*) AS invalid_transaction_count,
    ROUND(MIN(transaction_amount), 2)
        AS lowest_transaction_amount
FROM business_records
WHERE transaction_amount < 0
GROUP BY pipeline_name;


-- QUERY 9: Missing customer information

SELECT
    pipeline_name,
    COUNT(*) AS missing_customer_records
FROM business_records
WHERE customer_id IS NULL
GROUP BY pipeline_name
ORDER BY missing_customer_records DESC;


-- QUERY 10: Pipeline status distribution

SELECT
    pipeline_name,
    status,
    COUNT(*) AS run_count,
    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (
            PARTITION BY pipeline_name
        ), 2
    ) AS status_percentage
FROM pipeline_logs
GROUP BY pipeline_name, status
ORDER BY pipeline_name, run_count DESC;


-- QUERY 11: Overall data completeness

SELECT
    SUM(expected_records) AS total_expected_records,
    SUM(actual_records) AS total_actual_records,
    SUM(missing_records) AS total_missing_records,
    ROUND(
        100.0 * SUM(actual_records)
        / SUM(expected_records), 2
    ) AS overall_completeness_percentage
FROM pipeline_logs;


-- QUERY 12: Critical and high-severity issue monitoring

SELECT
    severity,
    COUNT(*) AS issue_events,
    SUM(affected_records) AS affected_records
FROM validation_issues
WHERE severity IN ('CRITICAL', 'HIGH')
GROUP BY severity
ORDER BY affected_records DESC;
