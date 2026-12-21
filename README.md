# VALORANK — Proposal-Aligned Notebook Project

## Main deliverable

`VALORANK.ipynb` contains the complete project logic. There are no project-specific Python script files. Data loading, DuckDB inspection, variable harmonization, preprocessing, training, evaluation, Matplotlib visualization, model saving, and Tracker.gg testing are all implemented in notebook cells with explanatory Markdown sections.

## Project structure

- `VALORANK.ipynb` — complete executable project and research explanation.
- `data/vct_reference.duckdb` — primary professional VCT dataset.
- `data/tracker_matches.csv` — five manually collected Tracker.gg matches.
- `data/tracker_matches.csv` — template for collecting additional matches.
- `data/variable_mapping.csv` — source-to-canonical variable mapping.
- `requirements.txt` — required Python packages.
- `DATA_DICTIONARY.md`, `DEFENSE_GUIDE.md`, `SQL_REFERENCE.md` — supplementary research documentation.

## Research target and algorithms

The dependent variable is the existing VCT `rating_all` field. The predictors are ACS, ADR, kills, deaths, assists, KAST percentage, headshot percentage, and opening differential (first kills minus first deaths). The notebook trains a mean baseline, Linear Regression, and Decision Tree Regression using the same held-out split.

Tracker.gg records are not used to train the models. They are harmonized to the same predictor schema and used for inference only. Since Tracker.gg does not supply the VCT `rating_all` value as ground truth, personal match predictions cannot be evaluated using supervised error metrics without a trusted target.

## Setup and execution

1. Extract the ZIP while preserving its folder structure.
2. Open a terminal in the extracted project folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start Jupyter:

   ```bash
   jupyter notebook
   ```

5. Open `VALORANK.ipynb` and choose **Kernel → Restart & Run All**.

The notebook creates `models/` and `outputs/` when run. Matplotlib figures are saved under `outputs/figures/`.

## Tracker.gg testing

The notebook reads `data/tracker_matches.csv` in Part B. To test more matches, add one row per player-map record to `data/tracker_matches.csv` (or a copy of it), then update `TRACKER_PATH` in Section 16 of the notebook. Required inputs: `acs`, `adr`, `kills`, `deaths`, `assists`, `kast_pct`, `headshot_pct`, `first_kills`, and `first_deaths`. Enter percentage fields in percentage points (e.g. 72.5, not 0.725). Never enter Riot passwords, session cookies, or authentication tokens.

## Important interpretation

A prediction on a Tracker.gg ranked record is an estimated value on the VCT-trained rating scale. It is not an official Tracker.gg rating and does not establish validated ranked-player accuracy. The professional and ranked populations may differ substantially.


## Personal Tracker.gg testing input

Use the single editable file `data/tracker_matches.csv`. Append or replace rows in this file for new tests; keep its filename and required column names unchanged. The notebook reads this same path each time, so no code edits are needed. Each row represents one player on one map.
