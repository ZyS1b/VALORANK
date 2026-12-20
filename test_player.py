from pathlib import Path
import argparse, sys
import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from valorank_core import normalize_tracker, validate_tracker_input, add_rating, FEATURES

parser = argparse.ArgumentParser(description="Test Tracker.gg match CSV records using the trained VALORANK models.")
parser.add_argument("--input", default="data/tracker_zacheuss_last5.csv", help="Tracker.gg-format CSV file")
parser.add_argument("--output", default="outputs/player_test_results.csv", help="Output CSV path")
args = parser.parse_args()

model_dir = ROOT / "models"
bundle_path = model_dir / "reference_bundle.joblib"
if not bundle_path.exists():
    raise FileNotFoundError("No trained model found. Run: python train_model.py")
bundle = joblib.load(bundle_path)
input_path = Path(args.input)
if not input_path.is_absolute(): input_path = ROOT / input_path
raw = pd.read_csv(input_path)
validate_tracker_input(raw)
normalized = normalize_tracker(raw)
scored = add_rating(normalized, bundle["percentile_reference"])

for model_name in ["linear_regression", "decision_tree"]:
    model_path = model_dir / f"{model_name}.joblib"
    if not model_path.exists(): raise FileNotFoundError(f"Missing {model_path.name}; retrain first.")
    model = joblib.load(model_path)
    scored[f"{model_name}_prediction"] = np.clip(model.predict(scored[FEATURES]), 0, 1)

# The formula score is the primary VALORANK result; predictions are model estimates of that formula.
meta_cols = [c for c in ["player_name","match_date","match_time","game_mode","map","result","team_score","opponent_score","agent"] if c in raw.columns]
result = pd.concat([raw[meta_cols].reset_index(drop=True), scored.reset_index(drop=True)], axis=1)
output_path = Path(args.output)
if not output_path.is_absolute(): output_path = ROOT / output_path
output_path.parent.mkdir(parents=True, exist_ok=True)
result.to_csv(output_path, index=False)
print(result[meta_cols + ["VALORANK","linear_regression_prediction","decision_tree_prediction"]].to_string(index=False))
print(f"\nSaved: {output_path}")
if "player_name" in result.columns:
    print("\nAccount summary:")
    print(result.groupby("player_name")["VALORANK"].agg(["count","mean","median","min","max"]).to_string())
