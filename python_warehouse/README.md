# Python + MongoDB Data Warehouse

This folder adds a Python loading and query layer to the existing Scottish GDHI and life-expectancy project. It does not replace or delete the original CSVs, notebook, JavaScript aggregation pipelines, report or presentation files.

## What it does

1. Reads the three prepared CSV files from the repository root.
2. Renames headings such as `Area name` and `Life expectancy` to consistent MongoDB fields such as `area_name` and `life_expectancy`.
3. filters life expectancy to the two assessment age categories: `<1` and `60 to 64`.
4. Removes exact duplicate rows and handles missing values.
5. Loads three MongoDB collections:
   - `life_expectancy`
   - `gdhi`
   - `integrated_data`
6. Runs the five required analysis queries using Python and MongoDB aggregation pipelines.

The existing prepared integrated CSV is used for the analysis collection so the project's existing income-band labels are preserved. The four bands are project-created categories: Low, Lower-middle, Upper-middle and High; they are not official ONS income bands.

## 1. Requirements

- Python 3.10 or newer
- MongoDB Community Server running locally, or a MongoDB Atlas connection string
- The three CSV files in the repository root:
  - `0102_life_expectancy_selected.csv`
  - `0102_gdhi_long.csv`
  - `0102_integrated_data.csv`

Open Command Prompt or the VS Code terminal in the repository root.

Install the Python packages:

```bash
python -m pip install -r python_warehouse/requirements.txt
```

## 2. Start MongoDB

If MongoDB Community Server is installed locally, start the MongoDB service. The default connection used by the scripts is:

```
mongodb://localhost:27017
```

For MongoDB Atlas, set the environment variable `MONGO_URI` to your own connection string. Do not put passwords in GitHub or share them in screenshots.

Windows Command Prompt example:

```bat
set MONGO_URI=mongodb://localhost:27017
```

## 3. Build/load the warehouse

From the repository root:

```bash
python python_warehouse/etl.py
```

The script creates/refreshes the database `Scottish_GDHI_Life_Expectancy` and its three collections. It replaces documents in those three collections each time it is run, so run it against the project database only.

Expected prepared row counts are approximately:
- life_expectancy: 2,816
- gdhi: 832
- integrated_data: 2,560

The integrated file contains 2,560 matched observations. The source life-expectancy file includes 2023–2024 rows without corresponding GDHI values in the supplied GDHI file, which ends in 2022. Those rows are not assigned invented income values.

## 4. Run the five queries

Run commands from the repository root:

```bash
python python_warehouse/queries.py q1 --area "Clackmannanshire"
python python_warehouse/queries.py q2 --area "Clackmannanshire"
python python_warehouse/queries.py q3 --income-band "Low"
python python_warehouse/queries.py q4 --income-band "Low"
python python_warehouse/queries.py q5 --area "Clackmannanshire"
```

- Q1: life expectancy at birth for a selected area.
- Q2: life expectancy in the source age category 60 to 64 for a selected area.
- Q3: average life expectancy at birth for a selected income band.
- Q4: average life expectancy in the source age category 60 to 64 for a selected income band.
- Q5: GDHI per head by year for a selected area.

To use another income band, choose one of: `Low`, `Lower-middle`, `Upper-middle`, or `High`.

## 5. View the warehouse in MongoDB Compass

Connect Compass to `mongodb://localhost:27017`, open database `Scottish_GDHI_Life_Expectancy`, and inspect the three collections. Open `integrated_data` to see the fields used by the queries. You can paste the existing JavaScript pipelines from `Q1.js` to `Q5.js` into the Aggregations tab as well.

## Important interpretation note

The `60 to 64` category is the age group label in the supplied source data. Its life-expectancy value represents additional expected years at that age category, not the person's age or total age at death. GDHI per head is an area-level economic measure; it is not the income of every individual household.

## Troubleshooting

- `ServerSelectionTimeoutError`: MongoDB is not running, or `MONGO_URI` is incorrect.
- `Cannot find ...csv`: run the command from the repository root and check the three CSV filenames.
- No results: check spelling and use one of the income-band labels shown above.
- Do not claim that a query ran successfully until you have run it and captured your own output.
