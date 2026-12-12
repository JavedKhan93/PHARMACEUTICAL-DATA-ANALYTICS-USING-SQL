# Final Project Quality Audit Report

**Project:** Tata 1mg – Pharmaceutical Data Analytics Using SQL  
**Database Engine:** PostgreSQL 17.12 (`tata_1mg_pharma_analytics`)  
**Audit Date:** 2026-12-12  
**Overall Status:** **PASS**

---

## 1. Completed Modules & Deliverables

- [x] **Dataset Acquisition (`scripts/download_dataset.py`):** Untouched MIT-licensed public catalogue (`data/raw/base_catalog.json`, 301.21 MB, SHA-256 verified in `data/raw/dataset_manifest.json`).
- [x] **Data Exploration & Profiling (`scripts/inspect_dataset.py`):** Generated `reports/data_profiling_report.md` and `reports/data_quality_summary.csv`.
- [x] **Relational Database & Schema (`sql/01_database_setup.sql`, `sql/02_schema_creation.sql`):** 14 normalized 3NF tables, 15 KPI views, 1 materialized view, 41 indexes, Mermaid ER diagram (`documentation/er_diagram.mmd`).
- [x] **Data Cleaning & Transformation (`scripts/clean_dataset.py`, `sql/04_data_cleaning.sql`, `sql/05_data_transformation.sql`):** Consolidated 187,969 verbatim duplicates into 7,636 unique SKUs while preserving 143 multi-price pack-variant groups.
- [x] **Synthetic Operations (`scripts/generate_synthetic_data.py`, `RANDOM_SEED=42`):** Generated clearly labelled synthetic customers, suppliers, branches, purchases, inventory batches, sales, movements, and price history (`is_synthetic = TRUE`).
- [x] **SQL Analytics (`sql/07`–`sql/14`):** 96 analytical & KPI queries executed cleanly against PostgreSQL with CSV results saved under `reports/query_results/`.
- [x] **Optimization (`sql/16_indexes_optimization.sql`):** `EXPLAIN (ANALYZE, BUFFERS)` benchmarks captured before and after indexing (`reports/query_results/16_optimization_benchmark.txt`).
- [x] **Automated QA (`sql/06_data_validation.sql`, `scripts/validate_database.py`, `tests/`):** 15/15 critical SQL checks PASS (`1` INFO check for unpriced source SKUs) and `6/6` `pytest` tests PASS.
- [x] **Documentation & BI (`README.md`, `LICENSE_NOTES.md`, `documentation/`, `dashboard/`, `reports/business_insights.md`):** Complete portfolio documentation and 4-page Power BI specification.

---

## 2. Dataset Details & Provenance

| Layer | Source | Records | Provenance Tag |
| :--- | :--- | ---: | :--- |
| Raw Catalogue | Hugging Face `sinhal/indian-pharma-dataset-2026-augast` (`MIT`) | 195,605 | Untouched in `data/raw/` |
| Cleaned Catalogue | `scripts/clean_dataset.py` -> `medicines`, `categories`, `manufacturers` | 7,636 SKUs / 252 cats / 986 mfrs | `data_source = 'REAL_CATALOG'`, `is_synthetic = FALSE` |
| Synthetic Operations | `scripts/generate_synthetic_data.py` (`RANDOM_SEED=42`) | 11 CSV files | `data_source = 'SYNTHETIC'`, `is_synthetic = TRUE` |

---

## 3. PostgreSQL Database Object & Row Counts (Verified Live)

| Table / Object | Type | Row Count |
| :--- | :--- | ---: |
| `categories` | Table (`REAL_CATALOG`) | 252 |
| `manufacturers` | Table (`REAL_CATALOG`) | 986 |
| `medicines` | Table (`REAL_CATALOG`) | 7,636 |
| `calendar` | Table (`SYNTHETIC`) | 1,065 |
| `branches` | Table (`SYNTHETIC`) | 8 |
| `suppliers` | Table (`SYNTHETIC`) | 25 |
| `customers` | Table (`SYNTHETIC`) | 1,500 |
| `purchases` | Table (`SYNTHETIC`) | 1,250 |
| `purchase_items` | Table (`SYNTHETIC`) | 4,386 |
| `inventory` | Table (`SYNTHETIC`) | 4,229 |
| `sales` | Table (`SYNTHETIC`) | 4,718 |
| `sales_items` | Table (`SYNTHETIC`) | 11,217 |
| `inventory_movements` | Table (`SYNTHETIC`) | 15,888 |
| `price_history` | Table (`SYNTHETIC`) | 1,065 |
| `data_cleaning_log` | Audit Table | 1 |
| **KPI Views (`vw_kpi_*`)** | Views | **15** |
| **`mv_monthly_sales_summary`** | Materialized View | **1** |
| **Indexes** | PK / Unique / B-Tree / GIN `pg_trgm` / Partial | **41** |

---

## 4. Executed SQL Query Summary

- **Total Exported Analytical & KPI Queries:** **96** (`reports/query_results/execution_manifest.csv`)
  - `06_data_validation.sql`: 1 suite (16 checks)
  - `07_basic_analysis.sql`: 15 queries
  - `08_intermediate_analysis.sql`: 15 queries
  - `09_advanced_analysis.sql`: 20 queries
  - `10_sales_analysis.sql`: 9 queries
  - `11_inventory_analysis.sql`: 9 queries
  - `12_supplier_analysis.sql`: 5 queries
  - `13_pricing_analysis.sql`: 7 queries
  - `14_business_kpis.sql`: 15 KPI queries
- **SQL Concepts Demonstrated:** 3NF relational modelling, `CHECK`/`UNIQUE`/`FK` constraints, `CASE WHEN`, `FILTER (WHERE ...)`, `INNER`/`LEFT`/`RIGHT` joins, scalar & correlated subqueries, `UNION ALL`, `WITH` & `WITH RECURSIVE`, `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE`, `LAG`, `LEAD`, `FIRST_VALUE`, `LAST_VALUE`, `PERCENTILE_CONT`, `PERCENT_RANK`, rolling frames (`ROWS BETWEEN`), materialized views, and GIN trigram indexing.

---

## 5. Automated Test & Validation Results

- **`scripts/validate_database.py`:** **15/15 CRITICAL checks PASS** (`CHK-01`..`CHK-15`), `1` INFO check (`CHK-16`: 1,440 unpriced catalogue SKUs).
- **`pytest -v tests`:** **6/6 PASSED** (`test_database.py` + `test_data_quality.py`).

---

## 6. Known Limitations & Optional Next Steps

- **Limitations:** Operational transactions are simulated (`RANDOM_SEED=42`) and must not be represented as real Tata 1mg business metrics. `1,440` real catalogue SKUs lack MRP in the source dataset and are kept as `NULL`.
- **Optional Next Steps:** Connect Power BI Desktop to the `tata_1mg_pharma_analytics` PostgreSQL views using `dashboard/dashboard_requirements.md` and capture dashboard screenshots for `README.md`.
