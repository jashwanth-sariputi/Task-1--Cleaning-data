"""Validate the processed CSV and write a column-wise before/after comparison."""
from pathlib import Path
import sys
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_cleaning import RAW, OUTPUT

ROOT = Path(__file__).resolve().parents[1]


def validate(raw_path: Path = RAW, cleaned_path: Path = OUTPUT) -> pd.DataFrame:
    raw = pd.read_csv(raw_path, sep="\t")
    clean = pd.read_csv(cleaned_path, parse_dates=["dt_customer"])
    assert clean.columns.str.fullmatch(r"[a-z0-9_]+").all(), "Column names are not normalized"
    assert not clean.duplicated().any(), "Duplicate rows remain"
    assert "dt_customer" in clean and pd.api.types.is_datetime64_any_dtype(clean["dt_customer"]), "Date did not reload as datetime"
    assert len(clean) == len(raw) - int(raw.duplicated().sum()), "Unexpected row count after exact deduplication"
    assert clean["income"].isna().sum() == raw["Income"].isna().sum(), "Income missingness changed unexpectedly"
    for col in ("income", "year_birth", "kidhome", "teenhome", "recency"):
        assert pd.api.types.is_numeric_dtype(clean[col]), f"{col} did not reload as numeric"
    for col in ("education", "marital_status"):
        source_col = col.title().replace("_", "_")
        if col == "marital_status": source_col = "Marital_Status"
        assert set(clean[col].dropna().astype(str)) == set(raw[source_col].dropna().astype(str).str.strip()), f"Category values changed in {col}"
    rows = []
    clean_by_lower = {c.lower(): c for c in clean.columns}
    for source in raw.columns:
        before_missing = int(raw[source].isna().sum())
        dest = clean_by_lower[source.lower()]
        after_missing = int(clean[dest].isna().sum())
        rows.append({"column": dest, "before_missing": before_missing, "after_missing": after_missing,
                     "before_missing_pct": round(100 * before_missing / len(raw), 3),
                     "after_missing_pct": round(100 * after_missing / len(clean), 3),
                     "before_distinct": int(raw[source].nunique(dropna=True)),
                     "after_distinct": int(clean[dest].nunique(dropna=True)),
                     "before_dtype": str(raw[source].dtype), "after_dtype": str(clean[dest].dtype)})
    comparison = pd.DataFrame(rows)
    comparison.to_csv(ROOT / "reports" / "before_after_comparison.csv", index=False)
    return comparison


if __name__ == "__main__":
    result = validate()
    print(f"Validation passed; wrote {len(result)} comparison rows.")
