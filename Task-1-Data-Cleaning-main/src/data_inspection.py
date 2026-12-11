"""Inspect the source customer dataset and emit a factual Markdown report."""
from pathlib import Path
import pandas as pd
from pandas.api.types import is_object_dtype, is_string_dtype

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "raw_dataset.csv"


def load_raw(path: Path = RAW) -> pd.DataFrame:
    # Kaggle source file is tab-delimited despite its .csv extension.
    return pd.read_csv(path, sep="\t")


def inspect(df: pd.DataFrame) -> dict:
    missing = df.isna().sum()
    return {
        "rows": len(df), "columns": len(df.columns),
        "column_names": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing": {c: {"count": int(missing[c]), "percent": round(100 * missing[c] / len(df), 3)} for c in df.columns},
        "duplicates": int(df.duplicated().sum()),
        "categorical_unique": {c: sorted(df[c].dropna().astype(str).unique().tolist()) for c in df.columns if is_object_dtype(df[c].dtype) or is_string_dtype(df[c].dtype)},
        "numeric_summary": df.select_dtypes(include="number").describe().round(3),
        "date_parse": pd.to_datetime(df["Dt_Customer"], format="%d-%m-%Y", errors="coerce"),
        "outliers": _iqr_flags(df),
    }


def _iqr_flags(df: pd.DataFrame) -> dict[str, int]:
    numeric = df.select_dtypes(include="number")
    # IQR screening is meaningful for continuous/discrete measurements, not IDs or binary flags.
    numeric = numeric[[c for c in numeric.columns if c.lower() != "id" and numeric[c].nunique(dropna=True) > 10]]
    q1, q3 = numeric.quantile(.25), numeric.quantile(.75)
    iqr = q3 - q1
    counts = ((numeric < q1 - 1.5 * iqr) | (numeric > q3 + 1.5 * iqr)).sum()
    return {str(col): int(count) for col, count in counts.items() if count > 0}


def write_report(result: dict, output: Path = ROOT / "reports" / "data_quality_report.md") -> None:
    info = result
    missing = pd.DataFrame(info["missing"]).T
    text = ["# Data quality inspection", "", "## Source snapshot", "", f"- Rows: {info['rows']}", f"- Columns: {info['columns']}", f"- Exact duplicate rows: {info['duplicates']}", "- Source delimiter: tab (TSV content in a `.csv` file)", "", "## Columns and inferred source types", "", "| Column | Type | Missing | Missing % |", "|---|---|---:|---:|"]
    for col, dtype in info["dtypes"].items():
        m = info["missing"][col]
        text.append(f"| {col} | {dtype} | {m['count']} | {m['percent']:.3f}% |")
    text += ["", "## Categorical cardinality", ""]
    for col, values in info["categorical_unique"].items():
        text.append(f"- **{col}** ({len(values)} unique): {', '.join(values)}")
    numeric = info["numeric_summary"].reset_index(names="statistic")
    numeric.columns = [str(c) for c in numeric.columns]
    table = ["| " + " | ".join(numeric.columns) + " |", "|" + "|".join(["---"] * len(numeric.columns)) + "|"]
    table += ["| " + " | ".join(str(v) for v in row) + " |" for row in numeric.itertuples(index=False, name=None)]
    text += ["", "## Numerical summary", "", *table, "", "## IQR screening flags", "", *(f"- {col}: {count} potential outlier row(s)" for col, count in info["outliers"].items()), "- Flags use 1.5 × IQR and are retained; they are not proof of errors.", "", "## Date inspection", "", f"- `Dt_Customer` parsed using day-month-year format; invalid/unparsed values: {int(info['date_parse'].isna().sum())}.", "", "## Potential issues requiring interpretation", "", "- Missing `Income` values are retained as missing because no defensible customer-level value can be inferred.", "- Low-frequency category labels are reported without merging meaningful or ambiguous labels.", ""]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(text), encoding="utf-8")


if __name__ == "__main__":
    write_report(inspect(load_raw()))
    print(f"Inspection report written under {ROOT / 'reports'}")
