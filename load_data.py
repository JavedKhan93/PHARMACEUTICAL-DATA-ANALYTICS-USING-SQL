"""
Phase 6 & 7: PostgreSQL Bulk Loader
Loads cleaned real catalogue CSVs (data/processed/) and clearly labelled
synthetic operational CSVs (data/synthetic/) into PostgreSQL using COPY,
then synchronizes SERIAL/BIGSERIAL sequences and validates row counts.
"""

import os
from pathlib import Path
import psycopg2
from dotenv import load_dotenv


TABLE_LOAD_ORDER = [
    ("categories", "processed/categories.csv", ["category_id", "category_name", "parent_group", "data_source", "is_synthetic"]),
    ("manufacturers", "processed/manufacturers.csv", ["manufacturer_id", "manufacturer_name", "normalized_name", "country", "is_active", "data_source", "is_synthetic"]),
    (
        "medicines",
        "processed/medicines.csv",
        [
            "medicine_id", "sku_code", "medicine_name", "clean_product_name", "salt_composition",
            "clean_salt", "dosage_form", "strength_text", "pack_variant_seq", "category_id",
            "manufacturer_id", "mrp_inr", "price_raw", "is_price_available", "description",
            "side_effects", "drug_interactions", "review_count", "avg_rating",
            "raw_duplicate_count", "is_discontinued", "data_source", "is_synthetic",
        ],
    ),
    ("calendar", "synthetic/calendar.csv", ["calendar_date", "year", "quarter", "month", "month_name", "year_month", "week_of_year", "day_of_month", "day_of_week", "day_name", "is_weekend"]),
    ("branches", "synthetic/branches.csv", ["branch_id", "branch_code", "branch_name", "city", "state", "region", "city_tier", "branch_type", "opened_date", "is_active", "data_source", "is_synthetic"]),
    ("suppliers", "synthetic/suppliers.csv", ["supplier_id", "supplier_code", "supplier_name", "contact_person", "phone", "email", "city", "state", "gstin", "lead_time_days", "reliability_score", "is_active", "data_source", "is_synthetic"]),
    ("customers", "synthetic/customers.csv", ["customer_id", "customer_code", "full_name", "gender", "age_group", "phone", "email", "city", "state", "pincode", "registration_date", "loyalty_tier", "data_source", "is_synthetic"]),
    ("purchases", "synthetic/purchases.csv", ["purchase_id", "po_number", "supplier_id", "branch_id", "order_date", "expected_delivery_date", "actual_delivery_date", "purchase_status", "total_cost_inr", "data_source", "is_synthetic"]),
    ("purchase_items", "synthetic/purchase_items.csv", ["purchase_item_id", "purchase_id", "medicine_id", "batch_number", "manufacture_date", "expiry_date", "quantity_ordered", "quantity_received", "unit_cost_inr", "line_cost_inr", "data_source", "is_synthetic"]),
    ("inventory", "synthetic/inventory.csv", ["inventory_id", "branch_id", "medicine_id", "batch_number", "manufacture_date", "expiry_date", "quantity_on_hand", "reorder_level", "unit_cost_inr", "last_updated", "data_source", "is_synthetic"]),
    ("sales", "synthetic/sales.csv", ["sale_id", "order_number", "customer_id", "branch_id", "order_date", "order_timestamp", "order_status", "payment_method", "gross_amount_inr", "discount_amount_inr", "net_amount_inr", "data_source", "is_synthetic"]),
    ("sales_items", "synthetic/sales_items.csv", ["sales_item_id", "sale_id", "medicine_id", "quantity", "unit_mrp_inr", "discount_pct", "unit_selling_price_inr", "unit_cost_inr", "discount_amount_inr", "line_total_inr", "data_source", "is_synthetic"]),
    ("inventory_movements", "synthetic/inventory_movements.csv", ["movement_id", "branch_id", "medicine_id", "batch_number", "movement_date", "movement_type", "quantity_change", "reference_type", "reference_id", "notes", "data_source", "is_synthetic"]),
    ("price_history", "synthetic/price_history.csv", ["price_history_id", "medicine_id", "effective_date", "old_mrp_inr", "new_mrp_inr", "change_pct", "change_reason", "data_source", "is_synthetic"]),
]

SERIAL_SEQUENCES = [
    ("categories", "category_id"),
    ("manufacturers", "manufacturer_id"),
    ("medicines", "medicine_id"),
    ("branches", "branch_id"),
    ("suppliers", "supplier_id"),
    ("customers", "customer_id"),
    ("purchases", "purchase_id"),
    ("purchase_items", "purchase_item_id"),
    ("inventory", "inventory_id"),
    ("sales", "sale_id"),
    ("sales_items", "sales_item_id"),
    ("inventory_movements", "movement_id"),
    ("price_history", "price_history_id"),
]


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
    data_dir = project_root / "data"

    conn = get_connection(project_root)
    conn.autocommit = False
    try:
        with conn.cursor() as cur:
            # Truncate all tables cleanly before idempotent reload
            table_names = ", ".join(t[0] for t in reversed(TABLE_LOAD_ORDER))
            cur.execute(f"TRUNCATE TABLE {table_names} RESTART IDENTITY CASCADE;")

            for table_name, rel_csv, cols in TABLE_LOAD_ORDER:
                csv_path = data_dir / rel_csv
                if not csv_path.exists():
                    raise FileNotFoundError(f"Missing CSV file for {table_name}: {csv_path}")
                col_list = ", ".join(cols)
                copy_sql = f"COPY {table_name} ({col_list}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE, NULL '');"
                with csv_path.open("r", encoding="utf-8") as f:
                    cur.copy_expert(copy_sql, f)
                cur.execute(f"SELECT COUNT(*) FROM {table_name};")
                cnt = cur.fetchone()[0]
                print(f"Loaded {table_name:<22} -> {cnt:>8,} rows ({rel_csv})")

            # Synchronize SERIAL/BIGSERIAL sequences to MAX(pk)
            for tbl, pk in SERIAL_SEQUENCES:
                cur.execute(
                    f"SELECT setval(pg_get_serial_sequence('{tbl}', '{pk}'), COALESCE((SELECT MAX({pk}) FROM {tbl}), 1), TRUE);"
                )
        conn.commit()
        print("All tables loaded and sequences synchronized successfully.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
