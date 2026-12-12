"""
Phase 9 & 10 & 12: SQL Execution & Query Result Exporter
Executes SQL scripts against PostgreSQL, captures actual query outputs as CSVs
in reports/query_results/, creates KPI views (15_views.sql), and captures
EXPLAIN (ANALYZE, BUFFERS) benchmarks from 16_indexes_optimization.sql.
"""

import os
import re
from pathlib import Path
import pandas as pd
import psycopg2
from dotenv import load_dotenv


QUERY_HEADER_RE = re.compile(r"^--\s*(Q\d{2})\s*:\s*(.+)$", re.MULTILINE)


def get_connection(project_root: Path):
    load_dotenv(project_root / ".env")
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=int(os.getenv("PGPORT", "5432")),
        dbname=os.getenv("PGDATABASE", "tata_1mg_pharma_analytics"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", ""),
    )


def split_named_queries(sql_text: str):
    """Split SQL file into (query_id, title, sql_body) blocks marked by '-- Qxx: Title'."""
    matches = list(QUERY_HEADER_RE.finditer(sql_text))
    if not matches:
        return [("Q01", "Full Script", sql_text.strip())]
    blocks = []
    for idx, m in enumerate(matches):
        qid = m.group(1)
        title = m.group(2).strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(sql_text)
        body = sql_text[start:end].strip()
        # Strip trailing comment-only lines if any
        if body:
            blocks.append((qid, title, body))
    return blocks


def execute_script_statements(conn, sql_path: Path):
    """Execute a DDL/view/index script statement by statement."""
    sql_text = sql_path.read_text(encoding="utf-8")
    # Remove single-line comments before splitting on ';' safely for our clean DDL scripts
    lines = [ln for ln in sql_text.splitlines() if not ln.strip().startswith("--")]
    cleaned = "\n".join(lines)
    stmts = [s.strip() for s in cleaned.split(";") if s.strip()]
    results = []
    with conn.cursor() as cur:
        for stmt in stmts:
            cur.execute(stmt)
            if cur.description is not None:
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                results.append((stmt, cols, rows))
    conn.commit()
    return results


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    sql_dir = project_root / "sql"
    out_root = project_root / "reports" / "query_results"
    out_root.mkdir(parents=True, exist_ok=True)

    conn = get_connection(project_root)
    conn.autocommit = False

    try:
        # 1. Create / refresh reusable views & materialized view (15_views.sql)
        views_sql = sql_dir / "15_views.sql"
        print(f"Applying views: {views_sql.name}")
        execute_script_statements(conn, views_sql)

        # 2. Run index optimization & capture EXPLAIN ANALYZE benchmarks (16_indexes_optimization.sql)
        opt_sql = sql_dir / "16_indexes_optimization.sql"
        print(f"Running index optimization & EXPLAIN ANALYZE: {opt_sql.name}")
        opt_results = execute_script_statements(conn, opt_sql)
        bench_lines = [
            "# PostgreSQL EXPLAIN (ANALYZE, BUFFERS) Optimization Benchmark",
            "",
        ]
        for idx, (stmt, cols, rows) in enumerate(opt_results, start=1):
            phase = "BEFORE INDEXING" if idx <= 3 else "AFTER INDEXING"
            q_num = idx if idx <= 3 else idx - 3
            bench_lines.append(f"## Benchmark Query {q_num} ({phase})")
            bench_lines.append("```sql")
            bench_lines.append(stmt + ";")
            bench_lines.append("```")
            bench_lines.append("```text")
            for r in rows:
                bench_lines.append(str(r[0]))
            bench_lines.append("```")
            bench_lines.append("")
        (out_root / "16_optimization_benchmark.txt").write_text("\n".join(bench_lines), encoding="utf-8")

        # 3. Execute & export all analytical SQL scripts + validation + KPI queries
        analysis_files = [
            "06_data_validation.sql",
            "07_basic_analysis.sql",
            "08_intermediate_analysis.sql",
            "09_advanced_analysis.sql",
            "10_sales_analysis.sql",
            "11_inventory_analysis.sql",
            "12_supplier_analysis.sql",
            "13_pricing_analysis.sql",
            "14_business_kpis.sql",
        ]

        manifest = []
        total_queries = 0
        with conn.cursor() as cur:
            for fname in analysis_files:
                fpath = sql_dir / fname
                mod_slug = fpath.stem
                mod_dir = out_root / mod_slug
                mod_dir.mkdir(parents=True, exist_ok=True)
                blocks = split_named_queries(fpath.read_text(encoding="utf-8"))
                print(f"Executing {fname} ({len(blocks)} queries)...")
                for qid, title, body in blocks:
                    stmt = body.rstrip().rstrip(";")
                    cur.execute(stmt)
                    cols = [d[0] for d in cur.description]
                    rows = cur.fetchall()
                    df_res = pd.DataFrame(rows, columns=cols)
                    csv_out = mod_dir / f"{qid}.csv"
                    df_res.to_csv(csv_out, index=False)
                    total_queries += 1
                    manifest.append(
                        {
                            "script": fname,
                            "query_id": qid,
                            "title": title,
                            "row_count": len(df_res),
                            "output_csv": str(csv_out.relative_to(project_root)),
                        }
                    )

        pd.DataFrame(manifest).to_csv(out_root / "execution_manifest.csv", index=False)
        print(f"Successfully executed and exported {total_queries} SQL queries.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
