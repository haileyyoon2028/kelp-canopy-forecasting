#!/usr/bin/env python
"""PLACEBO kernel control for the combined arm, REVISION 35.

Derived mechanically from run_combined_arm_r35.py by named substitution. The
kernel, bandwidths, truncation rule and learner hyperparameters are IDENTICAL.
The ONLY change: both distance matrices are relabelled by one random bijection
over sites, fixed per seed and shared between the geographic and thermal legs,
so every target gets a neighbourhood of the usual size and weight distribution
built from the WRONG sites. If weighting helps only by shrinking the effective
sample size, the placebo reproduces the gain. If it helps because nearby and
thermally similar forests carry more information, the placebo gives nothing.

w_ij = exp(-(d_geo/h_geo)^2) * exp(-(d_thermal/h_thermal)^2)

Bandwidths are paired on a DIAGONAL at matched tightness rather than crossed,
because a full 4x4 grid would be roughly four nights of compute for an arm whose
null result is pre-registered (D-043). A row is retained only if it satisfies
BOTH truncation criteria, so these configurations keep fewer rows than either
single arm at the same nominal tightness.

`unweighted` is not run: reused from the geographic arm (D-032 code path).

Usage:  python src/run_placebo_arm_r35.py enet
"""
from __future__ import annotations
import sys, time
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
import run_geographic_arm_r35 as geo
import run_environmental_arm_r35 as env      # reuse thermal_matrix, one definition only

OUT = PROJECT_ROOT / "data" / "interim" / "r35" / "placebo_arm"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "run_log.txt"

PAIRS = {"cmb125": (125.0, 1.00)}
SEEDS = [1, 2, 3, 4, 5]
PERM_SEED_BASE = 20261108
TRUNC = geo.TRUNC


def log(msg):
    line = f"{time.strftime('%H:%M:%S')}  {msg}"
    print(line, flush=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def run_block(fam, cfg, val_year, d, pos, Dg, Dz, hg, hz, seed):
    fp = OUT / f"pred__{fam}__{cfg}__s{seed}__{val_year}.csv"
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
    diag_fp = OUT / f"wdiag__{cfg}__s{seed}__{val_year}.csv"
    need_diag = not diag_fp.exists()
    diags = []
    targets = va.site_id.unique()
    min_rows = 10 ** 9

    for k, s in enumerate(targets, 1):
        dg = Dg[pos[s], tr_pos]
        dz = Dz[pos[s], tr_pos]
        keep = (dg <= TRUNC * hg) & (dz <= TRUNC * hz)
        assert keep.sum() > 0, f"empty neighbourhood for site {s} in {cfg}"
        min_rows = min(min_rows, int(keep.sum()))
        w = np.exp(-(dg[keep] / hg) ** 2) * np.exp(-(dz[keep] / hz) ** 2)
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
        dd = pd.DataFrame(diags)
        dd.to_csv(diag_fp, index=False)
        log(f"{cfg} {val_year} retention: median {dd.rows_kept.median():.0f} rows "
            f"({100 * dd.rows_kept.median() / len(tr):.1f}% of {len(tr):,}), "
            f"min {dd.rows_kept.min()}, median ESS sites {dd.ess_sites.median():.0f}")

    assert out["pred"].notna().all(), f"unfilled predictions in {fp.name}"
    out.insert(0, "family", fam)
    out.insert(1, "config", cfg)
    out.insert(2, "seed", seed)
    out.to_csv(fp, index=False)
    log(f"WROTE {fp.name}  ({len(out):,} rows, {time.time() - t0:.0f}s, "
        f"smallest neighbourhood {min_rows} rows)")


def main():
    fams = [a for a in sys.argv[1:] if a in ("enet", "rf", "hgb")]
    if not fams:
        print(__doc__)
        sys.exit(1)

    d, S, pos, Dg = geo.load()
    order = sorted(pos, key=pos.get)
    log(f"=== combined arm: {' '.join(fams)} ===")
    log(f"{len(d):,} rows, {len(order):,} sites, folds {geo.FOLDS}")
    log(f"pairs: {PAIRS}")

    ident = np.arange(len(order))
    perms = {s: np.random.default_rng(PERM_SEED_BASE + s).permutation(len(order))
             for s in SEEDS}
    for s in SEEDS:
        p = perms[s]
        assert sorted(p.tolist()) == ident.tolist(), f"seed {s} is not a bijection"
        assert not np.array_equal(p, ident), f"seed {s} is the identity permutation"
        log(f"seed {s}: {int((p != ident).sum()):,} of {len(order):,} "
            f"sites relabelled")

    for val_year in geo.FOLDS:
        Dz0 = env.thermal_matrix(val_year, order)
        log(f"fold {val_year}: thermal matrix max {Dz0.max():.2f} sd, "
            f"geographic matrix max {Dg.max():.0f} km")
        for seed in SEEDS:
            p = perms[seed]
            Dgp, Dzp = Dg[np.ix_(p, p)], Dz0[np.ix_(p, p)]
            assert Dgp.shape == Dg.shape and Dzp.shape == Dz0.shape
            assert abs(float(Dgp.sum()) - float(Dg.sum())) < 1e-6, \
                "relabelling must permute, not alter, the distances"
            for cfg, (hg, hz) in PAIRS.items():
                for fam in fams:
                    run_block(fam, cfg, val_year, d, pos, Dgp, Dzp, hg, hz, seed)

    log("ALL DONE")


if __name__ == "__main__":
    main()
