from pathlib import Path
import sys, json
import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from valorank_core import normalize_vct, clean_reference, fit_percentile_reference, add_rating, FEATURES

DB_PATH = ROOT / "data" / "vct_reference.duckdb"
MODEL_DIR = ROOT / "models"
OUTPUT_DIR = ROOT / "outputs"
MODEL_DIR.mkdir(exist_ok=True); OUTPUT_DIR.mkdir(exist_ok=True)

def load_vct_from_duckdb(path):
    con = duckdb.connect(str(path), read_only=True)
    try:
        tables = [r[0] for r in con.execute("SHOW TABLES").fetchall()]
        # Prefer the player-map table; if naming differs, locate a table with required columns.
        preferred = next((t for t in tables if "player_map" in t.lower()), None)
        candidates = [preferred] if preferred else tables
        for table in candidates:
            if table is None: continue
            cols = [r[0] for r in con.execute(f'DESCRIBE "{table}"').fetchall()]
            required = {"acs_all","adr_all","kast_all","fk_all","fd_all","deaths_all","kills_all","assists_all"}
            if required.issubset(set(cols)):
                return con.execute(f'SELECT * FROM "{table}"').df(), table
        raise RuntimeError(f"No DuckDB table contains the expected player-map columns. Tables found: {tables}")
    finally:
        con.close()

raw, table_name = load_vct_from_duckdb(DB_PATH)
vct = clean_reference(normalize_vct(raw))
if len(vct) < 100:
    raise RuntimeError(f"Only {len(vct)} usable records found; inspect source table.")

# Split first; fit percentile reference only on training records to avoid test leakage.
train_idx, test_idx = train_test_split(vct.index, test_size=0.20, random_state=42)
train_raw, test_raw = vct.loc[train_idx].copy(), vct.loc[test_idx].copy()
percentile_reference = fit_percentile_reference(train_raw)
train_scored = add_rating(train_raw, percentile_reference)
test_scored = add_rating(test_raw, percentile_reference)

X_train, X_test = train_scored[FEATURES], test_scored[FEATURES]
y_train, y_test = train_scored["VALORANK"], test_scored["VALORANK"]

models = {
    "linear_regression": Pipeline([("imputer", SimpleImputer(strategy="median")), ("model", LinearRegression())]),
    "decision_tree": Pipeline([("imputer", SimpleImputer(strategy="median")),
                               ("model", DecisionTreeRegressor(max_depth=6, min_samples_leaf=25, random_state=42))])
}
metrics = []
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = np.clip(model.predict(X_test), 0, 1)
    metrics.append({"model": name, "MAE": mean_absolute_error(y_test, pred),
                    "MSE": mean_squared_error(y_test, pred),
                    "RMSE": mean_squared_error(y_test, pred) ** 0.5,
                    "R2": r2_score(y_test, pred)})
    joblib.dump(model, MODEL_DIR / f"{name}.joblib")

bundle = {
    "percentile_reference": percentile_reference,
    "features": FEATURES,
    "dimensions": ["combat_score","team_score","opening_score","survivability_score"],
    "weights": {"combat_score":0.25,"team_score":0.25,"opening_score":0.25,"survivability_score":0.25},
    "source_database": "data/vct_reference.duckdb",
    "source_table": table_name,
    "training_rows": int(len(train_raw)),
    "test_rows": int(len(test_raw)),
    "rating_version": "VALORANK-2.0-four-dimension-common-schema"
}
joblib.dump(bundle, MODEL_DIR / "reference_bundle.joblib")
metrics_df = pd.DataFrame(metrics)
metrics_df.to_csv(OUTPUT_DIR / "training_metrics.csv", index=False)
print(f"Source: {DB_PATH.name} | table: {table_name}")
print(f"Usable VCT records: {len(vct):,} | train: {len(train_raw):,} | held-out test: {len(test_raw):,}")
print(metrics_df.to_string(index=False))
print("Saved trained models and percentile reference to models/.")
