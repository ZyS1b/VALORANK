# VALORANK

A VALORANT professional-player rating evaluator using predictive analytics.

## Project status
- Project scaffold initialized
- Git workflow: single `main` branch
- Dataset source: https://vct-reference.com/dataset
- Dataset download: pending; the current execution environment could not resolve the source host
- Model training: not started; inspect the database schema and target-variable relationships first

## Workflow
1. Inspect and validate the VCT Reference DuckDB database.
2. Preprocess player-map records and document missingness.
3. Perform exploratory data analysis.
4. Train Linear Regression and Decision Tree Regression models.
5. Compare models using MAE, MSE, and R².
6. Implement a prediction workflow and document limitations.

## Setup
```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
```

After placing `vct.duckdb` in `data/raw/`, inspect it with:
```bash
python -m src.inspect_dataset
```

## Dataset
Download the database from the official VCT Reference dataset page and place it at `data/raw/vct.duckdb`. Raw and processed data are excluded from Git.

## Repository policy
The project uses the `main` branch only. Commit changes directly to `main`, using clear commit messages.
