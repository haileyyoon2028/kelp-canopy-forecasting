#!/usr/bin/env python
"""Environmental (thermal-regime) similarity weighting arm, REVISION 35 REBUILD.

Derived mechanically from run_environmental_arm.py. Descriptors are the
D-053 definition (complete calendar years 2003..Y-1) on the 1,198-site grid;
learners and bandwidths are inherited unchanged from the revision-16 tuning.

Shares all machinery with run_geographic_arm.py. Only three things differ:

  1. Distance is Euclidean in standardised thermal-descriptor space (standard
     deviation units), not haversine kilometres.
  2. The descriptors, and therefore the distance matrix, are REBUILT FOR EVERY
     FOLD from that fold's own training window. The matrix must stay inside the
     fold loop: hoisting it out would silently leak later years into earlier
     folds and would raise no error.
  3. `unweighted` is not run here. It is identical to the geographic arm's
     unweighted configuration -- same rows, same features, same
     sample_weight=np.ones path (D-032) -- so those files are reused.

Usage:  python src/run_environmental_arm.py enet
        python src/run_environmental_arm.py rf hgb
"""
from __future__ import annotations
import sys, time
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
import run_geographic_arm_r35 as geo          # main() does not fire on import

PROC = PROJECT_ROOT / "data" / "processed" / "r35"
OUT  = PROJECT_ROOT / "data" / "interim" / "r35" / "env_arm"
OUT.mkdir(parents=True, exist_ok=True)
LOG  = OUT / "run_log.txt"

DESC       = ["sst_mean", "sst_damping"]
BANDWIDTHS = {"env025": 0.25, "env050": 0.50, "env100": 1.00, "env200": 2.00}
EXTRA      = {"env400": 4.00, "env3000": 30.00}      # ElasticNet only
TRUNC      = geo.TRUNC


def log(msg):
    line = f"{time.strftime('%H:%M:%S')}  {msg}"
    print(line, flush=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def thermal_matrix(val_year, order):
    """Pairwise distance in standardised descriptor space, for ONE fold."""
    ED = pd.read_csv(PROC / "site_env_descriptors_r35.csv")
    e = ED[ED.valid_year == val_year].set_index("site_id").reindex(order)[DESC]
    assert e.notna().all().all(), f"missing descriptors for fold {val_year}"
    Z = ((e - e.mean()) / e.std()).values
    D = np.sqrt(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1))
    assert np.isfinite(D).all(), "non-finite thermal distance"
    assert D.shape == (len(order), len(order)), "thermal matrix misaligned"
    return D


def run_block(fam, cfg, val_year, d, pos, Dm, h):
    fp = OUT / f"pred__{fam}__{cfg}__{val_year}.csv"
    if fp.exists():
        log(f"skip  {fp.name}")
        return

    tr = d[d.year <= val_year - 1].reset_index(drop=True)
    va = d[d.year == val_year].reset_index(drop=True)
    design = geo.linear_design if fam == "enet" else (lambda df: df[geo.FEATURES])
    Xtr, Xva = design(tr), design(va)
    ytr = tr["y"].values

    out = va[["site_id", "year", "quarter", "y"]].copy()
    out["pred"] = np.nan
    t0 = time.time()

    tr_site = tr.site_id.values
    tr_pos = np.array([pos[s] for s in tr_site])
    diag_fp = OUT / f"wdiag__{cfg}__{val_year}.csv"
    need_diag = not diag_fp.exists()      # weights are family-independent
    diags = []
    targets = va.site_id.unique()

    for k, s in enumerate(targets, 1):
        dist = Dm[pos[s], tr_pos]
        keep = dist <= TRUNC * h
        w = np.exp(-(dist[keep] / h) ** 2)
        idx = np.where(va.site_id.values == s)[0]
        out.loc[idx, "pred"] = np.clip(
            geo.fit_predict(fam, Xtr.loc[keep], ytr[keep], w, Xva.iloc[idx]),
            0.0, 1.0)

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
    fams = [a for a in sys.argv[1:] if a in ("enet", "rf", "hgb")]
    if not fams:
        print(__doc__)
        sys.exit(1)

    d, S, pos, _ = geo.load()             # geographic matrix discarded
    order = sorted(pos, key=pos.get)      # site_ids in index order
    log(f"=== environmental arm: {' '.join(fams)} ===")
    log(f"{len(d):,} rows, {len(order):,} sites, folds {geo.FOLDS}")

    for val_year in geo.FOLDS:
        Dm = thermal_matrix(val_year, order)
        log(f"fold {val_year}: thermal matrix built, max {Dm.max():.2f} sd")
        for cfg, h in BANDWIDTHS.items():
            for fam in fams:
                run_block(fam, cfg, val_year, d, pos, Dm, h)
        if "enet" in fams:
            for cfg, h in EXTRA.items():
                run_block("enet", cfg, val_year, d, pos, Dm, h)

    log("ALL DONE")


if __name__ == "__main__":
    main()
