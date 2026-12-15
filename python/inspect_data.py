"""
Step 1: Inspect the raw IPL CSV datasets (matches.csv and deliveries.csv).
Prints row counts, column names, data types, missing values, duplicates,
date range, and important categorical values before any cleaning.
"""

from pathlib import Path
import pandas as pd


# Path configuration (relative to project root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
MATCHES_FILE = RAW_DIR / "matches.csv"
DELIVERIES_FILE = RAW_DIR / "deliveries.csv"


def inspect_csv_files():
    """Load raw CSV files and print a beginner-friendly inspection summary."""
    if not MATCHES_FILE.exists() or not DELIVERIES_FILE.exists():
        print("ERROR: Raw dataset files not found in:", RAW_DIR)
        print("Please place matches.csv and deliveries.csv inside data/raw/.")
        return

    matches = pd.read_csv(MATCHES_FILE, keep_default_na=True, na_values=["NA", ""])
    deliveries = pd.read_csv(DELIVERIES_FILE, keep_default_na=True, na_values=["NA", ""])

    print("=" * 65)
    print("1. MATCHES DATASET SUMMARY")
    print("=" * 65)
    print(f"Row count       : {len(matches):,}")
    print(f"Column count    : {len(matches.columns)}")
    print(f"Duplicate rows  : {matches.duplicated().sum()}")
    print(f"Duplicate IDs   : {matches['id'].duplicated().sum()}")
    print(f"Date range      : {matches['date'].min()} to {matches['date'].max()}")
    print(f"Total seasons   : {matches['season'].nunique()} -> {sorted(matches['season'].unique())}")
    print(f"Super over flags: {matches['super_over'].value_counts(dropna=False).to_dict()}")

    print("\nColumns & Data Types (matches.csv):")
    for col in matches.columns:
        null_count = matches[col].isna().sum()
        print(f"  - {col:<18} | dtype={str(matches[col].dtype):<10} | nulls={null_count}")

    print("\n" + "=" * 65)
    print("2. DELIVERIES DATASET SUMMARY")
    print("=" * 65)
    print(f"Row count       : {len(deliveries):,}")
    print(f"Column count    : {len(deliveries.columns)}")
    print(f"Duplicate rows  : {deliveries.duplicated().sum()}")

    # Check orphan deliveries whose match_id is missing from matches.csv
    orphan_count = (~deliveries["match_id"].isin(matches["id"])).sum()
    print(f"Orphan match_ids: {orphan_count}")

    # Check missing/invalid over or ball values
    invalid_over = deliveries["over"].isna().sum() + (deliveries["over"] < 0).sum()
    invalid_ball = deliveries["ball"].isna().sum() + (deliveries["ball"] <= 0).sum()
    print(f"Invalid over    : {invalid_over}")
    print(f"Invalid ball    : {invalid_ball}")

    print("\nColumns & Data Types (deliveries.csv):")
    for col in deliveries.columns:
        null_count = deliveries[col].isna().sum()
        print(f"  - {col:<18} | dtype={str(deliveries[col].dtype):<10} | nulls={null_count}")

    print("\nInning numbers present :", sorted(deliveries["inning"].unique().tolist()))
    print("Extras types present   :", deliveries["extras_type"].value_counts(dropna=False).to_dict())
    print("Dismissal kinds present:", deliveries["dismissal_kind"].value_counts(dropna=False).to_dict())


if __name__ == "__main__":
    inspect_csv_files()
