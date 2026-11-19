#!/usr/bin/env python
"""Forecast giant kelp canopy one quarter ahead, with 90% prediction intervals.

Reads a feature table (one row per site-quarter, the 19 columns the model was
trained on) and writes forecasts. The model is NOT refitted and must not be
edited; it ships as models/r35/kelp_hgb_r35.joblib.

    python src/predict.py data/processed/r35/features_r35.csv -o forecasts.csv
    python src/predict.py new_quarter.csv -o forecasts.csv --quiet

Rows with any missing predictor are dropped and counted: the model was fitted
on complete cases and no imputation is performed (D-028).
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd
import joblib

DEFAULT_BUNDLE = Path(__file__).resolve().parents[1] / "models" / "r35" / "kelp_hgb_r35.joblib"
ID_COLS = ["site_id", "year", "quarter", "lat", "lon", "is_island", "label"]


def forecast(df: pd.DataFrame, bundle: dict) -> pd.DataFrame:
    feats = bundle["features"]
    missing = [c for c in feats if c not in df.columns]
    if missing:
        raise SystemExit(f"input is missing required columns: {missing}")

    complete = df[feats].notna().all(axis=1)
    use = df.loc[complete]
    pred = np.clip(bundle["model"].predict(use[feats]), 0.0, 1.0)

    band = pd.cut(pred, bundle["bands"], labels=bundle["band_labels"])
    half = pd.Series(band.map(bundle["half_widths"]), dtype=float)
    if half.isna().any():
        raise SystemExit("a forecast fell outside the calibrated bands")

    out = use[[c for c in ID_COLS if c in use.columns]].copy()
    out["forecast"] = pred
    out["lo90"] = np.clip(pred - half.values, 0.0, 1.0)
    out["hi90"] = np.clip(pred + half.values, 0.0, 1.0)
    out["interval_half_width"] = half.values
    if "n_pixels" in use.columns:
        out["forecast_m2"] = pred * use.n_pixels.values * 900.0
    out.attrs["dropped"] = int((~complete).sum())
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("features_csv", help="feature table to forecast from")
    ap.add_argument("-o", "--out", default="forecasts.csv")
    ap.add_argument("--bundle", default=str(DEFAULT_BUNDLE))
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    bundle = joblib.load(a.bundle)
    df = pd.read_csv(a.features_csv)
    out = forecast(df, bundle)
    out.to_csv(a.out, index=False)

    if not a.quiet:
        m = bundle["meta"]
        print(f"model   : {Path(a.bundle).name}  (trained {m['training_span']}, "
              f"{m['training_rows']:,} rows, {m['training_sites']:,} sites)")
        print(f"input   : {a.features_csv}  ({len(df):,} rows)")
        print(f"dropped : {out.attrs['dropped']:,} rows with a missing predictor")
        print(f"written : {a.out}  ({len(out):,} forecasts)")
        print(f"forecast: mean {out.forecast.mean():.5f}  "
              f"max {out.forecast.max():.5f}  zeros {(out.forecast == 0).mean():.1%}")
        print(f"interval: 90% nominal, 91.3% measured on the 2020-2026 sealed test")


if __name__ == "__main__":
    main()
