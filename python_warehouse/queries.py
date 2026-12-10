"""Five assignment queries, implemented with MongoDB aggregation pipelines."""
import argparse
import json
import os
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "Scottish_GDHI_Life_Expectancy")
COLLECTION = "integrated_data"

def q1(area):
    # Life expectancy at birth (<1) for one local authority.
    return [
        {"$match": {"area_name": area, "age_group": "<1"}},
        {"$project": {"_id": 0, "area_name": 1, "period": 1, "year": 1,
                      "sex": 1, "life_expectancy": 1}},
        {"$sort": {"year": 1, "sex": 1}},
    ]

def q2(area):
    # Additional life expectancy for the source category aged 60 to 64.
    return [
        {"$match": {"area_name": area, "age_group": "60 to 64"}},
        {"$project": {"_id": 0, "area_name": 1, "period": 1, "year": 1,
                      "sex": 1, "life_expectancy": 1}},
        {"$sort": {"year": 1, "sex": 1}},
    ]

def q3(income_band):
    # Average life expectancy at birth for a selected income band.
    return [
        {"$match": {"income_band": income_band, "age_group": "<1"}},
        {"$group": {"_id": "$income_band",
                    "average_life_expectancy": {"$avg": "$life_expectancy"},
                    "number_of_records": {"$sum": 1}}},
    ]

def q4(income_band):
    # Average additional life expectancy for the 60 to 64 category.
    return [
        {"$match": {"income_band": income_band, "age_group": "60 to 64"}},
        {"$group": {"_id": "$income_band",
                    "average_life_expectancy": {"$avg": "$life_expectancy"},
                    "number_of_records": {"$sum": 1}}},
    ]

def q5(area):
    # Annual GDHI per head for one local authority.
    return [
        {"$match": {"area_name": area}},
        {"$group": {"_id": {"area_name": "$area_name", "year": "$year"},
                    "gdhi_per_head": {"$first": "$gdhi_per_head"}}},
        {"$project": {"_id": 0, "area_name": "$_id.area_name",
                      "year": "$_id.year", "gdhi_per_head": 1}},
        {"$sort": {"year": 1}},
    ]

def main():
    parser = argparse.ArgumentParser(description="Run one of the five warehouse queries.")
    parser.add_argument("query", choices=["q1", "q2", "q3", "q4", "q5"])
    parser.add_argument("--area", default="Clackmannanshire")
    parser.add_argument("--income-band", default="Low",
                        choices=["Low", "Lower-middle", "Upper-middle", "High"])
    args = parser.parse_args()
    pipeline = {
        "q1": q1(args.area), "q2": q2(args.area),
        "q3": q3(args.income_band), "q4": q4(args.income_band),
        "q5": q5(args.area),
    }[args.query]
    with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
        client.admin.command("ping")
        results = list(client[DB_NAME][COLLECTION].aggregate(pipeline))
    print(json.dumps(results, indent=2, default=str))
    print(f"\nReturned {len(results)} result(s).")

if __name__ == "__main__":
    main()
