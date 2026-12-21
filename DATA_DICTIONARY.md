# VALORANK Data Dictionary — Proposal-Aligned v3.0

## Research target
`rating` is the canonical target variable and is mapped from the existing VCT `rating_all` field. The model predicts this existing VCT rating. No custom weighted-percentile VALORANK score is constructed as the training target in this version.

## Predictor variables

| Canonical field | VCT field | Tracker.gg field | Meaning |
|---|---|---|---|
| `acs` | `acs_all` | `acs` | Average Combat Score |
| `adr` | `adr_all` | `adr` | Average Damage per Round |
| `kills` | `kills_all` | `kills` | Player kills in the map |
| `deaths` | `deaths_all` | `deaths` | Player deaths in the map |
| `assists` | `assists_all` | `assists` | Player assists in the map |
| `kast_pct` | `kast_all` | `kast_pct` | Percentage of rounds with a kill, assist, survival, or trade |
| `headshot_pct` | `hs_pct_all` | `headshot_pct` | Headshot percentage |
| `opening_diff` | `fk_all - fd_all` | `first_kills - first_deaths` | First-kill differential |

KAST and headshot percentage use percentage points from 0 to 100. A value of 72 means 72%, not 0.72.

## Excluded variables and rationale
- `plants` and `defuses`: not consistently visible in the selected Tracker.gg scoreboard, so excluded from the shared feature set.
- `rating_all` from Tracker.gg: not available as ground truth in the manually collected match rows; it is only the VCT training target.
- `player_id`, `match_id`, `game_id`: identifiers used for data grouping and audit, never used as predictors.

## Cleaning
Rows missing the target are excluded. Missing predictors are retained and median-imputed using the training partition only. Invalid observed negative counts/metrics, percentages outside 0–100, nonpositive target values, and duplicate rows are removed. Target values are never imputed.
