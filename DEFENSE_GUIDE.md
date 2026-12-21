# VALORANK — Technical Defense Guide (Proposal-Aligned v3.0)

## 1. One-sentence project explanation
VALORANK uses VCT professional player-map statistics to train and compare Linear Regression and Decision Tree Regression models that estimate the existing VCT `rating_all` value; manually collected Tracker.gg statistics are then passed through the saved models as a separate cross-source test.

## 2. Core research definitions
- **Independent variables (X):** predictor statistics supplied to the models.
- **Dependent variable (y):** the outcome being predicted; here, the existing VCT `rating_all` field.
- **Regression:** supervised learning used when the target is numeric and continuous.
- **DuckDB:** an embedded analytical database that supports SQL queries over local data without a separate database server.
- **Schema harmonization:** mapping differently named fields from two sources to a common schema while preserving their meaning and units.
- **Data leakage:** information from the held-out evaluation set influencing model fitting or preprocessing.
- **Generalization:** the ability to perform on records not used during model fitting.
- **Residual:** actual target minus predicted target.

## 3. Likely questions and defensible answers

### Why was VCT selected as the primary dataset?
The approved proposal specifies professional VCT player statistics as the primary research dataset. It provides player-map-level observations and an existing rating field, which can serve as the supervised learning target.

### Why use DuckDB instead of a CSV file?
DuckDB is a local analytical database with SQL support. It preserves a structured database format and allows the team to inspect tables, schemas, and query selected records. CSV is a flat text format and does not provide database query capabilities by itself. The project retains DuckDB as the primary source rather than silently replacing it with a CSV.

### What is the target variable?
The target is `rating_all`, the existing VCT rating in the player-map table. It is mapped internally to the canonical name `rating`. The models estimate this field from selected performance statistics.

### Why not use a custom weighted score as the target?
The approved proposal explicitly identifies the existing player rating as the dependent variable. Training against a custom score would answer a different research question: reproducing a team-designed formula rather than predicting the dataset's existing rating. This version follows the proposal.

### Which variables are used and why?
ACS and ADR represent combat output; kills, deaths, and assists represent direct combat events; KAST and headshot percentage add team-round involvement and shooting precision; opening differential captures early-round kill advantage. The chosen fields are also present in the manually transcribed Tracker.gg scoreboard, allowing consistent input mapping.

### Why exclude plants and defuses?
They are not consistently present in the selected Tracker.gg scoreboard fields. Using a feature in VCT training that cannot be supplied for Tracker.gg testing would break the shared input contract. A future version can add objective statistics if they are collected consistently in both sources.

### Why use `opening_diff` instead of first kills and first deaths separately?
The difference summarizes net opening advantage: first kills minus first deaths. Positive values indicate more first kills than first deaths; negative values indicate the reverse. It reduces two related counts to one interpretable feature. It still depends on map length and opportunities, which is documented as a limitation.

### Why Linear Regression?
It is an interpretable baseline for a continuous target. It estimates an additive linear relationship and provides coefficients that show the direction of association between predictors and predicted rating, conditional on the other predictors.

### Why Decision Tree Regression?
A decision tree can model threshold-based and nonlinear relationships without assuming one global linear equation. Its splits are visually interpretable. Depth and minimum leaf-size constraints reduce complexity and overfitting risk.

### Why include a mean baseline?
A model should be compared with a simple reference that always predicts the training mean. If a model cannot outperform this baseline on held-out data, the added complexity has not demonstrated predictive benefit.

### Why use an 80/20 split?
The training partition fits preprocessing and models; the held-out partition estimates performance on data excluded from fitting. Twenty percent is reserved to provide a meaningful evaluation sample while retaining most observations for training. The split ratio is a design choice, not a universal law.

### Why group by player_id?
A row-wise random split can place one player's records in both partitions, making the evaluation optimistic if player-specific patterns recur. Grouping by player_id tests performance on players not represented in training. If player_id is unavailable, match_id grouping is used; a random split is the last fallback and is reported in metadata.

### What is the role of random_state=42?
It makes the group/record partition reproducible so repeated runs use the same split, assuming the dataset and software behavior remain unchanged. The number 42 has no special statistical property.

### Why standardize Linear Regression inputs?
The predictors have different units and ranges. StandardScaler transforms each predictor using the training-set mean and standard deviation. This makes coefficient magnitudes more comparable in terms of one standard-deviation changes and keeps preprocessing inside the pipeline to prevent test leakage. Tree splits do not require standardization.

### What does MAE mean?
Mean Absolute Error is the average absolute difference between actual and predicted ratings. It is in the same unit as the rating and is straightforward to interpret.

### What does MSE mean?
Mean Squared Error averages squared errors. It penalizes large errors more heavily and is expressed in squared rating units.

### What does RMSE mean?
Root Mean Squared Error is the square root of MSE. It is expressed in the original rating unit and remains sensitive to large errors.

### What does R² mean?
R² compares model error with the variation around the test-set mean. A value near 1 indicates strong fit relative to that baseline; 0 is similar to predicting the mean; a negative value means worse performance than the mean predictor on that test set. R² is not a percentage accuracy score.

### Why use Matplotlib?
Matplotlib produces reproducible static figures that can be saved in the project and inserted into reports or presentations. The decision-tree diagram explains splits; the coefficient chart explains the fitted linear model; actual-versus-predicted plots show agreement; residual plots reveal systematic error patterns.

### How should the coefficient chart be interpreted?
The inputs are standardized. A positive coefficient indicates a higher prediction for a one-standard-deviation increase in that feature, holding other features fixed. A negative coefficient indicates a lower prediction. Correlated predictors can make individual coefficients unstable, and coefficients do not establish causation.

### What is a residual plot used for?
A residual is actual minus predicted rating. Random scatter around zero is generally desirable. Curvature may indicate nonlinearity; a funnel shape may indicate changing error variance; clusters may indicate subgroups or omitted context.

### How is Tracker.gg used?
Tracker.gg is a secondary manual data source for testing. The team transcribes the visible statistics into a CSV with the canonical Tracker field names. The test script validates them, maps them into the shared schema, loads the trained VCT models, and produces estimated VCT-scale ratings. It does not retrain.

### Can Tracker.gg predictions be called validated ranked ratings?
No. The Tracker.gg input rows do not contain an independently verified `rating_all` target. Therefore, MAE, MSE, RMSE, and R² cannot be computed for those rows. The output is an exploratory cross-source estimate on the VCT rating scale. Validation on ranked players requires a representative ranked dataset with a defensible ground-truth rating.

### Why might VCT-trained predictions be biased on ranked players?
The training and application populations differ in skill level, team coordination, opponent strength, agent selection, and match context. This is a form of distribution shift. A model trained on professional players may not calibrate well for ranked players even when the columns have matching names.

### Does a high R² prove that the model measures skill?
No. It indicates that the model explains variation in the supplied target within the evaluation design. Since the target is an existing rating metric, the model learns to approximate that metric, including its assumptions and limitations. It does not independently prove that the rating is a complete measure of player skill.

### What are the most important limitations?
The rating target is inherited from the VCT source; map totals depend on round opportunities; the current feature set omits role, agent, map, side, opponent strength, and objective actions; Tracker.gg cross-source predictions lack ranked ground truth; and predictive associations are not causal effects.

## 4. Additional difficult questions

### Is this just reproducing a rating formula?
The task is supervised prediction of the existing VCT rating. If the source rating is derived from related performance statistics, those inputs will naturally be associated with the target. The model measures how well the selected features estimate the source rating; it does not independently validate the rating formula or prove a causal relationship.

### Why are K/D ratio and raw kill/death counts not both included?
The selected feature set includes kills and deaths as separate raw map totals. K/D ratio is mathematically derived from those counts and would introduce additional redundancy. The selected fields also map directly to the available Tracker.gg scoreboard.

### Why not use every available column?
Including every column can add noise, redundant variables, source-specific fields, and fields unavailable at testing time. Feature selection prioritizes interpretability, defensible relevance, and availability in both sources. Additional features should be added only after documenting their meaning, availability, and contribution through validation.

### What does a model's best score mean?
The model with the lowest MAE/RMSE and strongest R² on the same held-out split is the better estimator of `rating_all` under this experiment. The difference should be interpreted alongside the mean baseline, residual plots, and uncertainty. A tiny metric difference does not automatically establish a meaningful practical advantage.

### Why is player-grouped testing stricter?
It evaluates records from players excluded from fitting. A row-wise split can let the model learn patterns associated with the same player from the training rows and then test on that player's other rows. Grouping reduces this optimistic leakage route. It does not guarantee generalization to a different game mode, patch, or population.

## 5. Defense checklist before presentation
1. Run `python train_model.py` from the project root and retain the generated metrics and figures.
2. Confirm the reported DuckDB table and cleaning counts.
3. Confirm the split method is player-grouped, or clearly explain the fallback printed in metadata.
4. Compare both models against the mean baseline; do not claim a winner until actual results are inspected.
5. Read the metrics in rating units and avoid calling R² “accuracy.”
6. Open every generated plot and be prepared to explain its axes and interpretation.
7. Run `python test_player.py --input data/tracker_zacheuss_last5.csv --output outputs/tracker_predictions.csv` after training.
8. State clearly that Tracker.gg predictions are not validated ranked ratings.
9. Never invent missing fields, target labels, or evaluation results.

## 6. Reproducibility and artifact locations
- `models/linear_regression.joblib`, `models/decision_tree.joblib`: fitted estimators.
- `models/model_bundle.joblib`: feature/target contract and training metadata.
- `outputs/training_metrics.csv`: model and baseline metrics.
- `outputs/heldout_predictions.csv`: held-out actual values and predictions.
- `outputs/residuals.csv`: residual-level diagnostic data.
- `outputs/figures/`: saved Matplotlib figures.
- `outputs/training_metadata.json`: split, row counts, source table, and software metadata.
