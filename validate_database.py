"""
Phase 11: Automated Database Validation Script
Executes sql/06_data_validation.sql and verifies row counts, foreign keys,
and PASS/FAIL status for every critical check.
"""

import os
from pathlib import Path
import psycopg2
from dotenv import load_dotenv


def get_connection(project_root: Path):
    load_dotenv(project_root / ".env")
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=int(os.getenv("PGPORT", "5432")),
        dbname=os.getenv("PGDATABASE", "tata_1mg_pharma_analytics"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", ""),
    )


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    val_sql = (project_root / "sql" / "06_data_validation.sql").read_text(encoding="utf-8")

    conn = get_connection(project_root)
    try:
        with conn.cursor() as cur:
            cur.execute(val_sql)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]

        critical_failures = [r for r in rows if r[2] == "CRITICAL" and r[4] != "PASS"]
        print(f"Executed {len(rows)} validation checks. Critical failures: {len(critical_failures)}")
        for r in rows:
            print(f"  [{r[4]:<4}] {r[0]} - {r[1]} (severity={r[2]}, failed_count={r[3]})")

        return 1 if critical_failures else 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
