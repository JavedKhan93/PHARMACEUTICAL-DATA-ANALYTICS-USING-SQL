"""
Phase 3: Raw Dataset Exploration & Profiling Script
Reads data/raw/base_catalog.json (without modifying it) and generates:
  - reports/data_profiling_report.md
  - reports/data_quality_summary.csv
"""

import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd


PRICE_REGEX = re.compile(r"[-+]?\d[\d,]*\.?\d*")


def parse_price_raw(val):
    """Attempt to parse price string/number into float; return (float_val_or_None, issue_tag)."""
    if val is None:
        return None, "missing_null"
    if isinstance(val, (int, float)):
        if np.isnan(val):
            return None, "missing_nan"
        if val <= 0:
            return float(val), "non_positive"
        return float(val), "numeric_ok"
    s = str(val).strip()
    if not s or s.lower() in {"na", "n/a", "null", "none", "nan", "-"}:
        return None, "missing_blank"
    m = PRICE_REGEX.search(s)
    if not m:
        return None, "unparseable_text"
    try:
        num = float(m.group(0).replace(",", ""))
    except ValueError:
        return None, "unparseable_text"
    if num <= 0:
        return num, "non_positive"
    if "₹" not in s and "rs" not in s.lower() and "inr" not in s.lower():
        return num, "missing_currency_symbol"
    return num, "valid_inr_text"


def is_blank(val) -> bool:
    if val is None:
        return True
    if isinstance(val, float) and np.isnan(val):
        return True
    if isinstance(val, str) and val.strip() == "":
        return True
    return False


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "base_catalog.json"
    reports_dir = project_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    if not raw_path.exists():
        raise FileNotFoundError(f"Raw dataset not found at {raw_path}. Run scripts/download_dataset.py first.")

    file_size_mb = raw_path.stat().st_size / (1024 * 1024)
    print(f"Loading raw JSON: {raw_path} ({file_size_mb:.2f} MB)...")
    with raw_path.open("r", encoding="utf-8") as f:
        records = json.load(f)

    total_rows = len(records)
    print(f"Loaded {total_rows:,} records.")

    # Discover all top-level keys across all records
    key_counts = Counter()
    key_types = {}
    for rec in records:
        for k, v in rec.items():
            key_counts[k] += 1
            tname = type(v).__name__
            key_types.setdefault(k, Counter())[tname] += 1

    all_keys = sorted(key_counts.keys())

    # Flatten top-level scalar fields for tabular profiling
    rows = []
    review_present = 0
    review_counts = []
    review_ratings = []
    whitespace_issues = Counter()
    price_issue_counts = Counter()
    parsed_prices = []
    currency_prefixes = Counter()

    for rec in records:
        pname = rec.get("product_name")
        salt = rec.get("salt_composition")
        mfr = rec.get("manufacturer")
        cat = rec.get("category")
        price_raw = rec.get("price")
        desc = rec.get("description")
        side_eff = rec.get("side_effects")
        drug_int = rec.get("drug_interactions")
        rev = rec.get("layer1_reviews")

        for fname, fval in [("product_name", pname), ("salt_composition", salt), ("manufacturer", mfr), ("category", cat)]:
            if isinstance(fval, str) and (fval != fval.strip() or "  " in fval):
                whitespace_issues[fname] += 1

        if isinstance(price_raw, str) and price_raw.strip():
            prefix_match = re.match(r"^[^\d\s+-]+", price_raw.strip())
            currency_prefixes[prefix_match.group(0) if prefix_match else "<none>"] += 1

        p_num, p_tag = parse_price_raw(price_raw)
        price_issue_counts[p_tag] += 1
        if p_num is not None and p_num > 0:
            parsed_prices.append(p_num)

        if isinstance(rev, dict) and rev:
            review_present += 1
            if isinstance(rev.get("review_count"), (int, float)):
                review_counts.append(rev["review_count"])
            if isinstance(rev.get("avg_rating"), (int, float)):
                review_ratings.append(rev["avg_rating"])

        rows.append(
            {
                "product_name": pname,
                "salt_composition": salt,
                "manufacturer": mfr,
                "price_raw": price_raw,
                "price_num": p_num,
                "price_tag": p_tag,
                "category": cat,
                "description": desc,
                "side_effects": side_eff,
                "drug_interactions": drug_int if isinstance(drug_int, str) else json.dumps(drug_int) if drug_int is not None else None,
                "_clean_salt": rec.get("_clean_salt"),
                "_clean_product": rec.get("_clean_product"),
                "has_reviews": isinstance(rev, dict) and bool(rev),
            }
        )

    df = pd.DataFrame(rows)

    # Column-level quality summary
    quality_rows = []
    for col in df.columns:
        null_cnt = int(df[col].isna().sum())
        blank_cnt = int(df[col].apply(lambda x: isinstance(x, str) and x.strip() == "").sum())
        non_empty = total_rows - null_cnt - blank_cnt
        uniq_cnt = int(df[col].dropna().astype(str).str.strip().nunique())
        quality_rows.append(
            {
                "column_name": col,
                "inferred_dtype": str(df[col].dtype),
                "total_rows": total_rows,
                "non_empty_rows": non_empty,
                "null_count": null_cnt,
                "blank_string_count": blank_cnt,
                "missing_pct": round((null_cnt + blank_cnt) * 100.0 / total_rows, 4),
                "unique_trimmed_values": uniq_cnt,
            }
        )

    quality_df = pd.DataFrame(quality_rows)
    quality_csv_path = reports_dir / "data_quality_summary.csv"
    quality_df.to_csv(quality_csv_path, index=False)

    # Duplicate analysis
    norm_name = df["product_name"].fillna("").astype(str).str.strip().str.lower()
    norm_salt = df["salt_composition"].fillna("").astype(str).str.strip().str.lower()
    norm_mfr = df["manufacturer"].fillna("").astype(str).str.strip().str.lower()
    norm_cat = df["category"].fillna("").astype(str).str.strip().str.lower()

    dup_exact_4 = int(
        pd.DataFrame({"n": norm_name, "s": norm_salt, "m": norm_mfr, "p": df["price_raw"].fillna("").astype(str).str.strip()})
        .duplicated(keep="first")
        .sum()
    )
    dup_name_mfr_salt = int(pd.DataFrame({"n": norm_name, "s": norm_salt, "m": norm_mfr}).duplicated(keep="first").sum())
    dup_name_only = int(norm_name.duplicated(keep="first").sum())
    dup_name_diff_mfr = int(
        (df.assign(_n=norm_name, _m=norm_mfr).groupby("_n")["_m"].nunique() > 1).sum()
    )

    # Price distribution & outliers (IQR + percentiles)
    price_series = pd.Series(parsed_prices, dtype="float64")
    q1 = float(price_series.quantile(0.25))
    median_p = float(price_series.quantile(0.50))
    q3 = float(price_series.quantile(0.75))
    iqr = q3 - q1
    upper_fence = q3 + 1.5 * iqr
    extreme_fence = q3 + 3.0 * iqr
    p95 = float(price_series.quantile(0.95))
    p99 = float(price_series.quantile(0.99))
    outliers_iqr = int((price_series > upper_fence).sum())
    outliers_extreme = int((price_series > extreme_fence).sum())

    price_buckets = pd.cut(
        price_series,
        bins=[0, 50, 100, 250, 500, 1000, 5000, float("inf")],
        labels=["0-50", "50-100", "100-250", "250-500", "500-1000", "1000-5000", ">5000"],
    ).value_counts().sort_index()

    # Manufacturer & Category distributions
    mfr_clean_preview = df["manufacturer"].dropna().astype(str).str.strip()
    mfr_case_variants = mfr_clean_preview.nunique() - mfr_clean_preview.str.lower().nunique()
    top_mfrs = mfr_clean_preview.value_counts().head(15)

    cat_clean_preview = df["category"].dropna().astype(str).str.strip()
    cat_case_variants = cat_clean_preview.nunique() - cat_clean_preview.str.lower().nunique()
    top_cats = cat_clean_preview.value_counts().head(15)

    top_expensive = (
        df[df["price_num"].notna()]
        .sort_values("price_num", ascending=False)
        .head(10)[["product_name", "manufacturer", "category", "price_raw", "price_num"]]
    )
    top_cheapest = (
        df[df["price_num"].notna() & (df["price_num"] > 0)]
        .sort_values("price_num", ascending=True)
        .head(10)[["product_name", "manufacturer", "category", "price_raw", "price_num"]]
    )

    # Write detailed Markdown profiling report
    md_lines = [
        "# Raw Dataset Profiling Report",
        "",
        f"**Generated (UTC):** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"**Source File:** `data/raw/base_catalog.json` ({file_size_mb:.2f} MB, JSON array)",
        "**Source Repository:** `https://huggingface.co/datasets/sinhal/indian-pharma-dataset-2026-augast` (MIT License)",
        "",
        "## 1. File Format & Structural Overview",
        f"- **Format:** JSON (array of objects)",
        f"- **Total Raw Records:** `{total_rows:,}`",
        f"- **Discovered Top-Level Keys ({len(all_keys)}):** `{', '.join(all_keys)}`",
        f"- **Records with `layer1_reviews`:** `{review_present:,}` ({review_present * 100.0 / total_rows:.2f}%)",
        "",
        "### Key Presence & Python Types",
        "| Key | Present Count | Observed Types |",
        "| :--- | ---: | :--- |",
    ]
    for k in all_keys:
        t_str = ", ".join(f"{t}: {c:,}" for t, c in key_types[k].items())
        md_lines.append(f"| `{k}` | {key_counts[k]:,} | {t_str} |")

    md_lines.extend(
        [
            "",
            "## 2. Missing Value & Uniqueness Summary",
            "| Column | Type | Non-Empty | Nulls | Blanks | Missing % | Unique (Trimmed) |",
            "| :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for r in quality_rows:
        md_lines.append(
            f"| `{r['column_name']}` | `{r['inferred_dtype']}` | {r['non_empty_rows']:,} | {r['null_count']:,} | {r['blank_string_count']:,} | {r['missing_pct']:.2f}% | {r['unique_trimmed_values']:,} |"
        )

    md_lines.extend(
        [
            "",
            "## 3. Duplicate & Inconsistency Analysis",
            f"- **Exact duplicates** (`product_name` + `salt_composition` + `manufacturer` + `price_raw`, case-insensitive trimmed): `{dup_exact_4:,}`",
            f"- **Same product + salt + manufacturer** (ignoring price): `{dup_name_mfr_salt:,}`",
            f"- **Repeated `product_name`** across all rows: `{dup_name_only:,}`",
            f"- **Same `product_name` with different manufacturers:** `{dup_name_diff_mfr:,}` distinct names",
            f"- **Manufacturer case/casing discrepancies** (exact trimmed vs lowercased): `{mfr_case_variants:,}` variants",
            f"- **Category case/casing discrepancies** (exact trimmed vs lowercased): `{cat_case_variants:,}` variants",
            "- **Whitespace issues (leading/trailing or double spaces):**",
        ]
    )
    for k, v in whitespace_issues.items():
        md_lines.append(f"  - `{k}`: `{v:,}` rows")

    md_lines.extend(
        [
            "",
            "## 4. Price Parsing & Distribution (INR)",
            "| Price Parsing Status | Record Count | Share |",
            "| :--- | ---: | ---: |",
        ]
    )
    for tag, cnt in price_issue_counts.most_common():
        md_lines.append(f"| `{tag}` | {cnt:,} | {cnt * 100.0 / total_rows:.2f}% |")

    md_lines.extend(
        [
            "",
            "### Observed Currency Prefixes",
            ", ".join(f"`{k}`: {v:,}" for k, v in currency_prefixes.most_common(10)),
            "",
            "### Positive Numeric Price Summary (INR)",
            f"- **Valid positive price rows:** `{len(price_series):,}`",
            f"- **Min:** ₹{price_series.min():,.2f}",
            f"- **Q1 (25th percentile):** ₹{q1:,.2f}",
            f"- **Median (50th percentile):** ₹{median_p:,.2f}",
            f"- **Mean:** ₹{price_series.mean():,.2f}",
            f"- **Std Dev:** ₹{price_series.std():,.2f}",
            f"- **Q3 (75th percentile):** ₹{q3:,.2f}",
            f"- **95th percentile:** ₹{p95:,.2f}",
            f"- **99th percentile:** ₹{p99:,.2f}",
            f"- **Max:** ₹{price_series.max():,.2f}",
            f"- **IQR Upper Fence (Q3 + 1.5*IQR = ₹{upper_fence:,.2f}):** `{outliers_iqr:,}` records ({outliers_iqr * 100.0 / len(price_series):.2f}%)",
            f"- **Extreme Outlier Fence (Q3 + 3.0*IQR = ₹{extreme_fence:,.2f}):** `{outliers_extreme:,}` records ({outliers_extreme * 100.0 / len(price_series):.2f}%)",
            "",
            "### Price Bucket Distribution (INR)",
            "| Price Band (INR) | Product Count | Share of Priced Items |",
            "| :--- | ---: | ---: |",
        ]
    )
    for band, cnt in price_buckets.items():
        md_lines.append(f"| ₹{band} | {int(cnt):,} | {int(cnt) * 100.0 / len(price_series):.2f}% |")

    md_lines.extend(
        [
            "",
            "### Top 10 Most Expensive Raw Products",
            "| Product Name | Manufacturer | Category | Raw Price | Parsed INR |",
            "| :--- | :--- | :--- | :--- | ---: |",
        ]
    )
    for _, row in top_expensive.iterrows():
        md_lines.append(
            f"| {str(row['product_name'])[:60]} | {str(row['manufacturer'])[:35]} | {str(row['category'])[:30]} | `{row['price_raw']}` | ₹{row['price_num']:,.2f} |"
        )

    md_lines.extend(
        [
            "",
            "### Top 10 Cheapest Positive-Priced Raw Products",
            "| Product Name | Manufacturer | Category | Raw Price | Parsed INR |",
            "| :--- | :--- | :--- | :--- | ---: |",
        ]
    )
    for _, row in top_cheapest.iterrows():
        md_lines.append(
            f"| {str(row['product_name'])[:60]} | {str(row['manufacturer'])[:35]} | {str(row['category'])[:30]} | `{row['price_raw']}` | ₹{row['price_num']:,.2f} |"
        )

    md_lines.extend(
        [
            "",
            "## 5. Top 15 Manufacturers by Raw Product Count",
            "| Manufacturer | Product Count | Share |",
            "| :--- | ---: | ---: |",
        ]
    )
    for m, cnt in top_mfrs.items():
        md_lines.append(f"| {m} | {int(cnt):,} | {int(cnt) * 100.0 / total_rows:.2f}% |")

    md_lines.extend(
        [
            "",
            "## 6. Top 15 Therapeutic Categories by Raw Product Count",
            "| Category | Product Count | Share |",
            "| :--- | ---: | ---: |",
        ]
    )
    for c, cnt in top_cats.items():
        md_lines.append(f"| {c} | {int(cnt):,} | {int(cnt) * 100.0 / total_rows:.2f}% |")

    md_lines.extend(
        [
            "",
            "## 7. Key Cleaning Decisions Informed by Profiling",
            "1. **Prices stored as strings with `₹` prefix** (`valid_inr_text`) and ~10% missing prices: parse into `DECIMAL(12,2)` `mrp_inr` (`NULL` when missing/invalid) while retaining `price_raw` or logging invalid values.",
            "2. **Exact duplicate vs variant detection:** Consolidate true exact duplicates (`product_name`, `salt_composition`, `manufacturer`, `price`), while preserving distinct products that share a brand name across different strengths/pack sizes/manufacturers.",
            "3. **Whitespace & casing normalization:** Trim whitespace and collapse multi-spaces across all text columns; canonicalize manufacturer and category names so case/whitespace differences do not split dimension tables.",
            "4. **Dosage form & pack size extraction:** Derive standardized `dosage_form` (Tablet, Capsule, Syrup, Injection, Cream, Drops, etc.) and `pack_description` from `product_name` during transformation.",
            "5. **Missing price handling:** Never fabricate prices for unpriced real medicines in the catalogue; keep `mrp_inr IS NULL` in `medicines` and restrict simulated retail transactions to priced medicines (`mrp_inr IS NOT NULL AND mrp_inr > 0`) with explicit synthetic markers.",
        ]
    )

    report_path = reports_dir / "data_profiling_report.md"
    report_path.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Wrote {report_path}")
    print(f"Wrote {quality_csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
