# Big Data Analytics – 010-2 MongoDB Data Warehouse

## Project
An OLAP-style MongoDB warehouse for Scottish life expectancy and gross disposable household income (GDHI) per head.

## Database and collections
Database: `Scottish_GDHI_Life_Expectancy`

Collections:
- `life_expectancy`
- `gdhi`
- `integrated_data`

The five aggregation pipelines in `queries/` are designed to run against `integrated_data` in MongoDB Compass. The imported collection must use the field names shown in the query files (lowercase snake_case), for example `area_name`, `age_group`, `life_expectancy`, `income_band`, `year` and `gdhi_per_head`.

## Data files
- `0102_integrated_data.csv` – 2,560 matched records.
- `0102_gdhi_long.csv` – 832 annual GDHI records.
- `0102_life_expectancy_selected.csv` – 2,816 selected life expectancy records.

The data folder in this repository includes the prepared CSVs for reproducibility. If the assessment submission rules prohibit sharing source data, remove the data folder and retain the query scripts and README.

## Data preparation summary
The two source datasets were prepared and matched by local-authority code and year. Life expectancy was limited to `<1` and `60 to 64`. GDHI was reshaped to long format. The integrated dataset contains 2,560 matched records across 32 local authorities for 2003–2022. 256 later life expectancy records were not matched because GDHI coverage ends in 2022. Four project-created GDHI bands are used: Low, Lower-middle, Upper-middle and High.

## Query execution
In MongoDB Compass:
1. Open database `Scottish_GDHI_Life_Expectancy`.
2. Open collection `integrated_data`.
3. Select Aggregations.
4. Open the Text pipeline editor.
5. Paste one query from `queries/` and click Run.

## Calculated results from the prepared integrated CSV
- Q3, Low band at birth: average 76.10 years, 96 records.
- Q4, Low band at age category 60–64: average 20.44 additional years, 96 records.
- Q5, Clackmannanshire matched data: £12,327 in 2003 and £19,846 in 2022.

These figures are calculated from the prepared CSVs. Run the pipelines in Compass and verify the actual database output before describing them as live MongoDB results.

## GitHub requirement
The assessment requires the code in a GitHub repository, a README, and at least two meaningful commits. Suggested commit sequence:
1. `Add prepared datasets and MongoDB warehouse query pipelines`
2. `Document warehouse design, data preparation and query execution`

Do not claim these commits exist until they have actually been made in GitHub.
