# Business Insights & Analytical Findings

> **Provenance Notice:** Section 1 presents empirical findings from the **real public Indian pharmaceutical catalogue** (`sinhal/indian-pharma-dataset-2026-augast`, MIT License, cleaned from `195,605` raw entries into `7,636` unique SKUs). Sections 2–5 present findings from our **reproducible synthetic e-pharmacy simulation** (`RANDOM_SEED=42`, `2024-01-01` to `2026-11-30`) and must not be interpreted as actual Tata 1mg company financials.

---

## 1. Real Medicine Catalogue & Pricing Insights (`REAL_CATALOG`)

1. **Extreme Right-Skewed Pricing & Oncology Outliers:**
   - Across `6,196` priced unique SKUs (`1,440` lack MRP in the source), MRP spans from **₹1.06** (`Octride Lactic Acid Formula 50mcg Injection`) to **₹236,500.00** (`Keytruda Injection`, MSD Pharmaceuticals).
   - Because of specialty biologics and oncology injectables, mean catalogue MRP is **₹911.29** (Std Dev **₹5,527.16**), whereas **Oncology & Specialty** carries a median MRP of **₹356.29** (mean **₹4,879.49**) compared to **₹91.80** median in **Respiratory & Allergy**.
   - **Recommendation:** Segment supply-chain and working-capital KPIs by `price_tier` (`Budget` through `Specialty`) rather than relying on unweighted mean MRP.
2. **Manufacturer Catalogue Breadth:**
   - `986` manufacturers span `252` therapeutic categories. **Sun Pharmaceutical Industries Ltd** leads with **515** unique SKUs across **141** categories (avg MRP ₹625.12), followed by **Cipla Ltd** (`365` SKUs), **Intas Pharmaceuticals Ltd** (`291` SKUs), **Zydus Cadila** (`269` SKUs), and **Abbott** (`231` SKUs).
3. **Bio-Equivalent Generic Substitution Opportunity:**
   - Multi-manufacturer comparison on identical `salt_composition` reveals substantial price dispersion across branded equivalents (`sql/13_pricing_analysis.sql` Q05):
     - `Teriparatide (750mcg)` across 9 manufacturers ranges from **₹935.00** to **₹10,928.53** (**91.44%** max spread).
     - `Paclitaxel (100mg)` across 9 manufacturers ranges from **₹3,928.70** to **₹15,529.92** (**74.70%** spread).
     - `Caspofungin (50mg)` across 21 manufacturers ranges from **₹4,249.15** to **₹12,238.03** (**65.28%** spread).
   - **Recommendation:** Surface lower-cost bio-equivalent alternatives on product detail pages to boost conversion among price-sensitive chronic-care customers.
4. **Deduplication & Multi-Price Pack Variants:**
   - `187,969` raw JSON rows were exact duplicates. Preserving `(medicine_name, salt_composition, manufacturer_id, mrp_inr)` retained **143 multi-price pack-variant groups** (`294` SKUs) that would have been lost under naive `product_name` deduplication.

---

## 2. Sales & Customer Analytics (`SYNTHETIC` Simulation)

- **Top-Line Economics:** Across **4,718** total orders (**4,298** completed = **91.10%** completion rate, 229 cancelled, 191 refunded):
  - **Gross Sales (Completed):** **₹17,230,585.75**
  - **Discounts Granted:** **₹1,611,257.33** (avg line discount **9.50%**)
  - **Net Revenue:** **₹15,619,328.42** (`21,812` units sold across `759` SKUs)
  - **Refunded Order Value:** **₹532,611.79** (tracked separately)
  - **Documented COGS & Gross Profit:** **₹12,220,671.41** COGS -> **₹3,398,657.01** Gross Profit (**21.76% gross margin**)
  - **Average Order Value (AOV):** **₹3,634.09** (Median: **₹720.27**, driven up by specialty injectable orders)
- **Pareto Revenue Concentration (`ABC` & Decile Analysis):**
  - Just **51 Class A SKUs** (6.7% of sold SKUs) generate **₹12,496,875.26** (**80.01%** of net revenue), led by `Mozifor Injection` (₹1,438,738.00) and `Pegihep 120mcg Injection` (₹1,427,753.15).
  - Top decile (`NTILE(10) = 1`, 76 SKUs) accounts for **84.50%** of total revenue.
- **Customer Loyalty & Spending Quartiles:**
  - Out of `1,073` active buying customers (`1,500` registered), **725** are repeat buyers (**67.57% repeat customer rate**).
  - Top 25% VIP quartile (`Q1`, 269 customers, avg 8.14 orders) generates **₹12,925,498.24** (**82.75%** of net revenue).
- **Branch & Payment Performance:**
  - **Bengaluru Koramangala Hub** ranks #1 nationally in revenue (**₹3,741,639.15**, AOV ₹5,299.77), while **Mumbai Andheri Hub** leads in order volume (**938** completed orders, ₹2,819,297.51).
  - **UPI** dominates digital checkout with **1,988** orders (**46.25%** order share, **₹8,152,138.15** revenue).

---

## 3. Inventory & Expiry Risk Insights (`SYNTHETIC` Simulation)

- **Inventory Valuation (`2026-11-30` Snapshot):** `332,720` units across `3,731` active batches hold **₹293,743,147.01** at procurement cost (**₹400,378,834.14** at retail MRP).
- **Stockout & Replenishment Exposure:** Across `1,989` SKU-branch pairs, **148** are currently out of stock (`quantity_on_hand = 0`) and **11** are below `reorder_level`. `sql/11_inventory_analysis.sql` (Q09) computes exact replenishment quantities using 90-day demand velocity + 14-day safety stock.
- **Expiry Concentration:**
  - **1,315** active batches (`113,590` units, **₹86,963,350.45** cost) have passed `2026-11-30`, and **460** batches (`40,233` units) expire within 90 days (**₹118,238,268.26** combined expired + 90-day risk exposure).
  - **Recommendation:** Enforce strict FEFO (First-Expired-First-Out) dispatch, automated 90-day expiry alerts, and smaller PO lot sizes for slow-moving high-MRP items (`sql/09_advanced_analysis.sql` Q09).

---

## 4. Supplier & Procurement Insights (`SYNTHETIC` Simulation)

- **Spend Concentration:** Out of `25` suppliers (`23` active, `2` intentionally dormant `SUP-024`/`SUP-025` verified via anti-join), top supplier **Lifeline Wholesale Chemists** (`SUP-004`) accounts for **7.22%** of total procurement spend (**₹24,463,961.82** across 55 POs), demonstrating healthy multi-vendor diversification with no single-supplier monopoly.
- **Delivery Timeliness:** **Metro Wholesale Chemists** (`SUP-014`) leads on-time delivery at **86.67%** (avg delay +0.18 days), while **Himalaya Pharma Distributors** (`SUP-021`) achieves **83.33%**.

---

## 5. Query Performance Optimization Findings

- Adding a `GIN (salt_composition gin_trgm_ops)` trigram index cut `ILIKE '%paracetamol%'` query execution time from **13.546 ms** (`2,835` shared buffer hits via `Seq Scan`) to **0.968 ms** (`118` shared buffer hits via `Bitmap Index Scan`) — a **14.0x speedup** and **95.8% reduction in buffer reads**.
- Adding composite index `idx_sales_status_date_branch` shifted `sales` filtering from a full `Seq Scan` (80 buffer hits) to a `Bitmap Index Scan` (19 heap blocks), while `EXPLAIN ANALYZE` on low-selectivity inventory scans (~42% of rows) confirmed PostgreSQL's planner appropriately retains `Seq Scan` when selectivity is high.
