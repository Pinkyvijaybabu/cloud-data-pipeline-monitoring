
from pathlib import Path
import sqlite3
import pandas as pd
import json


# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

DB_PATH = PROCESSED / "pipeline_monitoring.db"


# ==========================================
# 2. LOAD DATASETS
# ==========================================

def load_datasets():

    datasets = {
        "business_records": RAW / "business_records.csv",
        "pipeline_logs": RAW / "pipeline_logs.csv",
        "quality_events": RAW / "quality_events.csv",
        "validation_issues": PROCESSED / "validation_issues.csv",
        "pipeline_performance": PROCESSED / "pipeline_performance.csv",
        "issue_summary": PROCESSED / "issue_summary.csv"
    }

    dataframes = {}

    for table_name, file_path in datasets.items():

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing file: {file_path}"
            )

        dataframes[table_name] = pd.read_csv(file_path)

    return dataframes


# ==========================================
# 3. LOAD DATA INTO SQLITE
# ==========================================

def load_into_database(dataframes):

    connection = sqlite3.connect(DB_PATH)

    try:

        for table_name, dataframe in dataframes.items():

            dataframe.to_sql(
                name=table_name,
                con=connection,
                if_exists="replace",
                index=False
            )

            print(
                f"Loaded {len(dataframe)} rows "
                f"into {table_name}"
            )

        # Load overall KPI summary as a SQL table

        kpi_path = PROCESSED / "overall_kpis.json"

        if kpi_path.exists():

            with open(
                kpi_path,
                "r",
                encoding="utf-8"
            ) as file:

                kpis = json.load(file)

            kpi_df = pd.DataFrame(
                [kpis]
            )

            kpi_df.to_sql(
                name="overall_kpis",
                con=connection,
                if_exists="replace",
                index=False
            )

            print("Loaded overall_kpis")

        connection.commit()

    finally:
        connection.close()


# ==========================================
# 4. VERIFY DATABASE TABLES
# ==========================================

def verify_database():

    connection = sqlite3.connect(DB_PATH)

    try:

        tables = pd.read_sql_query(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name;
            """,
            connection
        )

        print("\nDATABASE TABLES")
        print(tables.to_string(index=False))

        print("\nTABLE ROW COUNTS")

        for table in tables["name"]:

            count = pd.read_sql_query(
                f'SELECT COUNT(*) AS total FROM "{table}"',
                connection
            )

            print(
                f"{table}: {count.iloc[0]['total']} rows"
            )

    finally:
        connection.close()


# ==========================================
# 5. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    print("\nLoading project datasets...")

    datasets = load_datasets()

    print("\nCreating SQL database...")

    load_into_database(datasets)

    print("\nVerifying SQL database...")

    verify_database()

    print("\n====================================")
    print("SQL DATABASE CREATED SUCCESSFULLY")
    print("====================================")

    print(f"Database location: {DB_PATH}")
