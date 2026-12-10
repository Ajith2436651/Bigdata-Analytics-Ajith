"""Prepare the Scottish life expectancy and GDHI data for MongoDB.

Run from the repository root:
    python -m pip install -r python_warehouse/requirements.txt
    python python_warehouse/etl.py

The script keeps the original CSV files unchanged.
"""
from pathlib import Path
import os
import sys

import pandas as pd
from pymongo import MongoClient
from pymongo.errors import PyMongoError

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT))
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "Scottish_GDHI_Life_Expectancy")

FILES = {
    "life": "0102_life_expectancy_selected.csv",
    "gdhi": "0102_gdhi_long.csv",
    "integrated": "0102_integrated_data.csv",
}

def read_csv(key):
    path = DATA_DIR / FILES[key]
    if not path.exists():
        raise FileNotFoundError(
            f"Cannot find {path}. Put the original CSV files in the repository root "
            "or set DATA_DIR to the folder containing them."
        )
    return pd.read_csv(path)

def prepare_collections():
    """Read, clean and standardise the three supplied CSV datasets."""
    life = read_csv("life")
    gdhi = read_csv("gdhi")
    integrated = read_csv("integrated")

    # Convert source headings (which contain spaces/capital letters) into
    # consistent MongoDB-friendly snake_case field names.
    life = life.rename(columns={
        "Period": "period", "Country": "country", "Area type": "area_type",
        "Area code": "area_code", "Area name": "area_name", "Sex": "sex",
        "Age group": "age_group", "Life expectancy": "life_expectancy",
        "Lower confidence interval": "lower_confidence_interval",
        "Upper confidence interval": "upper_confidence_interval", "Year": "year",
    })
    gdhi = gdhi.rename(columns={
        "Region": "region", "LAD code": "area_code",
        "Region name": "area_name", "Year": "year",
        "GDHI_per_head": "gdhi_per_head",
    })
    integrated = integrated.rename(columns={
        "Period": "period", "Year": "year", "Country": "country",
        "Area code": "area_code", "Area name": "area_name", "Sex": "sex",
        "Age group": "age_group", "Life expectancy": "life_expectancy",
        "Lower confidence interval": "lower_confidence_interval",
        "Upper confidence interval": "upper_confidence_interval",
        "GDHI_per_head": "gdhi_per_head", "Income_band": "income_band",
    })

    required = {
        "life": {"area_code", "year", "age_group", "life_expectancy"},
        "gdhi": {"area_code", "year", "gdhi_per_head"},
        "integrated": {"area_code", "year", "age_group", "life_expectancy",
                       "gdhi_per_head", "income_band"},
    }
    for name, frame in [("life", life), ("gdhi", gdhi), ("integrated", integrated)]:
        missing = required[name] - set(frame.columns)
        if missing:
            raise ValueError(f"{FILES[name]} is missing expected columns: {sorted(missing)}")

    for frame in (life, gdhi, integrated):
        frame["year"] = pd.to_numeric(frame["year"], errors="raise").astype(int)
    for frame in (life, integrated):
        frame["life_expectancy"] = pd.to_numeric(frame["life_expectancy"], errors="coerce")
    gdhi["gdhi_per_head"] = pd.to_numeric(gdhi["gdhi_per_head"], errors="coerce")
    integrated["gdhi_per_head"] = pd.to_numeric(integrated["gdhi_per_head"], errors="coerce")

    # Keep only the two age categories required by the assignment.
    life = life[life["age_group"].isin(["<1", "60 to 64"])].copy()

    # Remove exact duplicate rows and rows that cannot be analysed.
    life = life.drop_duplicates()
    gdhi = gdhi.drop_duplicates()
    integrated = integrated.drop_duplicates()
    integrated = integrated.dropna(subset=[
        "area_code", "year", "life_expectancy", "gdhi_per_head", "income_band"
    ])

    # Check that the prepared integrated file agrees with the join keys in
    # the source files. The pre-prepared file preserves the project's
    # documented income-band definitions.
    joined = life.merge(
        gdhi[["area_code", "year", "gdhi_per_head"]],
        on=["area_code", "year"], how="inner", suffixes=("", "_from_gdhi")
    )
    if len(joined) != len(integrated):
        print(
            "Note: raw source join produced", len(joined),
            "rows; prepared integrated file contains", len(integrated),
            "rows. The prepared integrated file is loaded as the analysis collection."
        )

    return life, gdhi, integrated

def to_records(frame):
    # MongoDB cannot store pandas NaN values; replace them with None.
    clean = frame.astype(object).where(pd.notna(frame), None)
    return clean.to_dict(orient="records")

def main():
    try:
        life, gdhi, integrated = prepare_collections()
        print("Prepared data:")
        print(f"  life_expectancy: {len(life):,} rows")
        print(f"  gdhi:            {len(gdhi):,} rows")
        print(f"  integrated_data: {len(integrated):,} rows")
        print("Connecting to MongoDB:", MONGO_URI)
        with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
            client.admin.command("ping")
            db = client[DB_NAME]
            for name, frame in [
                ("life_expectancy", life),
                ("gdhi", gdhi),
                ("integrated_data", integrated),
            ]:
                collection = db[name]
                collection.delete_many({})
                records = to_records(frame)
                if records:
                    collection.insert_many(records, ordered=False)
                print(f"Loaded {len(records):,} documents into {DB_NAME}.{name}")
            db["integrated_data"].create_index(
                [("area_name", 1), ("age_group", 1), ("year", 1)]
            )
            db["integrated_data"].create_index([("income_band", 1), ("age_group", 1)])
        print("\nWarehouse load completed successfully.")
    except FileNotFoundError as exc:
        print("DATA FILE ERROR:", exc)
        sys.exit(1)
    except (PyMongoError, OSError, ValueError) as exc:
        print("\nCould not complete the warehouse load:", exc)
        print("Check that MongoDB is running and the CSV files are in the expected folder.")
        sys.exit(1)

if __name__ == "__main__":
    main()
