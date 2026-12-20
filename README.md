# VALORANK — Full Project

## Overview
VALORANK is a research prototype that calculates a 0–1 player-performance score and trains two regression models to estimate that score. The VCT DuckDB file remains the primary training/reference dataset. Tracker.gg records are used only for separate personal testing.

## Quick start
1. Extract the project ZIP.
2. Open a terminal in the extracted `VALORANK_Full_Project` folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:

   `pip install -r requirements.txt`

5. Open `VALORANK.ipynb` in Jupyter.
6. Run the setup cells, inspect the DuckDB schema, then run **Part A — Model Training**.
7. Run **Part B — Personal Account Testing**.

## Training and testing are separate
- `python train_model.py` reads `data/vct_reference.duckdb`, performs an 80/20 split, evaluates Linear Regression and Decision Tree Regression, and saves model artifacts in `models/`.
- `python test_player.py --input data/tracker_zacheuss_last5.csv --output outputs/zacheuss_last5_results.csv` loads the saved models and scores Tracker.gg CSV records. It does not train or update models.

Run training again only when the reference dataset, model design, or scoring formula changes.

## Source variable harmonization
| Canonical variable | VCT DuckDB | Tracker.gg |
|---|---|---|
| ACS | `acs_all` | `acs` |
| ADR | `adr_all` | `adr` |
| KAST | `kast_all` | `kast_pct` |
| First kills | `fk_all` | `first_kills` |
| First deaths | `fd_all` | `first_deaths` |
| Deaths | `deaths_all` | `deaths` |
| Kills | `kills_all` | `kills` |
| Assists | `assists_all` | `assists` |

## VALORANK dimensions
- Combat: mean of ACS and ADR percentile scores.
- Team contribution: KAST percentile.
- Opening impact: percentile of first kills minus first deaths.
- Survivability: reverse percentile of deaths (fewer deaths score higher).
- Equal weights: 25% per dimension.

KAST must be entered as percentage points (72.5 means 72.5, not 0.725).

## Why the objective dimension was removed
The supplied Tracker.gg scoreboard does not expose plants and defuses. To keep training and testing on a consistent shared feature schema, the current version uses four dimensions available in both sources. Do not infer or fill objective statistics that are not shown.

## Important research limitations
1. VCT is professional play, not a ranked reference population.
2. The personal test result is relative to the professional VCT reference distribution, not a ranked percentile.
3. Match-level first-kill/death counts and deaths depend on match length and opportunity.
4. The models learn to reproduce the custom VALORANK formula. High R² does not validate the formula as a true skill measure.
5. The five supplied Tracker.gg records were manually transcribed from screenshots. The CSV is a demonstration/testing sample, not a representative ranked dataset.

## Files
- `data/vct_reference.duckdb`: original DuckDB reference dataset.
- `data/tracker_zacheuss_last5.csv`: five match sample.
- `data/tracker_matches_template.csv`: template for more match records.
- `src/valorank_core.py`: shared processing and scoring functions.
- `train_model.py`: training workflow.
- `test_player.py`: testing workflow.
- `VALORANK.ipynb`: guided project notebook.
