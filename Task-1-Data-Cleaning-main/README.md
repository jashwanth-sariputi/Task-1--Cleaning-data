# Task 1: Data Cleaning and Preprocessing

Entry-level data analyst internship project using the Customer Personality Analysis dataset.

## Objective

Inspect and prepare the supplied customer campaign dataset using a reproducible Pandas workflow. The raw data is preserved unchanged; the pipeline normalizes field names, trims text whitespace, parses the enrollment date, corrects numeric and categorical types, removes exact duplicate records, and validates the exported CSV. Missing income values remain missing because the dataset provides no defensible value to impute. Potential numeric outliers are reported for review and are not automatically deleted.

## Dataset and attribution

Customer Personality Analysis, attributed on Kaggle to Akash Patel and acknowledged there as provided by Dr. Omar Romero-Hernandez: [Kaggle dataset page](https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis). The Kaggle page lists the dataset license as CC0 Public Domain. The included raw file was supplied in `archive (10).zip` as tab-separated text despite its `.csv` extension. The project loader explicitly reads it as TSV. Check the source page before redistribution if its terms change.

## Technologies

Python, Pandas, NumPy, Matplotlib, Seaborn and Jupyter. Matplotlib and Seaborn are installed for optional exploratory plots; the cleaning and reports require Pandas.

## Repository layout

```text
Task-1-Data-Cleaning/
├── data/raw/raw_dataset.csv
├── data/processed/cleaned_dataset.csv
├── notebooks/data_cleaning.ipynb
├── src/data_inspection.py
├── src/data_cleaning.py
├── src/data_validation.py
├── reports/cleaning_summary.md
├── reports/data_quality_report.md
├── reports/before_after_comparison.csv
├── screenshots/
├── requirements.txt
├── .gitignore
└── README.md
```

## Methodology

1. Inspect dimensions, types, missingness, category values, numeric summaries, date parseability, duplicates and IQR screening flags.
2. Normalize column names to lowercase snake case and strip whitespace from string values. Existing category labels are preserved because rare values may be meaningful and cannot safely be merged without domain evidence.
3. Parse `Dt_Customer` strictly as day-month-year. Invalid dates become missing and are counted in the inspection report.
4. Convert numeric fields and categorical fields to appropriate types. Preserve missing `Income` as missing.
5. Drop exact duplicate rows only; retain statistical outliers for human review.
6. Export an ISO date CSV, reload it, validate it, and create column-level comparisons.

## Setup and execution

From this directory in PowerShell, create and activate a virtual environment, then install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run the pipeline from the project root:

```powershell
python src/data_inspection.py
python src/data_cleaning.py
python src/data_validation.py
```

Open the notebook with:

```powershell
jupyter notebook notebooks/data_cleaning.ipynb
```

The scripts resolve paths relative to their own files, so they also work when launched from another current directory. Never edit `data/raw/raw_dataset.csv` in place.

## Results

Measured on the supplied file: **2,240 rows × 29 columns before and after**; **0 exact duplicates**; **24 missing `income` values (1.071%)** retained; **0 invalid dates**; and **5 education / 8 marital-status labels** preserved. IQR flags are listed in `reports/cleaning_summary.md`; flagged observations are retained. The source is tab-separated despite its `.csv` extension.

## Deliverables and learnings

- Immutable raw input and cleaned export.
- Modular inspection, cleaning and validation scripts.
- Beginner-oriented notebook and generated reports.
- Key learning: a `.csv` extension does not guarantee comma separation, and unusual values require investigation rather than automatic correction.

## GitHub

This project is published at [Vallabh-2946/Task-1-Data-Cleaning](https://github.com/Vallabh-2946/Task-1-Data-Cleaning). The repository is public. To get a local copy:

```powershell
git clone https://github.com/Vallabh-2946/Task-1-Data-Cleaning.git
cd Task-1-Data-Cleaning
```

After making changes in the clone, commit and push them with:

```powershell
git add .
git commit -m "Describe your change"
git push
```

The raw dataset is listed as CC0 Public Domain on its Kaggle page. The included raw CSV came from the supplied archive and is small enough for the repository. Review dataset attribution and source terms if redistributing it elsewhere.
