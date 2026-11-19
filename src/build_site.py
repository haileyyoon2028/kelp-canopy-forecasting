#!/usr/bin/env python
"""Build the public forecast page from an already-computed forecast table.

Reads the published per-site forecast table and the two saved site-prioritisation
tables, and writes a single self-contained HTML page plus a copy of the data for
download. Nothing here predicts anything: every number on the page comes from a
file produced earlier by src/predict.py.

    python src/build_site.py \
        --published outputs/forecasts/published_2026Q4.csv \
        --out       site

The forecast quarter is read from the --published filename, so the same command
works next quarter without editing.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
from pathlib import Path

import pandas as pd

# Colour bins are the conformal band edges, so colour and interval width agree.
BAND_EDGES  = [0.0, 0.005, 0.02, 0.05, 0.15, 1.0]
BAND_COLORS = ["#e2e2e2", "#f7fcb9", "#d9f0a3", "#78c679", "#238443"]
BAND_TEXT   = ["under 0.5%", "0.5-2%", "2-5%", "5-15%", "over 15%"]
TOP_N       = 50
BASE        = "last quarter's cover"

REQUIRED = ["site_id", "label", "lat", "lon", "is_island", "habitat_m2",
            "last_obs_frac", "last_obs_m2", "forecast", "lo90", "hi90",
            "forecast_m2", "lo90_m2", "hi90_m2", "decline_frac", "decline_m2",
            "decline_rank"]

SHORT_LABEL = {
    "MAINLAND": "Mainland",
    "N. Channel Is. (San Miguel/Santa Rosa/Santa Cruz/Anacapa)": "N. Channel Is.",
}


def prev_quarter(year: int, q: int) -> tuple[int, int]:
    return (year, q - 1) if q > 1 else (year - 1, 4)


def season_change_history(panel: pd.DataFrame, oq: int, fq: int, since: int) -> pd.DataFrame:
    """Observed change in canopy fraction from quarter oq to quarter fq, by year."""
    a = (panel.loc[panel.quarter == oq, ["site_id", "year", "y"]]
              .rename(columns={"y": "y_from"}))
    bq = (panel.loc[panel.quarter == fq, ["site_id", "year", "y"]]
               .rename(columns={"y": "y_to"}))
    if fq < oq:                                  # transition crosses the new year
        bq = bq.assign(year=bq.year - 1)
    m = a.merge(bq, on=["site_id", "year"], how="inner").dropna(subset=["y_from", "y_to"])
    m = m[m.year >= since]
    m["chg"] = m.y_to - m.y_from
    return m.groupby("year").chg.agg(n="size", mean="mean",
                                     share_falling=lambda t: float((t < 0).mean()))


def band_index(v: float) -> int:
    for i in range(len(BAND_EDGES) - 1):
        if v <= BAND_EDGES[i + 1]:
            return i
    return len(BAND_COLORS) - 1


def fmt_frac(v: float) -> str:
    return f"{100 * v:.2f}%" if v >= 0.0001 else ("0%" if v == 0 else "<0.01%")


def fmt_m2(v: float) -> str:
    return f"{v:,.0f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--published", required=True)
    ap.add_argument("--prioritisation", default="outputs/tables/r35/site_prioritisation_r35.csv")
    ap.add_argument("--bounded", default="outputs/tables/r35/site_prioritisation_bounded_r35.csv")
    ap.add_argument("--template", default=None, help="defaults to page_template.html beside this script")
    ap.add_argument("--out", default="site")
    ap.add_argument("--panel", default="data/processed/r35/site_quarter_canopy_r35.csv",
                    help="site-quarter panel, for the historical same-season comparison")
    ap.add_argument("--hist-since", type=int, default=2002,
                    help="first year of the historical comparison window")
    ap.add_argument("--revision", default="35")
    a = ap.parse_args()

    pub_path = Path(a.published)
    m = re.search(r"(\d{4})Q([1-4])", pub_path.name)
    if not m:
        raise SystemExit(f"cannot read a quarter like 2026Q4 from {pub_path.name}")
    fy, fq = int(m.group(1)), int(m.group(2))
    oy, oq = prev_quarter(fy, fq)

    df = pd.read_csv(pub_path)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"published table is missing columns: {missing}")
    if df.site_id.duplicated().any():
        raise SystemExit("published table has duplicate site_id values")
    for c in ("forecast", "lo90", "hi90"):
        if df[c].isna().any():
            raise SystemExit(f"{c} has missing values - refusing to publish a bare number")
    if not ((df.forecast >= df.lo90) & (df.forecast <= df.hi90)).all():
        raise SystemExit("a forecast lies outside its own interval - refusing to publish")

    df = df.sort_values("decline_rank").reset_index(drop=True)
    df["region"] = df.label.map(lambda s: SHORT_LABEL.get(s, s))
    df["band"] = df.forecast.map(band_index)

    # ---- the validated claim, read from the saved tables, never retyped -----
    bounded = pd.read_csv(a.bounded)
    cap     = pd.read_csv(a.prioritisation)
    b50 = bounded[bounded.K == TOP_N].set_index("ranker")
    c50 = cap[(cap.task == "B") & (cap.K == TOP_N)].set_index("ranker")
    for frame, name in ((b50, a.bounded), (c50, a.prioritisation)):
        for r in ("forecast", BASE):
            if r not in frame.index:
                raise SystemExit(f"{name} has no K={TOP_N} row for ranker '{r}'")
    claim = dict(
        found_forecast=fmt_m2(b50.loc["forecast", "median_m2_found"]),
        found_baseline=fmt_m2(b50.loc[BASE, "median_m2_found"]),
        median_capture=f"{100 * c50.loc['forecast', 'median_capture']:.0f}%",
        baseline_capture=f"{100 * c50.loc[BASE, 'median_capture']:.0f}%",
        wins=int(c50.loc["forecast", "beats_baseline_quarters"]),
        quarters=int(c50.loc["forecast", "n_quarters"]),
        worst=f"{c50.loc['forecast', 'min_capture']:.2f}",
    )

    # ---- how this forecast compares with the same transition historically ----
    panel = pd.read_csv(a.panel, usecols=["site_id", "year", "quarter", "y"])
    hist = season_change_history(panel, oq, fq, a.hist_since)
    if len(hist) < 5:
        raise SystemExit(f"only {len(hist)} historical Q{oq}->Q{fq} transitions since "
                         f"{a.hist_since} - too few to quote a comparison")
    f_mean  = float((df.forecast - df.last_obs_frac).mean())
    f_share = float(((df.forecast - df.last_obs_frac) < 0).mean())
    n_years   = len(hist)
    n_steeper = int((hist["mean"] < f_mean).sum())      # years that fell MORE than forecast
    o_mean    = float(hist["mean"].mean())
    fs, os_   = f"{100 * f_share:.0f}%", f"{100 * hist.share_falling.mean():.0f}%"
    span      = f"Q{oq}-to-Q{fq} transitions since {a.hist_since}"
    facts     = (f"Of the {n_years} {span}, {n_steeper} had a steeper average fall in canopy "
                 f"cover than this forecast and {n_years - n_steeper} a gentler one. "
                 f"{fs} of sites are forecast to fall, against {os_} on average historically.")

    # Direction is recomputed every quarter and can flip, so the wording must follow it.
    if n_steeper >= 0.75 * n_years:
        headline = "This forecast is a gentler fall than most comparable quarters on record."
        extra = (f" On average those quarters fell about "
                 f"{o_mean / f_mean:.1f} times further than this forecast does. The model pulls "
                 f"each site toward its own seasonal normal, so it predicts smaller changes "
                 f"than tend to happen.") if f_mean < 0 and o_mean < f_mean else ""
    elif n_steeper <= 0.25 * n_years:
        headline = "This forecast is a steeper fall than most comparable quarters on record."
        extra = (" That is unusual for this model, which normally predicts smaller changes than"
                 " occur, so read the prediction intervals rather than the point values.")
    else:
        headline = "This forecast is close to a typical quarter of its kind."
        extra = ""
    hist_stats = dict(headline=headline, sentence=facts + extra)
    print(f"historical {span}: {n_years} years, {n_steeper} steeper than forecast")
    print(f"  -> {headline}")

    # ---- payload for the map: compact arrays, not objects -------------------
    cols = ["site_id", "region", "lat", "lon", "forecast", "lo90", "hi90",
            "forecast_m2", "lo90_m2", "hi90_m2", "last_obs_frac", "last_obs_m2",
            "habitat_m2", "decline_rank", "band"]
    rows = [[r.site_id, r.region, round(r.lat, 5), round(r.lon, 5),
             round(r.forecast, 6), round(r.lo90, 6), round(r.hi90, 6),
             round(r.forecast_m2), round(r.lo90_m2), round(r.hi90_m2),
             round(r.last_obs_frac, 6), round(r.last_obs_m2), round(r.habitat_m2),
             int(r.decline_rank), int(r.band)]
            for r in df.itertuples()]

    # ---- the priority table, rendered server-side so it needs no JS --------
    trs = []
    for r in df.head(TOP_N).itertuples():
        trs.append(
            "<tr>"
            f"<td class=rank>{r.decline_rank}</td>"
            f"<td class=sid>{r.site_id}</td>"
            f"<td>{r.region}</td>"
            f"<td class=num>{fmt_frac(r.last_obs_frac)}</td>"
            f"<td class=num>{fmt_frac(r.forecast)}</td>"
            f"<td class=num ci>{fmt_frac(r.lo90)} to {fmt_frac(r.hi90)}</td>"
            "</tr>")

    by_region = (df.groupby("region")
                   .agg(sites=("site_id", "size"),
                        declining=("decline_frac", lambda s: int((s > 0).sum())))
                   .sort_values("sites", ascending=False))
    region_rows = "".join(
        f"<tr><td>{i}</td><td class=num>{r.sites}</td><td class=num>{r.declining}</td></tr>"
        for i, r in by_region.iterrows())

    tpl_path = Path(a.template) if a.template else Path(__file__).resolve().parent / "page_template.html"
    html = tpl_path.read_text()

    legend = "".join(
        f'<span class="key"><i style="background:{BAND_COLORS[i]}"></i>{BAND_TEXT[i]}</span>'
        for i in range(len(BAND_COLORS)))

    subs = {
        "__FQ__": f"{fy} Q{fq}",
        "__OQ__": f"{oy} Q{oq}",
        "__GENDATE__": dt.date.today().isoformat(),
        "__REVISION__": a.revision,
        "__NSITES__": f"{len(df):,}",
        "__TOPN__": str(TOP_N),
        "__DATA_COLS__": json.dumps(cols),
        "__DATA_ROWS__": json.dumps(rows, separators=(",", ":")),
        "__BAND_COLORS__": json.dumps(BAND_COLORS),
        "__LEGEND__": legend,
        "__PRIORITY_ROWS__": "".join(trs),
        "__REGION_ROWS__": region_rows,
        "__CSVNAME__": f"forecast_{fy}Q{fq}.csv",
        "__FOUND_FORECAST__": claim["found_forecast"],
        "__FOUND_BASELINE__": claim["found_baseline"],
        "__MEDIAN_CAPTURE__": claim["median_capture"],
        "__BASELINE_CAPTURE__": claim["baseline_capture"],
        "__WINS__": str(claim["wins"]),
        "__QUARTERS__": str(claim["quarters"]),
        "__WORST__": claim["worst"],
        "__HIST_HEADLINE__": hist_stats["headline"],
        "__HIST_SENTENCE__": hist_stats["sentence"],
    }
    for k, v in subs.items():
        html = html.replace(k, v)
    left = re.findall(r"__[A-Z_]+__", html)
    if left:
        raise SystemExit(f"template placeholders not filled: {sorted(set(left))}")

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html)
    shutil.copyfile(pub_path, out / f"forecast_{fy}Q{fq}.csv")

    print(f"forecast quarter : {fy} Q{fq}   (last observed {oy} Q{oq})")
    print(f"sites on the page: {len(df):,}")
    print(f"wrote            : {out/'index.html'}  ({(out/'index.html').stat().st_size/1000:.0f} kB)")
    print(f"wrote            : {out/f'forecast_{fy}Q{fq}.csv'}")
    print(f"claim            : {claim['found_forecast']} m2 vs {claim['found_baseline']} m2, "
          f"{claim['wins']}/{claim['quarters']} quarters, worst {claim['worst']}")


if __name__ == "__main__":
    main()
