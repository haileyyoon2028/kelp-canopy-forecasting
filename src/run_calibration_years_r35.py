#!/usr/bin/env python
"""Calibration years 2014-2019, REVISION 35: the four selected configurations.

DECLARED BEFORE THE FROZEN TEST WAS ANALYSED. Two purposes:
  1. a pre-heatwave out-of-sample replication, which separates "the method does
     not work" from "the 2014-2016 heatwave breaks any method"
  2. the held-out calibration set for split-conformal prediction intervals

Reuses run_frozen_test.py unchanged, overriding only the output directory, so
the fitting logic is identical by construction rather than by inspection.

Usage:  python src/run_calibration_years.py [enet|rf|hgb ...]
"""
from __future__ import annotations
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
import run_frozen_test_r35 as ft

ft.OUT = PROJECT_ROOT / "data" / "interim" / "r35" / "calib_run"
ft.OUT.mkdir(parents=True, exist_ok=True)
ft.LOG = ft.OUT / "run_log.txt"
YEARS = [2014, 2015, 2016, 2017, 2018, 2019]


def main():
    fams = [a for a in sys.argv[1:] if a in ("enet", "rf", "hgb")] \
           or ["enet", "rf", "hgb"]
    d, S, pos, Dg = ft.load_test()
    order = S.site_id.values
    ft.log("=" * 60)
    ft.log(f"CALIBRATION YEARS {YEARS[0]}-{YEARS[-1]}  families: {' '.join(fams)}")
    ft.log(f"{len(d):,} frame rows, {len(S):,} sites")
    for fam in fams:
        for vy in YEARS:
            ft.run_unweighted(fam, vy, d)
    for fam, cfg, hg, hz in ft.WEIGHTED:
        if fam not in fams:
            continue
        for vy in YEARS:
            ft.run_weighted(fam, cfg, vy, hg, hz, d, pos, Dg, order)
    ft.log("ALL DONE")


if __name__ == "__main__":
    main()
