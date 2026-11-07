"""
Geographic similarity-weighting arm, REVISION 35 REBUILD (knb-lter-sbc.74.35).
Derived mechanically from run_geographic_arm.py; learners and hyperparameters
are inherited unchanged from the revision-16 tuning (not re-tuned).

Frozen specification (see docs/weighting_design.md, decisions D-026 to D-035):
  target        canopy fraction = canopy area / (habitat pixels x 900 m2)
  metric        MAE on fraction; predictions clipped to [0, 1]
  validation    expanding-window folds, train from 2002, validate one year at a time
  folds         2008-2013, six years (D-051: 2012 is a Landsat sensor-gap year)
  weights       w = exp(-(d_geo / h)^2), haversine km, truncated at 3h
  unweighted    EXPLICIT unit weights, never sample_weight=None (D-032)
  bandwidths    20, 50, 125, 300 km
  families      ElasticNet(1e-3, 0.5) | RF(100, 0.5, leaf 20) | HGB(abs err, 0.05, 31)

Usage (from the project root, with the `kelp` environment active):
    python src/run_geographic_arm.py            # all three families
    python src/run_geographic_arm.py enet       # one family (smoke test)
    python src/run_geographic_arm.py rf hgb     # the two slow families

Resumable: one CSV per (family, config, fold). Existing files are skipped, so an
interrupted run loses at most the block in progress.
"""
from __future__ import annotations

import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import ElasticNet
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore", category=ConvergenceWarning)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "data" / "interim" / "r35" / "geo_arm"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "run_log.txt"

FEATURES = ["lag1", "lag2", "lag4", "lag8", "roll4_mean", "trend1",
            "site_season_clim", "clim_dev", "zero_run",
            "quarter", "lat", "lon", "is_island", "log_potential_area",
            "site_mean_frac", "site_season_amp",
            "lag1_passes", "lag1_coverage", "lag1_rel_se"]

FOLDS = [2008, 2009, 2010, 2011, 2012, 2013]   # D-051; training is 2002..year-1
BANDWIDTHS = [20.0, 50.0, 125.0, 300.0]
TRUNC = 3.0


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    print(line, flush=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def load():
    feat = pd.read_csv(PROJECT_ROOT / "data" / "processed" / "r35" / "features_r35.csv")
    d = (feat[(feat.year >= 2002) & (feat.year <= 2013)]
         .dropna(subset=FEATURES + ["y"]).reset_index(drop=True))
    S = (d.groupby("site_id")
           .agg(lat=("lat", "first"), lon=("lon", "first")).reset_index())
    pos = {s: i for i, s in enumerate(S.site_id.values)}

    R = 6371.0088
    la, lo = np.radians(S.lat.values), np.radians(S.lon.values)
    a = (np.sin((la[:, None] - la[None, :]) / 2) ** 2
         + np.cos(la)[:, None] * np.cos(la)[None, :]
           * np.sin((lo[:, None] - lo[None, :]) / 2) ** 2)
    Dm = 2 * R * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    np.fill_diagonal(Dm, 0.0)

    assert len(d) == 39_603, f"expected 39,603 rows, got {len(d):,}"
    assert len(S) == 1_147, f"expected 1,147 sites, got {len(S):,}"
    return d, S, pos, Dm


def linear_design(df: pd.DataFrame) -> pd.DataFrame:
    X = df[FEATURES].drop(columns=["quarter"]).copy()
    for q in (1, 2, 3, 4):
        ind = (df["quarter"] == q).astype(float).values
        X[f"q{q}"] = ind
        X[f"q{q}_lag1"] = ind * df["lag1"].values
        X[f"q{q}_lag4"] = ind * df["lag4"].values
    return X


def new_model(fam: str):
    if fam == "enet":
        return ElasticNet(alpha=1e-3, l1_ratio=0.5, max_iter=20000, random_state=0)
    if fam == "rf":
        return RandomForestRegressor(n_estimators=100, max_features=0.5,
                                     min_samples_leaf=20, random_state=0, n_jobs=-1)
    if fam == "hgb":
        return HistGradientBoostingRegressor(loss="absolute_error", learning_rate=0.05,
                                             max_leaf_nodes=31, early_stopping=True,
                                             random_state=0)
    raise ValueError(f"unknown family {fam!r}")


def fit_predict(fam, Xtr, ytr, w, Xva):
    """ElasticNet is standardised using the WEIGHTED training distribution."""
    if fam == "enet":
        # At tight bandwidths some site descriptors are constant within the
        # neighbourhood, so the weighted variance can round to a tiny negative
        # value and numpy warns on sqrt. scikit-learn handles this by setting the
        # scale to 1 for constant features. Silence the noise in the narrowest
        # possible scope, then PROVE it was benign with a finiteness check.
        with np.errstate(invalid="ignore", divide="ignore"):
            sc = StandardScaler().fit(Xtr, sample_weight=w)
        Xtr_s, Xva_s = sc.transform(Xtr), sc.transform(Xva)
        assert np.isfinite(Xtr_s).all() and np.isfinite(Xva_s).all(), \
            "non-finite values after weighted standardisation"
        m = new_model(fam)
        m.fit(Xtr_s, ytr, sample_weight=w)
        return m.predict(Xva_s)
    m = new_model(fam)
    m.fit(Xtr, ytr, sample_weight=w)
    return m.predict(Xva)


def run_block(fam, cfg, val_year, d, pos, Dm):
    fp = OUT / f"pred__{fam}__{cfg}__{val_year}.csv"
    if fp.exists():
        log(f"skip  {fp.name}")
        return

    tr = d[d.year <= val_year - 1].reset_index(drop=True)
    va = d[d.year == val_year].reset_index(drop=True)
    design = linear_design if fam == "enet" else (lambda df: df[FEATURES])
    Xtr, Xva = design(tr), design(va)
    ytr = tr["y"].values

    out = va[["site_id", "year", "quarter", "y"]].copy()
    out["pred"] = np.nan
    t0 = time.time()

    if cfg == "unweighted":
        w = np.ones(len(tr))                      # EXPLICIT unit weights, D-032
        out["pred"] = np.clip(fit_predict(fam, Xtr, ytr, w, Xva), 0.0, 1.0)
        log(f"{fam} {cfg} {val_year}: single fit on {len(tr):,} rows, "
            f"{time.time() - t0:.1f}s")
    else:
        h = float(cfg[2:])
        tr_site = tr.site_id.values
        tr_pos = np.array([pos[s] for s in tr_site])
        diag_fp = OUT / f"wdiag__{cfg}__{val_year}.csv"
        need_diag = not diag_fp.exists()          # weights are family-independent
        diags = []
        targets = va.site_id.unique()

        for k, s in enumerate(targets, 1):
            dist = Dm[pos[s], tr_pos]
            keep = dist <= TRUNC * h
            w = np.exp(-(dist[keep] / h) ** 2)
            idx = np.where(va.site_id.values == s)[0]
            out.loc[idx, "pred"] = np.clip(
                fit_predict(fam, Xtr.loc[keep], ytr[keep], w, Xva.iloc[idx]), 0.0, 1.0)

            if need_diag:
                sw = pd.Series(w).groupby(tr_site[keep]).sum()
                diags.append({"site_id": s, "rows_kept": int(keep.sum()),
                              "sites_kept": int(len(sw)),
                              "ess_obs": float(w.sum() ** 2 / (w ** 2).sum()),
                              "ess_sites": float(sw.sum() ** 2 / (sw ** 2).sum()),
                              "top5_site_share": float(sw.nlargest(5).sum() / sw.sum())})

            if k % 100 == 0 or k == len(targets):
                el = time.time() - t0
                log(f"{fam} {cfg} {val_year}: {k}/{len(targets)} targets, "
                    f"{el / 60:.1f} min elapsed, "
                    f"ETA {el / k * (len(targets) - k) / 60:.1f} min")

        if need_diag:
            pd.DataFrame(diags).to_csv(diag_fp, index=False)

    assert out["pred"].notna().all(), f"unfilled predictions in {fp.name}"
    out.insert(0, "family", fam)
    out.insert(1, "config", cfg)
    out.to_csv(fp, index=False)
    log(f"WROTE {fp.name}  ({len(out):,} rows, {time.time() - t0:.0f}s)")


def main():
    fams = sys.argv[1:] or ["enet", "rf", "hgb"]
    for f in fams:
        new_model(f)                              # fail fast on a bad family name
    d, S, pos, Dm = load()
    log(f"loaded {len(d):,} rows, {len(S):,} sites | families = {fams}")
    configs = ["unweighted"] + [f"bw{int(h):03d}" for h in BANDWIDTHS]
    for fam in fams:
        for cfg in configs:
            for vy in FOLDS:
                run_block(fam, cfg, vy, d, pos, Dm)
    log("ALL DONE")


if __name__ == "__main__":
    main()
