# Data Directory Overview

This folder separates **immutable raw source data**, **cleaned catalogue outputs**, and **clearly labelled synthetic operational datasets** so real and simulated records are never confused.

## Directory Layout

| Subfolder | Purpose | Provenance | Mutability |
| :--- | :--- | :--- | :--- |
| `data/raw/` | Original downloaded `base_catalog.json`, `source_README.md`, and `dataset_manifest.json` (SHA-256 checksums) | Real public catalogue from Hugging Face (`sinhal/indian-pharma-dataset-2026-augast`, MIT License) | **Read-only / Never modified** |
| `data/processed/` | Cleaned, deduplicated, normalized CSVs (`categories.csv`, `manufacturers.csv`, `medicines.csv`, `medicine_cleaning_log.json`) derived from `data/raw/base_catalog.json` | Real catalogue (cleaned & transformed) | Reproducible via `scripts/clean_dataset.py` |
| `data/synthetic/` | Simulated e-pharmacy operational entities (`customers.csv`, `suppliers.csv`, `branches.csv`, `sales.csv`, `sales_items.csv`, `purchases.csv`, `purchase_items.csv`, `inventory.csv`, `inventory_movements.csv`, `price_history.csv`, `calendar.csv`) | **100% Synthetic** (`RANDOM_SEED=42`) | Reproducible via `scripts/generate_synthetic_data.py` |

## Integrity Rule
- Real catalogue entities carry `data_source = 'REAL_CATALOG'` (`is_synthetic = FALSE`).
- All operational business transactions carry `data_source = 'SYNTHETIC'` (`is_synthetic = TRUE`).
