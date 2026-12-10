
from pathlib import Path
import sqlite3
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

DB_PATH = ROOT / "data" / "processed" / "pipeline_monitoring.db"
SQL_PATH = ROOT / "sql" / "monitoring_queries.sql"

REPORT_DIR = ROOT / "reports" / "sql_analysis"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def run_sql_analysis():

    if not DB_PATH.exists():
        raise FileNotFoundError("SQLite database not found.")

    if not SQL_PATH.exists():
        raise FileNotFoundError("SQL query file not found.")

    sql_text = SQL_PATH.read_text(encoding="utf-8")

    # Split SQL statements and ignore empty sections
    statements = [
        statement.strip()
        for statement in sql_text.split(";")
        if statement.strip()
    ]

    connection = sqlite3.connect(DB_PATH)

    try:

        for index, statement in enumerate(statements, start=1):

            # Ignore comment-only statements
            executable_lines = [
                line for line in statement.splitlines()
                if line.strip() and not line.strip().startswith("--")
            ]

            if not executable_lines:
                continue

            query = "\n".join(executable_lines)

            print("\n" + "=" * 65)
            print(f"SQL QUERY {index}")
            print("=" * 65)

            result = pd.read_sql_query(query, connection)

            print(result.to_string(index=False))

            output_file = (
                REPORT_DIR / f"query_{index:02d}_result.csv"
            )

            result.to_csv(output_file, index=False)

            print(f"\nSaved: {output_file}")

    finally:
        connection.close()

    print("\n========================================")
    print("SQL ANALYSIS COMPLETED")
    print("========================================")

    print(f"Results saved in: {REPORT_DIR}")


if __name__ == "__main__":
    run_sql_analysis()
