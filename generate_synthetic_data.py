"""
Phase 7: Reproducible Synthetic Operational Data Generator
Generates 100% synthetic e-pharmacy business transactions referencing the real
cleaned medicine catalogue (data/processed/medicines.csv).

Fixed Random Seed: 42 (configurable via RANDOM_SEED env var)
Outputs to data/synthetic/:
  - calendar.csv
  - branches.csv
  - suppliers.csv
  - customers.csv
  - purchases.csv
  - purchase_items.csv
  - inventory.csv
  - sales.csv
  - sales_items.csv
  - inventory_movements.csv
  - price_history.csv

CRITICAL INTEGRITY RULE:
All generated records carry data_source='SYNTHETIC' and is_synthetic=True.
They must NEVER be presented as actual Tata 1mg operational data.
"""

import json
import os
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
from faker import Faker


SIM_START_DATE = date(2024, 1, 1)
SIM_END_DATE = date(2026, 11, 30)


def generate_calendar(start_d: date, end_d: date) -> pd.DataFrame:
    rows = []
    cur = start_d
    while cur <= end_d:
        iso_cal = cur.isocalendar()
        rows.append(
            {
                "calendar_date": cur.isoformat(),
                "year": cur.year,
                "quarter": (cur.month - 1) // 3 + 1,
                "month": cur.month,
                "month_name": cur.strftime("%B"),
                "year_month": cur.strftime("%Y-%m"),
                "week_of_year": int(iso_cal[1]),
                "day_of_month": cur.day,
                "day_of_week": cur.isoweekday(),
                "day_name": cur.strftime("%A"),
                "is_weekend": cur.isoweekday() >= 6,
            }
        )
        cur += timedelta(days=1)
    return pd.DataFrame(rows)


def generate_branches() -> pd.DataFrame:
    branch_defs = [
        ("BR-MUM-01", "Mumbai Andheri Fulfillment Hub", "Mumbai", "Maharashtra", "West", "Tier-1", "Fulfillment Center", "2021-04-15"),
        ("BR-DEL-02", "Delhi NCR Gurugram Central Hub", "Gurugram", "Haryana", "North", "Tier-1", "Fulfillment Center", "2021-07-01"),
        ("BR-BLR-03", "Bengaluru Koramangala Hub", "Bengaluru", "Karnataka", "South", "Tier-1", "Fulfillment Center", "2021-10-10"),
        ("BR-HYD-04", "Hyderabad Madhapur Dark Store", "Hyderabad", "Telangana", "South", "Tier-1", "Dark Store", "2022-03-20"),
        ("BR-PUN-05", "Pune Hinjewadi Pharmacy Hub", "Pune", "Maharashtra", "West", "Tier-1", "Flagship Pharmacy", "2022-08-05"),
        ("BR-CHN-06", "Chennai Adyar Dark Store", "Chennai", "Tamil Nadu", "South", "Tier-1", "Dark Store", "2023-01-12"),
        ("BR-KOL-07", "Kolkata Salt Lake Hub", "Kolkata", "West Bengal", "East", "Tier-1", "Flagship Pharmacy", "2023-05-18"),
        ("BR-JAI-08", "Jaipur Malviya Nagar Store", "Jaipur", "Rajasthan", "North", "Tier-2", "Flagship Pharmacy", "2023-11-01"),
    ]
    rows = []
    for idx, b in enumerate(branch_defs, start=1):
        rows.append(
            {
                "branch_id": idx,
                "branch_code": b[0],
                "branch_name": b[1],
                "city": b[2],
                "state": b[3],
                "region": b[4],
                "city_tier": b[5],
                "branch_type": b[6],
                "opened_date": b[7],
                "is_active": True,
                "data_source": "SYNTHETIC",
                "is_synthetic": True,
            }
        )
    return pd.DataFrame(rows)


def generate_suppliers(fake: Faker, rng: np.random.Generator, count: int = 25) -> pd.DataFrame:
    city_states = [
        ("Mumbai", "Maharashtra", "27"),
        ("Ahmedabad", "Gujarat", "24"),
        ("Hyderabad", "Telangana", "36"),
        ("Bengaluru", "Karnataka", "29"),
        ("New Delhi", "Delhi", "07"),
        ("Chennai", "Tamil Nadu", "33"),
        ("Pune", "Maharashtra", "27"),
        ("Indore", "Madhya Pradesh", "23"),
        ("Kolkata", "West Bengal", "19"),
        ("Chandigarh", "Chandigarh", "04"),
    ]
    prefixes = [
        "Arogya", "MedLink", "Bharat", "Lifeline", "Apex", "NovaCare", "Surya",
        "Zenith", "Vanguard", "PrimeMed", "Crescent", "Shreeji", "Swastik", "Metro",
        "Reliance", "Omni", "CureWell", "Deccan", "Indus", "Kaveri", "Himalaya",
        "Nirman", "Navjeevan", "Trident", "Pulse",
    ]
    suffixes = ["Pharma Distributors", "Healthcare Logistics", "MedSupply Pvt Ltd", "Wholesale Chemists", "Drug House"]
    rows = []
    for i in range(1, count + 1):
        city, state, state_code = city_states[(i - 1) % len(city_states)]
        sname = f"{prefixes[i - 1]} {suffixes[(i - 1) % len(suffixes)]}"
        gstin = f"{state_code}AABCP{1000 + i:04d}F1Z{(i % 9) + 1}"
        # Keep 2 suppliers deliberately unused in purchases for SQL LEFT JOIN / anti-join analysis
        rows.append(
            {
                "supplier_id": i,
                "supplier_code": f"SUP-{i:03d}",
                "supplier_name": sname,
                "contact_person": fake.name(),
                "phone": f"+91-98{rng.integers(10000000, 99999999)}",
                "email": f"procurement@{prefixes[i - 1].lower()}pharma.example.in",
                "city": city,
                "state": state,
                "gstin": gstin,
                "lead_time_days": int(rng.integers(2, 10)),
                "reliability_score": round(float(rng.uniform(82.0, 99.5)), 2),
                "is_active": i <= 23,
                "data_source": "SYNTHETIC",
                "is_synthetic": True,
            }
        )
    return pd.DataFrame(rows)


def generate_customers(fake: Faker, rng: np.random.Generator, count: int = 1500) -> pd.DataFrame:
    city_pool = [
        ("Mumbai", "Maharashtra", "4000"),
        ("Gurugram", "Haryana", "1220"),
        ("New Delhi", "Delhi", "1100"),
        ("Bengaluru", "Karnataka", "5600"),
        ("Hyderabad", "Telangana", "5000"),
        ("Pune", "Maharashtra", "4110"),
        ("Chennai", "Tamil Nadu", "6000"),
        ("Kolkata", "West Bengal", "7000"),
        ("Jaipur", "Rajasthan", "3020"),
        ("Ahmedabad", "Gujarat", "3800"),
    ]
    genders = ["Female", "Male", "Other"]
    gender_p = [0.48, 0.50, 0.02]
    age_groups = ["18-25", "26-35", "36-45", "46-60", "60+"]
    age_p = [0.14, 0.30, 0.24, 0.20, 0.12]
    tiers = ["Standard", "Silver", "Gold", "CarePlan"]
    tier_p = [0.52, 0.24, 0.14, 0.10]

    rows = []
    for i in range(1, count + 1):
        city, state, pin_prefix = city_pool[int(rng.integers(0, len(city_pool)))]
        reg_offset = int(rng.integers(0, 900))
        reg_date = SIM_START_DATE + timedelta(days=reg_offset)
        if reg_date > SIM_END_DATE - timedelta(days=15):
            reg_date = SIM_START_DATE + timedelta(days=int(rng.integers(0, 600)))
        rows.append(
            {
                "customer_id": i,
                "customer_code": f"CUST-{i:05d}",
                "full_name": fake.name(),
                "gender": str(rng.choice(genders, p=gender_p)),
                "age_group": str(rng.choice(age_groups, p=age_p)),
                "phone": f"+91-9{rng.integers(100000000, 999999999)}",
                "email": f"customer{i:05d}@synthetic-mail.example.in",
                "city": city,
                "state": state,
                "pincode": f"{pin_prefix}{rng.integers(10, 99)}",
                "registration_date": reg_date.isoformat(),
                "loyalty_tier": str(rng.choice(tiers, p=tier_p)),
                "data_source": "SYNTHETIC",
                "is_synthetic": True,
            }
        )
    return pd.DataFrame(rows)


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    processed_dir = project_root / "data" / "processed"
    synthetic_dir = project_root / "data" / "synthetic"
    synthetic_dir.mkdir(parents=True, exist_ok=True)

    seed = int(os.environ.get("RANDOM_SEED", "42"))
    rng = np.random.default_rng(seed)
    fake = Faker("en_IN")
    Faker.seed(seed)

    med_df = pd.read_csv(processed_dir / "medicines.csv")
    priced_meds = med_df[med_df["mrp_inr"].notna() & (med_df["mrp_inr"].astype(float) > 0)].copy()
    priced_meds["mrp_inr"] = priced_meds["mrp_inr"].astype(float)
    # Cap extreme oncology outliers for standard retail warehouse stock while keeping a few specialty SKUs
    standard_pool = priced_meds[priced_meds["mrp_inr"] <= 3500.0]
    specialty_pool = priced_meds[priced_meds["mrp_inr"] > 3500.0]

    n_std = min(1140, len(standard_pool))
    n_spec = min(60, len(specialty_pool))
    active_meds = pd.concat(
        [
            standard_pool.sample(n=n_std, random_state=seed),
            specialty_pool.sample(n=n_spec, random_state=seed),
        ],
        ignore_index=True,
    )
    # Assign demand weights (Pareto-like distribution so ABC & fast/slow movers emerge naturally)
    active_med_ids = active_meds["medicine_id"].tolist()
    mrp_lookup = dict(zip(active_meds["medicine_id"], active_meds["mrp_inr"]))
    raw_weights = rng.pareto(1.35, size=len(active_med_ids)) + 0.25
    demand_probs = raw_weights / raw_weights.sum()

    calendar_df = generate_calendar(SIM_START_DATE, SIM_END_DATE)
    branches_df = generate_branches()
    suppliers_df = generate_suppliers(fake, rng, count=25)
    customers_df = generate_customers(fake, rng, count=1500)

    # Keep 2 suppliers (SUP-024, SUP-025) with zero purchases to support supplier anti-join queries
    active_supplier_ids = suppliers_df[suppliers_df["supplier_id"] <= 23]["supplier_id"].tolist()
    supplier_lead_map = dict(zip(suppliers_df["supplier_id"], suppliers_df["lead_time_days"]))
    branch_ids = branches_df["branch_id"].tolist()
    branch_weights = np.array([0.22, 0.20, 0.16, 0.12, 0.10, 0.08, 0.07, 0.05])

    # -------------------------------------------------------------------------
    # 1. PURCHASES & INITIAL + REPLENISHMENT INVENTORY BATCHES
    # -------------------------------------------------------------------------
    # First seed initial stock (early Jan 2024) + ongoing replenishment POs across 2024-2026
    total_pos = 1250
    purchase_rows = []
    purchase_item_rows = []
    # Track inventory lots per (branch_id, medicine_id) -> list of lot dicts
    inv_lots = defaultdict(list)
    movement_rows = []

    po_item_id_seq = 1
    movement_id_seq = 1
    cost_basis_by_med = {}

    for med_id in active_med_ids:
        mrp = mrp_lookup[med_id]
        cost_ratio = float(rng.uniform(0.64, 0.78))
        cost_basis_by_med[med_id] = max(0.50, round(mrp * cost_ratio, 2))

    # Build ~35 months of POs; first 220 POs in Jan-Feb 2024 seed broad initial stock across branches
    for po_id in range(1, total_pos + 1):
        if po_id <= 220:
            po_date = SIM_START_DATE + timedelta(days=int(rng.integers(0, 45)))
            po_status = "RECEIVED"
        else:
            po_date = SIM_START_DATE + timedelta(days=int(rng.integers(30, 1030)))
            po_status = str(rng.choice(["RECEIVED", "PARTIAL", "CANCELLED"], p=[0.88, 0.08, 0.04]))

        sup_id = int(rng.choice(active_supplier_ids))
        br_id = int(rng.choice(branch_ids, p=branch_weights))
        lead_days = int(supplier_lead_map[sup_id])
        exp_deliv = po_date + timedelta(days=lead_days)

        if po_status == "CANCELLED":
            act_deliv = None
        else:
            delay = int(rng.choice([-1, 0, 0, 1, 2, 4], p=[0.10, 0.45, 0.20, 0.12, 0.08, 0.05]))
            act_deliv = max(po_date + timedelta(days=1), exp_deliv + timedelta(days=delay))
            if act_deliv > SIM_END_DATE:
                act_deliv = SIM_END_DATE

        n_lines = int(rng.integers(2, 6))
        chosen_meds = rng.choice(active_med_ids, size=n_lines, replace=False, p=demand_probs)

        po_total_cost = 0.0
        for line_idx, med_id in enumerate(chosen_meds, start=1):
            med_id = int(med_id)
            qty_ord = int(rng.integers(30, 160))
            if po_status == "RECEIVED":
                qty_rec = qty_ord
            elif po_status == "PARTIAL":
                qty_rec = max(1, int(round(qty_ord * float(rng.uniform(0.55, 0.85)))))
            else:
                qty_rec = 0

            base_cost = cost_basis_by_med[med_id]
            unit_cost = max(0.50, round(base_cost * float(rng.uniform(0.97, 1.03)), 2))
            line_cost = round(qty_rec * unit_cost, 2) if po_status != "CANCELLED" else round(qty_ord * unit_cost, 2)
            po_total_cost += line_cost

            mfg_date = po_date - timedelta(days=int(rng.integers(30, 180)))
            # Create realistic expiry spread: ~5% near-term/expired relative to SIM_END_DATE, ~95% 1.5-3 yrs
            if po_id > 400 and float(rng.random()) < 0.07:
                exp_date = SIM_END_DATE + timedelta(days=int(rng.integers(-25, 85)))
                if exp_date <= mfg_date:
                    exp_date = mfg_date + timedelta(days=365)
            else:
                exp_date = mfg_date + timedelta(days=int(rng.integers(540, 1095)))

            batch_no = f"B{po_date.strftime('%y%m')}-{po_id:04d}-{line_idx}"
            purchase_item_rows.append(
                {
                    "purchase_item_id": po_item_id_seq,
                    "purchase_id": po_id,
                    "medicine_id": med_id,
                    "batch_number": batch_no,
                    "manufacture_date": mfg_date.isoformat(),
                    "expiry_date": exp_date.isoformat(),
                    "quantity_ordered": qty_ord,
                    "quantity_received": qty_rec,
                    "unit_cost_inr": f"{unit_cost:.2f}",
                    "line_cost_inr": f"{line_cost:.2f}",
                    "data_source": "SYNTHETIC",
                    "is_synthetic": True,
                }
            )
            po_item_id_seq += 1

            if qty_rec > 0 and act_deliv is not None:
                reorder_lvl = max(12, int(round(qty_ord * 0.25)))
                lot = {
                    "branch_id": br_id,
                    "medicine_id": med_id,
                    "batch_number": batch_no,
                    "manufacture_date": mfg_date,
                    "expiry_date": exp_date,
                    "received_date": act_deliv,
                    "qty_on_hand": qty_rec,
                    "reorder_level": reorder_lvl,
                    "unit_cost_inr": unit_cost,
                }
                inv_lots[(br_id, med_id)].append(lot)
                movement_rows.append(
                    {
                        "movement_id": movement_id_seq,
                        "branch_id": br_id,
                        "medicine_id": med_id,
                        "batch_number": batch_no,
                        "movement_date": act_deliv.isoformat(),
                        "movement_type": "PURCHASE_IN",
                        "quantity_change": qty_rec,
                        "reference_type": "PURCHASE",
                        "reference_id": po_id,
                        "notes": f"PO {po_id} receipt from supplier {sup_id}",
                        "data_source": "SYNTHETIC",
                        "is_synthetic": True,
                    }
                )
                movement_id_seq += 1

        purchase_rows.append(
            {
                "purchase_id": po_id,
                "po_number": f"PO-{po_date.year}-{po_id:05d}",
                "supplier_id": sup_id,
                "branch_id": br_id,
                "order_date": po_date.isoformat(),
                "expected_delivery_date": exp_deliv.isoformat(),
                "actual_delivery_date": act_deliv.isoformat() if act_deliv else "",
                "purchase_status": po_status,
                "total_cost_inr": f"{round(po_total_cost, 2):.2f}",
                "data_source": "SYNTHETIC",
                "is_synthetic": True,
            }
        )

    # Sort lots per (branch_id, medicine_id) FEFO (First-Expired-First-Out) / received_date
    for key in inv_lots:
        inv_lots[key].sort(key=lambda x: (x["received_date"], x["expiry_date"]))

    # -------------------------------------------------------------------------
    # 2. SALES ORDERS & LINE ITEMS (10,000+ LINE ITEMS, NON-NEGATIVE STOCK)
    # -------------------------------------------------------------------------
    # Sort candidate order dates chronologically from 2024-02-15 to 2026-11-30 with growth trend + seasonality
    target_orders = 4800
    all_days = (SIM_END_DATE - date(2024, 2, 15)).days
    # Mild upward e-commerce growth weighting over time
    day_offsets = np.arange(all_days + 1)
    day_weights = 1.0 + 0.65 * (day_offsets / max(1, all_days))
    # Slight Q4 / monsoon seasonal lift
    for idx_d, off in enumerate(day_offsets):
        d_cur = date(2024, 2, 15) + timedelta(days=int(off))
        if d_cur.month in (7, 8, 10, 11, 12):
            day_weights[idx_d] *= 1.15
    day_probs = day_weights / day_weights.sum()

    chosen_offsets = sorted(rng.choice(day_offsets, size=target_orders, replace=True, p=day_probs))
    cust_reg_map = dict(zip(customers_df["customer_id"], pd.to_datetime(customers_df["registration_date"]).dt.date))
    all_cust_ids = customers_df["customer_id"].tolist()
    # Pareto customer frequency so repeat customer rate is realistic (~55-65%)
    cust_weights = rng.pareto(1.8, size=len(all_cust_ids)) + 0.3
    cust_probs = cust_weights / cust_weights.sum()

    payment_methods = ["UPI", "Credit Card", "Debit Card", "Net Banking", "COD", "Wallet"]
    payment_probs = [0.46, 0.16, 0.12, 0.06, 0.13, 0.07]

    sales_rows = []
    sales_item_rows = []
    sales_item_id_seq = 1
    sale_id_seq = 1

    # Pre-index available stocked medicines per branch
    branch_stocked_meds = {b: [m for (br, m) in inv_lots.keys() if br == b] for b in branch_ids}

    for off in chosen_offsets:
        ord_date = date(2024, 2, 15) + timedelta(days=int(off))
        br_id = int(rng.choice(branch_ids, p=branch_weights))
        candidate_meds = branch_stocked_meds[br_id]
        if not candidate_meds:
            continue

        # Pick customer registered on or before ord_date
        cust_id = int(rng.choice(all_cust_ids, p=cust_probs))
        if cust_reg_map[cust_id] > ord_date:
            # Pick a fallback early customer
            cust_id = int(rng.integers(1, 300))

        order_status = str(rng.choice(["COMPLETED", "CANCELLED", "REFUNDED"], p=[0.91, 0.05, 0.04]))
        n_items_req = int(rng.choice([1, 2, 3, 4, 5], p=[0.22, 0.32, 0.25, 0.14, 0.07]))
        sample_k = min(n_items_req + 3, len(candidate_meds))
        picked_meds = rng.choice(candidate_meds, size=sample_k, replace=False)

        order_gross = 0.0
        order_disc = 0.0
        order_net = 0.0
        order_lines_added = []

        for med_id in picked_meds:
            if len(order_lines_added) >= n_items_req:
                break
            med_id = int(med_id)
            lots = inv_lots[(br_id, med_id)]
            # Find lots received by ord_date with available stock
            avail_lots = [lt for lt in lots if lt["received_date"] <= ord_date and lt["qty_on_hand"] > 0]
            total_avail = sum(lt["qty_on_hand"] for lt in avail_lots)
            if total_avail <= 0:
                continue

            req_qty = int(rng.choice([1, 2, 3, 4, 5], p=[0.38, 0.30, 0.18, 0.09, 0.05]))
            qty = min(req_qty, total_avail)

            # Deduct from lots if not cancelled (and return if refunded)
            weighted_cost_sum = 0.0
            remaining = qty
            used_batches = []
            for lt in avail_lots:
                if remaining <= 0:
                    break
                take = min(remaining, lt["qty_on_hand"])
                if order_status != "CANCELLED":
                    lt["qty_on_hand"] -= take
                weighted_cost_sum += take * lt["unit_cost_inr"]
                used_batches.append((lt["batch_number"], take, lt))
                remaining -= take

            avg_unit_cost = round(weighted_cost_sum / qty, 2)
            unit_mrp = round(mrp_lookup[med_id], 2)
            disc_pct = float(rng.choice([0.0, 5.0, 10.0, 12.0, 15.0, 18.0, 20.0], p=[0.18, 0.16, 0.24, 0.15, 0.15, 0.07, 0.05]))
            unit_sell = max(0.50, round(unit_mrp * (1.0 - disc_pct / 100.0), 2))
            line_gross = round(qty * unit_mrp, 2)
            line_net = round(qty * unit_sell, 2)
            line_disc = round(line_gross - line_net, 2)

            order_gross = round(order_gross + line_gross, 2)
            order_disc = round(order_disc + line_disc, 2)
            order_net = round(order_net + line_net, 2)

            order_lines_added.append(
                {
                    "sales_item_id": sales_item_id_seq,
                    "sale_id": sale_id_seq,
                    "medicine_id": med_id,
                    "quantity": qty,
                    "unit_mrp_inr": f"{unit_mrp:.2f}",
                    "discount_pct": f"{disc_pct:.2f}",
                    "unit_selling_price_inr": f"{unit_sell:.2f}",
                    "unit_cost_inr": f"{avg_unit_cost:.2f}",
                    "discount_amount_inr": f"{line_disc:.2f}",
                    "line_total_inr": f"{line_net:.2f}",
                    "data_source": "SYNTHETIC",
                    "is_synthetic": True,
                }
            )
            sales_item_id_seq += 1

            # Record inventory movements for SALE_OUT and RETURN_IN if REFUNDED
            if order_status != "CANCELLED":
                for bno, take_qty, lt_ref in used_batches:
                    movement_rows.append(
                        {
                            "movement_id": movement_id_seq,
                            "branch_id": br_id,
                            "medicine_id": med_id,
                            "batch_number": bno,
                            "movement_date": ord_date.isoformat(),
                            "movement_type": "SALE_OUT",
                            "quantity_change": -take_qty,
                            "reference_type": "SALE",
                            "reference_id": sale_id_seq,
                            "notes": f"Order {sale_id_seq} fulfillment",
                            "data_source": "SYNTHETIC",
                            "is_synthetic": True,
                        }
                    )
                    movement_id_seq += 1
                    if order_status == "REFUNDED":
                        lt_ref["qty_on_hand"] += take_qty
                        ret_date = min(SIM_END_DATE, ord_date + timedelta(days=int(rng.integers(1, 5))))
                        movement_rows.append(
                            {
                                "movement_id": movement_id_seq,
                                "branch_id": br_id,
                                "medicine_id": med_id,
                                "batch_number": bno,
                                "movement_date": ret_date.isoformat(),
                                "movement_type": "RETURN_IN",
                                "quantity_change": take_qty,
                                "reference_type": "SALE_REFUND",
                                "reference_id": sale_id_seq,
                                "notes": f"Refund restock for order {sale_id_seq}",
                                "data_source": "SYNTHETIC",
                                "is_synthetic": True,
                            }
                        )
                        movement_id_seq += 1

        if not order_lines_added:
            continue

        # Recompute exact net = round(gross - discount, 2)
        order_net = round(order_gross - order_disc, 2)
        ord_ts = datetime(
            ord_date.year,
            ord_date.month,
            ord_date.day,
            int(rng.integers(8, 23)),
            int(rng.integers(0, 60)),
            int(rng.integers(0, 60)),
        )
        sales_rows.append(
            {
                "sale_id": sale_id_seq,
                "order_number": f"ORD-{ord_date.strftime('%Y%m')}-{sale_id_seq:06d}",
                "customer_id": cust_id,
                "branch_id": br_id,
                "order_date": ord_date.isoformat(),
                "order_timestamp": ord_ts.strftime("%Y-%m-%d %H:%M:%S"),
                "order_status": order_status,
                "payment_method": str(rng.choice(payment_methods, p=payment_probs)),
                "gross_amount_inr": f"{order_gross:.2f}",
                "discount_amount_inr": f"{order_disc:.2f}",
                "net_amount_inr": f"{order_net:.2f}",
                "data_source": "SYNTHETIC",
                "is_synthetic": True,
            }
        )
        sales_item_rows.extend(order_lines_added)
        sale_id_seq += 1

    # -------------------------------------------------------------------------
    # 3. BUILD FINAL INVENTORY SNAPSHOT & SIMULATED PRICE HISTORY
    # -------------------------------------------------------------------------
    inventory_rows = []
    inv_id_seq = 1
    for key, lots in sorted(inv_lots.items()):
        for lt in lots:
            # Ensure a few expired batches get written off cleanly in movements
            if lt["expiry_date"] < SIM_END_DATE - timedelta(days=15) and lt["qty_on_hand"] > 0 and float(rng.random()) < 0.30:
                wo_qty = lt["qty_on_hand"]
                lt["qty_on_hand"] = 0
                movement_rows.append(
                    {
                        "movement_id": movement_id_seq,
                        "branch_id": lt["branch_id"],
                        "medicine_id": lt["medicine_id"],
                        "batch_number": lt["batch_number"],
                        "movement_date": min(SIM_END_DATE, lt["expiry_date"] + timedelta(days=1)).isoformat(),
                        "movement_type": "EXPIRY_WRITEOFF",
                        "quantity_change": -wo_qty,
                        "reference_type": "EXPIRY_AUDIT",
                        "reference_id": inv_id_seq,
                        "notes": f"Expired batch write-off ({lt['batch_number']})",
                        "data_source": "SYNTHETIC",
                        "is_synthetic": True,
                    }
                )
                movement_id_seq += 1

            inventory_rows.append(
                {
                    "inventory_id": inv_id_seq,
                    "branch_id": lt["branch_id"],
                    "medicine_id": lt["medicine_id"],
                    "batch_number": lt["batch_number"],
                    "manufacture_date": lt["manufacture_date"].isoformat(),
                    "expiry_date": lt["expiry_date"].isoformat(),
                    "quantity_on_hand": lt["qty_on_hand"],
                    "reorder_level": lt["reorder_level"],
                    "unit_cost_inr": f"{lt['unit_cost_inr']:.2f}",
                    "last_updated": f"{SIM_END_DATE.isoformat()} 23:59:00",
                    "data_source": "SYNTHETIC",
                    "is_synthetic": True,
                }
            )
            inv_id_seq += 1

    # Generate ~900 historical price revisions for active medicines
    price_history_rows = []
    ph_id_seq = 1
    reasons = [
        "NPPA Ceiling Price Revision",
        "Annual Manufacturer MRP Adjustment",
        "Raw Material Cost Index Update",
        "GST / Packaging Revision",
    ]
    ph_meds = rng.choice(active_med_ids, size=min(850, len(active_med_ids)), replace=False)
    for med_id in ph_meds:
        med_id = int(med_id)
        cur_mrp = mrp_lookup[med_id]
        n_changes = int(rng.choice([1, 2], p=[0.75, 0.25]))
        prev_mrp = round(cur_mrp / float(rng.uniform(1.02, 1.12)), 2)
        for c_idx in range(n_changes):
            eff_date = SIM_START_DATE + timedelta(days=int(rng.integers(40 + c_idx * 250, 350 + c_idx * 450)))
            if eff_date > SIM_END_DATE:
                eff_date = SIM_END_DATE - timedelta(days=int(rng.integers(10, 90)))
            new_mrp = cur_mrp if c_idx == n_changes - 1 else round((prev_mrp + cur_mrp) / 2.0, 2)
            if new_mrp <= 0:
                new_mrp = cur_mrp
            chg_pct = round((new_mrp - prev_mrp) * 100.0 / max(0.01, prev_mrp), 2)
            price_history_rows.append(
                {
                    "price_history_id": ph_id_seq,
                    "medicine_id": med_id,
                    "effective_date": eff_date.isoformat(),
                    "old_mrp_inr": f"{prev_mrp:.2f}",
                    "new_mrp_inr": f"{new_mrp:.2f}",
                    "change_pct": f"{chg_pct:.2f}",
                    "change_reason": str(rng.choice(reasons)),
                    "data_source": "SYNTHETIC",
                    "is_synthetic": True,
                }
            )
            ph_id_seq += 1
            prev_mrp = new_mrp

    # Save all synthetic CSVs
    outputs = {
        "calendar.csv": calendar_df,
        "branches.csv": branches_df,
        "suppliers.csv": suppliers_df,
        "customers.csv": customers_df,
        "purchases.csv": pd.DataFrame(purchase_rows),
        "purchase_items.csv": pd.DataFrame(purchase_item_rows),
        "inventory.csv": pd.DataFrame(inventory_rows),
        "sales.csv": pd.DataFrame(sales_rows),
        "sales_items.csv": pd.DataFrame(sales_item_rows),
        "inventory_movements.csv": pd.DataFrame(movement_rows),
        "price_history.csv": pd.DataFrame(price_history_rows),
    }

    summary = {"random_seed": seed, "row_counts": {}}
    for fname, df_out in outputs.items():
        df_out.to_csv(synthetic_dir / fname, index=False)
        summary["row_counts"][fname] = len(df_out)

    with (synthetic_dir / "synthetic_generation_summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
