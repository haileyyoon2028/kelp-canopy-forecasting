#!/usr/bin/env python
"""SEALED TEST on 2020 Q1 - 2026 Q3, REVISION 35. Runs ONCE.

Of the 27 test quarters, the 18 from 2022 Q2 onward did not exist when this
method was frozen, so that span is prospective rather than merely held out.
Configurations fixed by outputs/tables/r35/final_selection_r35.csv (D-057).

Configurations are fixed by outputs/tables/r35/final_selection_r35.csv under a
rule declared before any test data was touched (D-044, D-057):

    enet  thermal     env100  (1.0 sd)            pooled-best for enet
    enet  combined    cmb125  (125 km x 1.0 sd)   mainland-best for enet
    hgb   geographic  bw300   (300 km)            both roles for hgb
    rf    combined    cmb300  (300 km x 2.0 sd)   both roles for rf (D-057)
    plus unweighted for each family (one fit per year, not per target)

PRIMARY result  = each family's pooled-best weighted config vs unweighted.
SECONDARY       = stratum-specific system, ASSEMBLED in analysis from these
                  outputs (mainland rows weighted, island rows unweighted).
                  No extra compute; not produced by this script.

Site universe is the 1,147 development sites, held fixed so that period is not
confounded with universe. The development rows inside the wider frame are
asserted identical to the frame the twelve configurations were trained on.

Loop is config-outer, year-inner: a partial run then leaves complete six-year
results for whichever families finished, rather than an unusable part-window.

Usage:  python src/run_frozen_test_r35.py        (everything)
        python src/run_frozen_test_r35.py enet   (one or more families)
"""
from __future__ import annotations
import sys, time
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
import run_geographic_arm_r35 as geo

PROC = PROJECT_ROOT / "data" / "processed" / "r35"
OUT  = PROJECT_ROOT / "data" / "interim" / "r35" / "test_run"
OUT.mkdir(parents=True, exist_ok=True)
LOG  = OUT / "run_log.txt"

TEST_YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
DESC = ["sst_mean", "sst_damping"]
# cheap families first: a partial run still yields a complete linear result
# (family, config, geographic bandwidth km or None, thermal bandwidth sd or None)
WEIGHTED = [("enet", "env100", None,  1.00),
            ("enet", "cmb125", 125.0, 1.00),
            ("hgb",  "bw300",  300.0, None),
            ("rf",   "cmb300", 300.0, 2.00)]
TRUNC = geo.TRUNC


def log(msg):
    line = f"{time.strftime('%H:%M:%S')}  {msg}"
    print(line, flush=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def load_test():
    feat = pd.read_csv(PROC / "features_r35.csv")
    dev = (feat[(feat.year >= 2002) & (feat.year <= 2013)]
           .dropna(subset=geo.FEATURES + ["y"]).reset_index(drop=True))
    sites = np.sort(dev.site_id.unique())
    assert len(sites) == 1147, f"{len(sites)} development sites"

    d = (feat[(feat.year >= 2002) & (feat.year <= 2026)
              & feat.site_id.isin(sites)]
         .dropna(subset=geo.FEATURES + ["y"]).reset_index(drop=True))
    chk = d[d.year <= 2013].reset_index(drop=True)
    assert len(chk) == len(dev) == 39_603, "development subset changed"
    assert np.allclose(chk.y.values, dev.y.values), "development rows differ"

    S = (d.groupby("site_id").agg(lat=("lat", "first"), lon=("lon", "first"))
           .reindex(sites).reset_index())
    assert S.notna().all().all()
    pos = {s: i for i, s in enumerate(S.site_id.values)}

    R = 6371.0088
    la, lo = np.radians(S.lat.values), np.radians(S.lon.values)
    a = (np.sin((la[:, None] - la[None, :]) / 2) ** 2
         + np.cos(la)[:, None] * np.cos(la)[None, :]
         * np.sin((lo[:, None] - lo[None, :]) / 2) ** 2)
    Dg = 2 * R * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    np.fill_diagonal(Dg, 0.0)
    return d, S, pos, Dg


_TH = {}
def thermal(vy, site_order):
    if vy not in _TH:
        ED = pd.read_csv(PROC / "site_env_descriptors_r35.csv")
        e = (ED[ED.valid_year == vy].set_index("site_id")
               .reindex(site_order)[DESC])
        assert e.notna().all().all(), f"missing descriptors for {vy}"
        Z = ((e - e.mean()) / e.std()).values
        _TH[vy] = np.sqrt(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1))
    return _TH[vy]


def _frame(fam, d, vy):
    tr = d[d.year <= vy - 1].reset_index(drop=True)
    va = d[d.year == vy].reset_index(drop=True)
    design = geo.linear_design if fam == "enet" else (lambda df: df[geo.FEATURES])
    out = va[["site_id", "year", "quarter", "y"]].copy()
    out["pred"] = np.nan
    return tr, va, design(tr), design(va), tr["y"].values, out


def run_unweighted(fam, vy, d):
    fp = OUT / f"pred__{fam}__unweighted__{vy}.csv"
    if fp.exists():
        log(f"skip  {fp.name}")
        return
    t0 = time.time()
    tr, va, Xtr, Xva, ytr, out = _frame(fam, d, vy)
    w = np.ones(len(tr))                                    # D-032
    out["pred"] = np.clip(geo.fit_predict(fam, Xtr, ytr, w, Xva), 0.0, 1.0)
    assert out["pred"].notna().all()
    out.insert(0, "family", fam); out.insert(1, "config", "unweighted")
    out.to_csv(fp, index=False)
    log(f"WROTE {fp.name}  ({len(out):,} rows, {len(tr):,} train, "
        f"{time.time() - t0:.0f}s)")


def run_weighted(fam, cfg, vy, hg, hz, d, pos, Dg, site_order):
    fp = OUT / f"pred__{fam}__{cfg}__{vy}.csv"
    if fp.exists():
        log(f"skip  {fp.name}")
        return
    t0 = time.time()
    tr, va, Xtr, Xva, ytr, out = _frame(fam, d, vy)
    tr_pos = np.array([pos[s] for s in tr.site_id.values])
    Dz = thermal(vy, site_order) if hz is not None else None

    diag_fp = OUT / f"wdiag__{cfg}__{vy}.csv"
    need_diag = not diag_fp.exists()
    diags = []
    targets = va.site_id.unique()
    min_rows = 10 ** 9

    for k, s in enumerate(targets, 1):
        dg = Dg[pos[s], tr_pos]
        keep = (np.ones(len(tr_pos), dtype=bool) if hg is None
                else dg <= TRUNC * hg)
        if hz is not None:
            keep &= (Dz[pos[s], tr_pos] <= TRUNC * hz)
        assert keep.sum() > 0, f"empty neighbourhood, site {s}, {cfg}, {vy}"
        min_rows = min(min_rows, int(keep.sum()))
        w = (np.ones(int(keep.sum())) if hg is None
             else np.exp(-(dg[keep] / hg) ** 2))
        if hz is not None:
            w = w * np.exp(-(Dz[pos[s], tr_pos][keep] / hz) ** 2)
        idx = np.where(va.site_id.values == s)[0]
        out.loc[idx, "pred"] = np.clip(
            geo.fit_predict(fam, Xtr.loc[keep], ytr[keep], w, Xva.iloc[idx]),
            0.0, 1.0)

        if need_diag:
            sw = pd.Series(w).groupby(tr.site_id.values[keep]).sum()
            diags.append({"site_id": s, "rows_kept": int(keep.sum()),
                          "sites_kept": int(len(sw)),
                          "ess_obs": float(w.sum() ** 2 / (w ** 2).sum()),
                          "ess_sites": float(sw.sum() ** 2 / (sw ** 2).sum()),
                          "top5_site_share": float(sw.nlargest(5).sum() / sw.sum())})

        if k % 200 == 0 or k == len(targets):
            el = time.time() - t0
            log(f"{fam} {cfg} {vy}: {k}/{len(targets)}, {el/60:.1f} min, "
                f"ETA {el/k*(len(targets)-k)/60:.1f} min")

    if need_diag:
        pd.DataFrame(diags).to_csv(diag_fp, index=False)

    assert out["pred"].notna().all(), f"unfilled predictions in {fp.name}"
    out.insert(0, "family", fam); out.insert(1, "config", cfg)
    out.to_csv(fp, index=False)
    log(f"WROTE {fp.name}  ({len(out):,} rows, {len(tr):,} train, "
        f"{time.time() - t0:.0f}s, smallest neighbourhood {min_rows})")


def main():
    fams = [a for a in sys.argv[1:] if a in ("enet", "rf", "hgb")] or \
           ["enet", "rf", "hgb"]
    d, S, pos, Dg = load_test()
    order = S.site_id.values
    log("=" * 60)
    log(f"SEALED TEST 2020-2026  families: {' '.join(fams)}")
    log(f"{len(d):,} frame rows, {len(S):,} sites, "
        f"{int(d.year.between(2020,2026).sum()):,} evaluation rows")

    for fam in fams:
        for vy in TEST_YEARS:
            run_unweighted(fam, vy, d)
    for fam, cfg, hg, hz in WEIGHTED:
        if fam not in fams:
            continue
        for vy in TEST_YEARS:
            run_weighted(fam, cfg, vy, hg, hz, d, pos, Dg, order)

    log("ALL DONE")


if __name__ == "__main__":
    main()
