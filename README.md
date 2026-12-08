# Bigdata-Analytics-Ajith
Predicting life expectancy in Scotland from GDHI per head using Linear Regression and Random Forest.
# Predicting Life Expectancy in Scotland Using GDHI Per Head

Module: MOD008909 Big Data Analytics
Student: Ajith Reddy Gummi (ID: 2436651)

## What this project does
It joins two official ONS datasets (household income and life expectancy for
Scottish local authorities), then trains two machine learning models to
predict life expectancy.

## Files
- `MOD008909_Big_Data_Analytics.ipynb`: the main code (cleaning, merging, models, results)
- `scotland_integrated_dataset.csv`: the merged dataset
- `model_comparison_results.csv`: model scores
- `random_forest_feature_importance.csv`: which features mattered most
- `PowerPoint_Ajith.pdf`: presentation slides

## Method
- Target: life expectancy. Features: GDHI per head, year, sex.
- Data split 80/20 by local authority (25 train, 7 test).
- Models: Linear Regression and Random Forest.
- Random Forest tuned with GridSearchCV and 5-fold cross-validation.

## Results
Random Forest was best: RMSE 1.36 years and R² 0.79, compared with
Linear Regression at RMSE 1.51 and R² 0.74.

## How to run
Open the notebook in Google Colab. The notebook loads two original ONS Excel
files (life expectancy for local areas, and regional GDHI for Scotland), which
can be downloaded from the ONS website. The saved outputs of a full run are
included in the notebook, and the merged dataset used for modelling is
provided as `scotland_integrated_dataset.csv`.
