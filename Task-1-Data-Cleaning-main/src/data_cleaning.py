"""Reproducible cleaning pipeline. Raw input is never modified."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "raw_dataset.csv"
OUTPUT = ROOT / "data" / "processed" / "cleaned_dataset.csv"

NUMERIC_COLUMNS = ["id", "year_birth", "income", "kidhome", "teenhome", "recency", "mntwines", "mntfruits", "mntmeatproducts", "mntfishproducts", "mntsweetproducts", "mntgoldprods", "numdealspurchases", "numwebpurchases", "numcatalogpurchases", "numstorepurchases", "numwebvisitsmonth", "acceptedcmp3", "acceptedcmp4", "acceptedcmp5", "acceptedcmp1", "acceptedcmp2", "complain", "z_costcontact", "z_revenue", "response"]
CATEGORICAL_COLUMNS = ["education", "marital_status"]


def clean_dataframe(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = (df.columns.str.strip().str.lower().str.replace(r"[^a-z0-9]+", "_", regex=True).str.strip("_"))
    # Trim text cells; preserve category spelling and distinctions as supplied.
    for col in df.columns[df.dtypes == object]:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)
    # Dataset documents dates as dd-mm-yyyy; strict format avoids locale ambiguity.
    if "dt_customer" in df:
        df["dt_customer"] = pd.to_datetime(df["dt_customer"], format="%d-%m-%Y", errors="coerce")
    for col in NUMERIC_COLUMNS:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in CATEGORICAL_COLUMNS:
        if col in df:
            df[col] = df[col].astype("category")
    # Exact row duplicates only; no key-based deduplication that could discard valid events.
    return df.drop_duplicates().reset_index(drop=True)


def run(input_path: Path = RAW, output_path: Path = OUTPUT) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = pd.read_csv(input_path, sep="\t")
    cleaned = clean_dataframe(raw)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # ISO date representation makes the exported date unambiguous.
    cleaned.to_csv(output_path, index=False, date_format="%Y-%m-%d")
    return raw, cleaned


if __name__ == "__main__":
    before, after = run()
    print(f"Rows: {len(before)} -> {len(after)}; columns: {before.shape[1]} -> {after.shape[1]}")
    print(f"Exact duplicates removed: {len(before) - len(after)}")
