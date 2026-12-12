# Raw Dataset Profiling Report

**Generated (UTC):** 2026-12-11 18:24:40 UTC
**Source File:** `data/raw/base_catalog.json` (301.21 MB, JSON array)
**Source Repository:** `https://huggingface.co/datasets/sinhal/indian-pharma-dataset-2026-augast` (MIT License)

## 1. File Format & Structural Overview
- **Format:** JSON (array of objects)
- **Total Raw Records:** `195,605`
- **Discovered Top-Level Keys (11):** `_clean_product, _clean_salt, category, description, drug_interactions, layer1_reviews, manufacturer, price, product_name, salt_composition, side_effects`
- **Records with `layer1_reviews`:** `118,803` (60.74%)

### Key Presence & Python Types
| Key | Present Count | Observed Types |
| :--- | ---: | :--- |
| `_clean_product` | 195,605 | str: 195,605 |
| `_clean_salt` | 195,605 | str: 195,605 |
| `category` | 195,605 | str: 195,605 |
| `description` | 195,605 | str: 195,605 |
| `drug_interactions` | 195,605 | str: 195,605 |
| `layer1_reviews` | 195,605 | dict: 118,803, NoneType: 76,802 |
| `manufacturer` | 195,605 | str: 195,605 |
| `price` | 195,605 | str: 176,169, NoneType: 19,436 |
| `product_name` | 195,605 | str: 195,605 |
| `salt_composition` | 195,605 | str: 195,605 |
| `side_effects` | 195,605 | str: 195,605 |

## 2. Missing Value & Uniqueness Summary
| Column | Type | Non-Empty | Nulls | Blanks | Missing % | Unique (Trimmed) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `product_name` | `object` | 195,605 | 0 | 0 | 0.00% | 7,469 |
| `salt_composition` | `object` | 195,605 | 0 | 0 | 0.00% | 2,663 |
| `manufacturer` | `object` | 195,605 | 0 | 0 | 0.00% | 986 |
| `price_raw` | `object` | 176,169 | 19,436 | 0 | 9.94% | 3,782 |
| `price_num` | `float64` | 176,169 | 19,436 | 0 | 9.94% | 3,782 |
| `price_tag` | `object` | 195,605 | 0 | 0 | 0.00% | 2 |
| `category` | `object` | 195,605 | 0 | 0 | 0.00% | 252 |
| `description` | `object` | 195,605 | 0 | 0 | 0.00% | 7,469 |
| `side_effects` | `object` | 195,605 | 0 | 0 | 0.00% | 1,184 |
| `drug_interactions` | `object` | 195,605 | 0 | 0 | 0.00% | 179 |
| `_clean_salt` | `object` | 195,605 | 0 | 0 | 0.00% | 879 |
| `_clean_product` | `object` | 195,605 | 0 | 0 | 0.00% | 6,193 |
| `has_reviews` | `bool` | 195,605 | 0 | 0 | 0.00% | 2 |

## 3. Duplicate & Inconsistency Analysis
- **Exact duplicates** (`product_name` + `salt_composition` + `manufacturer` + `price_raw`, case-insensitive trimmed): `187,969`
- **Same product + salt + manufacturer** (ignoring price): `188,120`
- **Repeated `product_name`** across all rows: `188,139`
- **Same `product_name` with different manufacturers:** `9` distinct names
- **Manufacturer case/casing discrepancies** (exact trimmed vs lowercased): `0` variants
- **Category case/casing discrepancies** (exact trimmed vs lowercased): `0` variants
- **Whitespace issues (leading/trailing or double spaces):**
  - `manufacturer`: `3,122` rows
  - `salt_composition`: `8,249` rows
  - `product_name`: `4,252` rows

## 4. Price Parsing & Distribution (INR)
| Price Parsing Status | Record Count | Share |
| :--- | ---: | ---: |
| `valid_inr_text` | 176,169 | 90.06% |
| `missing_null` | 19,436 | 9.94% |

### Observed Currency Prefixes
`₹`: 176,169

### Positive Numeric Price Summary (INR)
- **Valid positive price rows:** `176,169`
- **Min:** ₹1.06
- **Q1 (25th percentile):** ₹50.96
- **Median (50th percentile):** ₹100.72
- **Mean:** ₹311.37
- **Std Dev:** ₹3,755.05
- **Q3 (75th percentile):** ₹170.47
- **95th percentile:** ₹493.68
- **99th percentile:** ₹2,295.12
- **Max:** ₹236,500.00
- **IQR Upper Fence (Q3 + 1.5*IQR = ₹349.74):** `14,503` records (8.23%)
- **Extreme Outlier Fence (Q3 + 3.0*IQR = ₹529.00):** `7,914` records (4.49%)

### Price Bucket Distribution (INR)
| Price Band (INR) | Product Count | Share of Priced Items |
| :--- | ---: | ---: |
| ₹0-50 | 42,754 | 24.27% |
| ₹50-100 | 44,365 | 25.18% |
| ₹100-250 | 63,339 | 35.95% |
| ₹250-500 | 17,002 | 9.65% |
| ₹500-1000 | 5,540 | 3.14% |
| ₹1000-5000 | 2,160 | 1.23% |
| ₹>5000 | 1,009 | 0.57% |

### Top 10 Most Expensive Raw Products
| Product Name | Manufacturer | Category | Raw Price | Parsed INR |
| :--- | :--- | :--- | :--- | ---: |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |
| Keytruda Injection | MSD Pharmaceuticals Pvt Ltd | All Other Antineoplastics | `₹236500` | ₹236,500.00 |

### Top 10 Cheapest Positive-Priced Raw Products
| Product Name | Manufacturer | Category | Raw Price | Parsed INR |
| :--- | :--- | :--- | :--- | ---: |
| Octride Lactic Acid Formula 50mcg Injection | Sun Pharmaceutical Industries Ltd | Antigrowth Hormones | `₹1.06` | ₹1.06 |
| Octride Lactic Acid Formula 50mcg Injection | Sun Pharmaceutical Industries Ltd | Antigrowth Hormones | `₹1.06` | ₹1.06 |
| Atropa 0.6mg Injection | Troikaa Pharmaceuticals Ltd | Mydriatics And Cyclopegics | `₹1.32` | ₹1.32 |
| Atropa 0.6mg Injection | Troikaa Pharmaceuticals Ltd | Mydriatics And Cyclopegics | `₹1.32` | ₹1.32 |
| Atropa 0.6mg Injection | Troikaa Pharmaceuticals Ltd | Mydriatics And Cyclopegics | `₹1.32` | ₹1.32 |
| Atropa 0.6mg Injection | Troikaa Pharmaceuticals Ltd | Mydriatics And Cyclopegics | `₹1.32` | ₹1.32 |
| Largactil 10mg Tablet | Abbott | Conventional Antipsychotics | `₹1.39` | ₹1.39 |
| Largactil 10mg Tablet | Abbott | Conventional Antipsychotics | `₹1.39` | ₹1.39 |
| Largactil 10mg Tablet | Abbott | Conventional Antipsychotics | `₹1.39` | ₹1.39 |
| Largactil 10mg Tablet | Abbott | Conventional Antipsychotics | `₹1.39` | ₹1.39 |

## 5. Top 15 Manufacturers by Raw Product Count
| Manufacturer | Product Count | Share |
| :--- | ---: | ---: |
| Sun Pharmaceutical Industries Ltd | 20,559 | 10.51% |
| Mankind Pharma Ltd | 15,760 | 8.06% |
| Cipla Ltd | 13,831 | 7.07% |
| Alkem Laboratories Ltd | 10,216 | 5.22% |
| Intas Pharmaceuticals Ltd | 7,709 | 3.94% |
| Aristo Pharmaceuticals Pvt Ltd | 7,467 | 3.82% |
| Torrent Pharmaceuticals Ltd | 7,302 | 3.73% |
| Macleods Pharmaceuticals Pvt Ltd | 7,245 | 3.70% |
| Lupin Ltd | 6,070 | 3.10% |
| Glaxo SmithKline Pharmaceuticals Ltd | 5,621 | 2.87% |
| Ipca Laboratories Ltd | 5,203 | 2.66% |
| Zydus Cadila | 5,116 | 2.62% |
| Abbott | 5,059 | 2.59% |
| Dr Reddy's Laboratories Ltd | 4,185 | 2.14% |
| Glenmark Pharmaceuticals Ltd | 3,539 | 1.81% |

## 6. Top 15 Therapeutic Categories by Raw Product Count
| Category | Product Count | Share |
| :--- | ---: | ---: |
| Cephalosporins | 24,657 | 12.61% |
| Anti Rheumatics Non Steroidal Systemic | 15,149 | 7.74% |
| Broad Spectrum Penicillins | 10,880 | 5.56% |
| Gastroprokinetics | 10,203 | 5.22% |
| Oral Antidiabetics | 8,399 | 4.29% |
| Systemic Antihistamines | 8,255 | 4.22% |
| Ophthalmological Anti Infectives Medicines | 6,917 | 3.54% |
| Intestinal Anti Infective Antidiarrhoeals | 6,318 | 3.23% |
| Anti Epileptics | 5,914 | 3.02% |
| Macrolides And Similar Types | 5,759 | 2.94% |
| Anti Ulcerants Acid Pump Inhibitors | 5,617 | 2.87% |
| Other Cough Cold Preparations | 5,500 | 2.81% |
| Anti Depressants And Mood Stabilisers | 3,880 | 1.98% |
| Anti Inflammatory Enzymes | 3,230 | 1.65% |
| Atypical Antipsychotics | 2,557 | 1.31% |

## 7. Key Cleaning Decisions Informed by Profiling
1. **Prices stored as strings with `₹` prefix** (`valid_inr_text`) and ~10% missing prices: parse into `DECIMAL(12,2)` `mrp_inr` (`NULL` when missing/invalid) while retaining `price_raw` or logging invalid values.
2. **Exact duplicate vs variant detection:** Consolidate true exact duplicates (`product_name`, `salt_composition`, `manufacturer`, `price`), while preserving distinct products that share a brand name across different strengths/pack sizes/manufacturers.
3. **Whitespace & casing normalization:** Trim whitespace and collapse multi-spaces across all text columns; canonicalize manufacturer and category names so case/whitespace differences do not split dimension tables.
4. **Dosage form & pack size extraction:** Derive standardized `dosage_form` (Tablet, Capsule, Syrup, Injection, Cream, Drops, etc.) and `pack_description` from `product_name` during transformation.
5. **Missing price handling:** Never fabricate prices for unpriced real medicines in the catalogue; keep `mrp_inr IS NULL` in `medicines` and restrict simulated retail transactions to priced medicines (`mrp_inr IS NOT NULL AND mrp_inr > 0`) with explicit synthetic markers.