"""
Phase 5: Reproducible Data Cleaning & Transformation Script
Reads raw data/raw/base_catalog.json (without modifying it), applies documented
cleaning & deduplication rules, and outputs normalized CSVs to data/processed/:
  - categories.csv
  - manufacturers.csv
  - medicines.csv
  - cleaning_report.json
"""

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

MULTI_SPACE_RE = re.compile(r"\s+")
PRICE_NUM_RE = re.compile(r"[-+]?\d[\d,]*\.?\d*")
STRENGTH_RE = re.compile(
    r"(\d+(?:\.\d+)?\s*(?:mg|mcg|g|gm|ml|iu|%|w/v|w/w|l|mcg/ml|mg/ml|mg/5ml|iu/ml))",
    re.IGNORECASE,
)


def clean_text(val) -> str:
    if val is None:
        return ""
    s = str(val).replace("\u00a0", " ").strip()
    s = MULTI_SPACE_RE.sub(" ", s)
    return s


def parse_inr_price(raw_val):
    if raw_val is None:
        return None, "missing_null"
    s = clean_text(raw_val)
    if not s or s.lower() in {"na", "n/a", "null", "none", "nan", "-"}:
        return None, "missing_blank"
    m = PRICE_NUM_RE.search(s)
    if not m:
        return None, "invalid_unparseable"
    try:
        val = round(float(m.group(0).replace(",", "")), 2)
    except ValueError:
        return None, "invalid_unparseable"
    if val <= 0:
        return None, "invalid_non_positive"
    return val, "valid"


def infer_dosage_form(product_name: str) -> str:
    n = product_name.lower()
    patterns = [
        ("Tablet", r"\b(tablet|tab|tabs|dt|md|sr|er|cr|xr)\b"),
        ("Capsule", r"\b(capsule|cap|caps|softgel)\b"),
        ("Injection", r"\b(injection|inj|infusion|penfill|cartridge|vial|prefilled)\b"),
        ("Syrup / Suspension", r"\b(syrup|suspension|solution|oral liquid|elixir|linctus)\b"),
        ("Drops", r"\b(drop|drops|eye drop|ear drop|nasal drop)\b"),
        ("Cream / Ointment / Gel", r"\b(cream|ointment|gel|lotion|balm|paste)\b"),
        ("Inhaler / Respules", r"\b(inhaler|rotacap|respules|nasal spray|spray|nebuliser|accuhaler)\b"),
        ("Powder / Granules", r"\b(powder|granules|sachet|dusting)\b"),
        ("Suppository / Pessary", r"\b(suppository|pessary|enema)\b"),
    ]
    for label, pat in patterns:
        if re.search(pat, n):
            return label
    return "Other"


def extract_strength(product_name: str, salt_comp: str) -> str:
    matches = STRENGTH_RE.findall(product_name)
    if not matches:
        matches = STRENGTH_RE.findall(salt_comp)
    if not matches:
        return ""
    seen = []
    for m in matches:
        norm = MULTI_SPACE_RE.sub("", m.lower())
        if norm not in seen:
            seen.append(norm)
    return " + ".join(seen[:4])[:120]


def assign_parent_group(category_name: str) -> str:
    c = category_name.lower()
    if any(k in c for k in ["insulin", "diabet", "antidiabetic"]):
        return "Diabetes & Endocrinology"
    if any(k in c for k in ["cephalosporin", "penicillin", "macrolide", "antibiotic", "anti infective", "antiviral", "antifungal", "quinolone", "tetracycline", "carbapenem"]):
        return "Anti-Infectives & Antibiotics"
    if any(k in c for k in ["cardiac", "hypertens", "beta blocker", "ace inhibitor", "statin", "lipid", "anticoagulant", "antiplatelet", "vasodilator", "calcium channel", "diuretic"]):
        return "Cardiology & Vascular"
    if any(k in c for k in ["gastro", "ulcer", "antacid", "laxative", "antidiarrhoeal", "antiemetic", "hepat", "digestive"]):
        return "Gastroenterology"
    if any(k in c for k in ["cough", "cold", "asthma", "bronchodilator", "respiratory", "antihistamine", "nasal"]):
        return "Respiratory & Allergy"
    if any(k in c for k in ["rheumatic", "analgesic", "pain", "nsaid", "anti inflammatory", "muscle relaxant"]):
        return "Pain & Musculoskeletal"
    if any(k in c for k in ["epilep", "depress", "psych", "neuro", "anxiolytic", "parkinson", "migraine"]):
        return "Neurology & Psychiatry"
    if any(k in c for k in ["ophthalm", "otic", "eye", "ear"]):
        return "Ophthalmology & ENT"
    if any(k in c for k in ["antineoplastic", "oncology", "immunosuppress", "hormone"]):
        return "Oncology & Specialty"
    if any(k in c for k in ["derma", "topical", "skin", "acne", "emollient"]):
        return "Dermatology"
    if any(k in c for k in ["vitamin", "mineral", "iron", "calcium", "supplement"]):
        return "Vitamins & Nutrition"
    return "General Therapeutics"


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "base_catalog.json"
    processed_dir = project_root / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    with raw_path.open("r", encoding="utf-8") as f:
        raw_records = json.load(f)

    initial_count = len(raw_records)
    stats = Counter()

    # Step 1: Clean fields & group verbatim duplicates
    # Natural deduplication key: (medicine_name, salt_composition, manufacturer_name, mrp_inr)
    dedup_buckets = defaultdict(list)
    for rec in raw_records:
        med_name = clean_text(rec.get("product_name"))
        salt_comp = clean_text(rec.get("salt_composition"))
        mfr_name = clean_text(rec.get("manufacturer"))
        cat_name = clean_text(rec.get("category"))

        if not med_name:
            stats["dropped_missing_name"] += 1
            continue
        if not mfr_name:
            mfr_name = "Unknown Manufacturer"
            stats["imputed_unknown_manufacturer"] += 1
        if not cat_name:
            cat_name = "Uncategorized"
            stats["imputed_uncategorized"] += 1
        if not salt_comp:
            salt_comp = "Not Specified"
            stats["imputed_missing_salt"] += 1

        mrp_val, price_status = parse_inr_price(rec.get("price"))
        stats[f"price_{price_status}"] += 1

        dedup_key = (med_name.lower(), salt_comp.lower(), mfr_name.lower(), mrp_val)
        dedup_buckets[dedup_key].append((med_name, salt_comp, mfr_name, cat_name, mrp_val, rec))

    # Build canonical dimensions (categories & manufacturers)
    unique_cats = sorted({items[0][3] for items in dedup_buckets.values()})
    unique_mfrs = sorted({items[0][2] for items in dedup_buckets.values()})

    cat_rows = [
        {
            "category_id": idx,
            "category_name": cname,
            "parent_group": assign_parent_group(cname),
            "data_source": "REAL_CATALOG",
            "is_synthetic": False,
        }
        for idx, cname in enumerate(unique_cats, start=1)
    ]
    cat_map = {r["category_name"]: r["category_id"] for r in cat_rows}

    mfr_rows = [
        {
            "manufacturer_id": idx,
            "manufacturer_name": mname,
            "normalized_name": re.sub(r"[^a-z0-9 ]", "", mname.lower()).strip(),
            "country": "India",
            "is_active": True,
            "data_source": "REAL_CATALOG",
            "is_synthetic": False,
        }
        for idx, mname in enumerate(unique_mfrs, start=1)
    ]
    mfr_map = {r["manufacturer_name"]: r["manufacturer_id"] for r in mfr_rows}

    # Assign pack_variant_seq for products sharing (name, salt, manufacturer) at different prices
    variant_counter = Counter()
    sorted_keys = sorted(
        dedup_buckets.keys(),
        key=lambda k: (k[0], k[1], k[2], k[3] if k[3] is not None else -1.0),
    )

    med_rows = []
    for idx, dkey in enumerate(sorted_keys, start=1):
        items = dedup_buckets[dkey]
        med_name, salt_comp, mfr_name, cat_name, mrp_val, sample_rec = items[0]
        base_identity = (med_name.lower(), salt_comp.lower(), mfr_name.lower())
        variant_counter[base_identity] += 1
        pack_seq = variant_counter[base_identity]

        rev = sample_rec.get("layer1_reviews") or {}
        rev_count = int(rev.get("review_count") or 0) if isinstance(rev, dict) else 0
        avg_rat = rev.get("avg_rating") if isinstance(rev, dict) else None
        if avg_rat is not None:
            avg_rat = round(float(avg_rat), 2)

        drug_int = sample_rec.get("drug_interactions")
        if isinstance(drug_int, dict):
            drug_int = json.dumps(drug_int, ensure_ascii=False)
        else:
            drug_int = clean_text(drug_int)

        med_rows.append(
            {
                "medicine_id": idx,
                "sku_code": f"MED-{idx:05d}",
                "medicine_name": med_name[:300],
                "clean_product_name": clean_text(sample_rec.get("_clean_product"))[:300],
                "salt_composition": salt_comp[:500],
                "clean_salt": clean_text(sample_rec.get("_clean_salt"))[:500],
                "dosage_form": infer_dosage_form(med_name),
                "strength_text": extract_strength(med_name, salt_comp),
                "pack_variant_seq": pack_seq,
                "category_id": cat_map[cat_name],
                "manufacturer_id": mfr_map[mfr_name],
                "mrp_inr": f"{mrp_val:.2f}" if mrp_val is not None else "",
                "price_raw": clean_text(sample_rec.get("price"))[:50],
                "is_price_available": mrp_val is not None,
                "description": clean_text(sample_rec.get("description")),
                "side_effects": clean_text(sample_rec.get("side_effects")),
                "drug_interactions": drug_int,
                "review_count": rev_count,
                "avg_rating": f"{avg_rat:.2f}" if avg_rat is not None else "",
                "raw_duplicate_count": len(items),
                "is_discontinued": False,
                "data_source": "REAL_CATALOG",
                "is_synthetic": False,
            }
        )

    pd.DataFrame(cat_rows).to_csv(processed_dir / "categories.csv", index=False)
    pd.DataFrame(mfr_rows).to_csv(processed_dir / "manufacturers.csv", index=False)
    pd.DataFrame(med_rows).to_csv(processed_dir / "medicines.csv", index=False)

    final_count = len(med_rows)
    multi_price_variants = sum(1 for v in variant_counter.values() if v > 1)

    report = {
        "cleaned_at_utc": datetime.now(timezone.utc).isoformat(),
        "initial_raw_rows": initial_count,
        "final_unique_skus": final_count,
        "exact_duplicate_rows_consolidated": initial_count - final_count,
        "multi_price_pack_variant_groups_preserved": multi_price_variants,
        "unique_categories": len(cat_rows),
        "unique_manufacturers": len(mfr_rows),
        "priced_skus": sum(1 for r in med_rows if r["is_price_available"]),
        "unpriced_skus": sum(1 for r in med_rows if not r["is_price_available"]),
        "stats": dict(stats),
    }
    with (processed_dir / "cleaning_report.json").open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
