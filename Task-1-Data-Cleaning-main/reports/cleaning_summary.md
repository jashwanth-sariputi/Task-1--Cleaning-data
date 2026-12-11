# Cleaning summary

This report is generated from the supplied Kaggle Customer Personality Analysis file. Refresh it by running `python src/data_inspection.py`, `python src/data_cleaning.py`, and `python src/data_validation.py` from the project root.

## Decisions

- Source CSV is tab-delimited; the loader specifies `sep="\t"` rather than relying on file extension.
- Column names are stripped, lowercased, and normalized to snake case.
- Text cells are stripped of surrounding whitespace. Category labels are preserved as provided; rare and unusual labels require business context before merging.
- `dt_customer` is parsed using `%d-%m-%Y`, with invalid entries safely coerced to missing.
- Numeric fields are converted with coercion; `education` and `marital_status` are categorical.
- Missing `income` is left missing because the source has no justified imputation value. No incomplete rows are deleted.
- Exact duplicate rows are removed; no business-key deduplication is attempted.
- IQR outliers are diagnostic only. No outlier records are deleted.

## Measured results

- Raw dimensions: **2,240 rows × 29 columns**.
- Cleaned dimensions: **2,240 rows × 29 columns**.
- Exact duplicate rows removed: **0**.
- Missing values: **24 in `income` (1.071% of the raw data)** before and after cleaning. No other raw field is missing.
- `dt_customer`: **0** invalid date values under the documented day-month-year interpretation. Export uses ISO `YYYY-MM-DD`.
- Category labels are preserved: `education` has 5 distinct labels and `marital_status` has 8.
- IQR (1.5×IQR) flags among eligible non-ID, non-binary numeric fields: `year_birth` 3; `income` 8; `mntwines` 35; `mntfruits` 227; `mntmeatproducts` 175; `mntfishproducts` 223; `mntsweetproducts` 248; `mntgoldprods` 207; `numdealspurchases` 86; `numwebpurchases` 4; `numcatalogpurchases` 23; `numwebvisitsmonth` 8. These are retained for review, not presumed errors.

The validation script passed: it reloaded the export, confirmed normalized columns, no duplicate rows, expected row count, numeric fields, category label preservation, parsed date type and unchanged missing income. See `data_quality_report.md` and `before_after_comparison.csv` for field-level evidence.
