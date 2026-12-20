from __future__ import annotations
import re
import numpy as np
import pandas as pd

# Canonical features shared by the VCT and Tracker.gg sources.
FEATURES = ["acs", "adr", "kast_pct", "opening_diff", "deaths"]
DIMENSIONS = ["combat_score", "team_score", "opening_score", "survivability_score"]
WEIGHTS = {c: 0.25 for c in DIMENSIONS}

VCT_MAP = {
    "acs": "acs_all",
    "adr": "adr_all",
    "kast_pct": "kast_all",
    "first_kills": "fk_all",
    "first_deaths": "fd_all",
    "deaths": "deaths_all",
    "kills": "kills_all",
    "assists": "assists_all",
}
TRACKER_MAP = {
    "acs": "acs",
    "adr": "adr",
    "kast_pct": "kast_pct",
    "first_kills": "first_kills",
    "first_deaths": "first_deaths",
    "deaths": "deaths",
    "kills": "kills",
    "assists": "assists",
}

def normalize_vct(df: pd.DataFrame) -> pd.DataFrame:
    missing = [v for v in VCT_MAP.values() if v not in df.columns]
    if missing:
        raise ValueError(f"VCT source is missing required columns: {missing}")
    out = pd.DataFrame({k: pd.to_numeric(df[v], errors="coerce") for k, v in VCT_MAP.items()})
    out["opening_diff"] = out["first_kills"] - out["first_deaths"]
    return out

def normalize_tracker(df: pd.DataFrame) -> pd.DataFrame:
    missing = [v for v in TRACKER_MAP.values() if v not in df.columns]
    if missing:
        raise ValueError(f"Tracker.gg CSV is missing required columns: {missing}")
    out = pd.DataFrame({k: pd.to_numeric(df[v], errors="coerce") for k, v in TRACKER_MAP.items()})
    out["opening_diff"] = out["first_kills"] - out["first_deaths"]
    return out

def clean_reference(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out = out.replace([np.inf, -np.inf], np.nan)
    out = out.dropna(subset=FEATURES)
    out = out[(out["acs"] >= 0) & (out["adr"] >= 0) &
              out["kast_pct"].between(0, 100) &
              (out["deaths"] >= 0)]
    return out.reset_index(drop=True)

def fit_percentile_reference(reference: pd.DataFrame) -> dict:
    return {c: np.sort(reference[c].dropna().to_numpy(dtype=float)) for c in FEATURES}

def percentile(values, sorted_reference, higher_is_better=True):
    arr = np.asarray(values, dtype=float)
    # Mid-rank style empirical CDF, clipped to [0,1].
    scores = np.searchsorted(sorted_reference, arr, side="right") / max(len(sorted_reference), 1)
    return scores if higher_is_better else 1.0 - scores

def add_rating(df: pd.DataFrame, percentile_reference: dict) -> pd.DataFrame:
    out = df.copy()
    out["combat_score"] = (
        percentile(out["acs"], percentile_reference["acs"]) +
        percentile(out["adr"], percentile_reference["adr"])
    ) / 2
    out["team_score"] = percentile(out["kast_pct"], percentile_reference["kast_pct"])
    out["opening_score"] = percentile(out["opening_diff"], percentile_reference["opening_diff"])
    out["survivability_score"] = percentile(
        out["deaths"], percentile_reference["deaths"], higher_is_better=False
    )
    out["VALORANK"] = sum(out[c] * w for c, w in WEIGHTS.items())
    return out

def validate_tracker_input(df: pd.DataFrame) -> None:
    required = ["acs", "adr", "kast_pct", "first_kills", "first_deaths", "deaths"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing Tracker.gg fields: {missing}")
    numeric = df[required].apply(pd.to_numeric, errors="coerce")
    if numeric.isna().any().any():
        raise ValueError("Required statistics contain blank or non-numeric values.")
    if not numeric["kast_pct"].between(0, 100).all():
        raise ValueError("kast_pct must use percentage points, e.g. 72.5, not 0.725.")
    if (numeric[["acs", "adr", "first_kills", "first_deaths", "deaths"]] < 0).any().any():
        raise ValueError("ACS, ADR, FK, FD, and deaths cannot be negative.")
