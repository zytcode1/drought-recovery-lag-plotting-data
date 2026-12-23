"""Fig. 2: effects of recovery sequence and lag on post-drought net
carbon exchange.

  a  lag versus cumulative drift-corrected NEE anomaly (event
     scatter, binned medians with site-cluster bootstrap 95% CI,
     cluster-bootstrapped Spearman correlations)
  b  mean cumulative anomaly by lag sign
  c  share of events switching sign of the window-integrated NEE
     between control and event year
  d  carbon-budget anatomy: mean cumulative anomaly of the stress,
     pre-recovery and lag windows, with the lag-window share of the
     three-window total

Input:  ../Fig2_plotting_data.xlsx
Output: ../figures/main/fig2.png/.tiff/.svg
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import plot_common as C  # applies the shared rcParams style
from plot_common import CLASS_COLORS, TYPES, XLSX, save_fig

def main():
    S = pd.read_excel(XLSX[2], sheet_name=None)
    m = S["a_scatter_points"].rename(
        columns={"cum_nee_corr_gC_m2": "cum"})

    fig = plt.figure(figsize=(7.2, 5.83))
    gs = fig.add_gridspec(2, 2, left=0.145, right=0.99, top=0.955,
                          bottom=0.075, hspace=0.336, wspace=0.30,
                          height_ratios=[1.0, 1.0])

    # ---- a: dose-response (scatter + binned medians + Spearman r) ----
    ax = fig.add_subplot(gs[0, 0])
    for yi, et in enumerate(TYPES):
        d = m[m["event_type"] == et]
        ax.scatter(d["lag"], d["cum"], s=6, alpha=0.25,
                   color=CLASS_COLORS[et], lw=0, rasterized=True,
                   label=et)
        bb = S["a_binned_medians"]
        bb = bb[bb["event_type"] == et]
        xs = bb["bin_median_lag_d"].to_numpy()
        ms = bb["median_cum_gC_m2"].to_numpy()
        los = (bb["median_cum_gC_m2"] - bb["ci95_lo"]).to_numpy()
        his = (bb["ci95_hi"] - bb["median_cum_gC_m2"]).to_numpy()
        ax.errorbar(xs, ms, yerr=[los, his], fmt="o-", ms=4, capsize=2.5,
                    lw=1.3, color=CLASS_COLORS[et], ecolor=CLASS_COLORS[et])
        sp = S["a_spearman"].set_index("event_type").loc[et]
        r, lo_, hi_, pv = (sp["spearman_rho"], sp["ci95_lo"],
                           sp["ci95_hi"], sp["p_value"])
        ptxt = ("$\mathit{p}$ < 0.001" if pv < 0.001 else
                ("$\mathit{p}$ < 0.01" if pv < 0.01 else
                 ("$\mathit{p}$ < 0.05" if pv < 0.05
                  else f"$\\mathit{{p}}$ = {pv:.2f}")))
        ax.annotate(f"{et}: $\\rho$ = {r:.2f} [{lo_:.2f},{hi_:.2f}], {ptxt}",
                    (0.03, 0.97 - yi * 0.075), xycoords="axes fraction",
                    va="top", fontsize=9.5, color=CLASS_COLORS[et],
                    bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
    ax.axhline(0, color="0.5", lw=0.7)
    ax.axvline(0, color="0.5", lw=0.5, ls=":")
    ax.set_xlim(-40, 50)
    ax.set_ylim(-100, 100)   # axes clipped to the displayed range
    ax.set_xlabel("Lag (d)", fontsize=9.5)
    ax.set_ylabel("Cumulative NEE$_{corr}$ anomaly (gC m$^{-2}$)", fontsize=9)
    ax.set_title("a", loc="left", fontsize=13, fontweight="bold")
    ax.legend(fontsize=7.5, loc="lower right", borderpad=0.3,
              labelspacing=0.25)

    # ---- b: mirror by lag sign ----
    ax = fig.add_subplot(gs[0, 1])
    w = 0.25
    for si, (sign, lab, fc) in enumerate([(1, "lag>0 (Reco first)",
                                           "#B2182B"),
                                          (0, "lag=0 (synchronous)",
                                           "0.55"),
                                          (-1, "lag<0 (GPP first)",
                                           "#2166AC")]):
        for xi, et in enumerate(TYPES):
            bm = S["b_mirror_means"]
            row = bm[(bm["event_type"] == et) & (bm["lag_sign"] == sign)]
            if row.empty:
                continue
            mu, lo, hi = (row["mean_cum_gC_m2"].iloc[0],
                          row["ci95_lo"].iloc[0],
                          row["ci95_hi"].iloc[0])
            x = xi + (si - 1) * w
            ax.bar(x, mu, width=w * 0.9, color=fc, alpha=0.75, lw=0)
            ax.errorbar(x, mu, yerr=[[mu - lo], [hi - mu]], fmt="none",
                        ecolor="black", elinewidth=0.7, capsize=2)
    ax.axhline(0, color="0.4", lw=0.7)
    ax.set_ylim(-40, 40)
    ax.set_xticks(range(3)); ax.set_xticklabels(TYPES, fontsize=9)
    ax.set_ylabel("Cumulative NEE$_{corr}$ anomaly (gC m$^{-2}$)", fontsize=9)
    ax.set_title("b", loc="left", fontsize=13, fontweight="bold")
    for lab, fc in [("lag>0", "#B2182B"),
                    ("lag=0", "0.55"),
                    ("lag<0", "#2166AC")]:
        ax.plot([], [], "s", color=fc, alpha=0.75, label=lab)
    ax.legend(fontsize=9, loc="upper left", bbox_to_anchor=(0.22, 1.0),
              borderpad=0.3, labelspacing=0.25)

    # ---- c: sink-source transitions by lag sign (direction-aware) ----
    ax = fig.add_subplot(gs[1, 0])
    for si, (sign, lab, fc) in enumerate([(1, "lag>0: sink to source",
                                           "#B2182B"),
                                          (-1, "lag<0: source to sink",
                                           "#2166AC")]):
        for xi, et in enumerate(TYPES):
            tr = "sink_to_source" if sign > 0 else "source_to_sink"
            ct = S["c_sink_source_transitions"]
            row = ct[(ct["event_type"] == et) & (ct["transition"] == tr)]
            if row.empty:
                continue
            frac, lo, hi = (row["share_pct"].iloc[0] / 100,
                            row["ci95_lo"].iloc[0] / 100,
                            row["ci95_hi"].iloc[0] / 100)
            x = xi + (si - 0.5) * w
            ax.bar(x, frac * 100, width=w * 0.9, color=fc, alpha=0.75,
                   lw=0)
            ax.errorbar(x, frac * 100,
                        yerr=[[(frac - lo) * 100], [(hi - frac) * 100]],
                        fmt="none", ecolor="black", elinewidth=0.7,
                        capsize=2)
    ax.set_xticks(range(3)); ax.set_xticklabels(TYPES, fontsize=9)
    ax.set_xlim(-0.6, 2.6)
    ax.set_ylim(0, 50)
    ax.set_ylabel("Share of events (%)", fontsize=9)
    ax.set_title("c", loc="left", fontsize=13, fontweight="bold")
    for lab, fc in [("lag>0: sink to source", "#B2182B"),
                    ("lag<0: source to sink", "#2166AC")]:
        ax.plot([], [], "s", color=fc, alpha=0.75, label=lab)
    ax.legend(fontsize=9, loc="upper left", borderpad=0.3,
              labelspacing=0.25)

    # ---- d: carbon-budget anatomy ----
    ax = fig.add_subplot(gs[1, 1])
    da = S["d_budget_anatomy"]
    bs = da[da["window"] != "Lag-window share of total (median)"
            ].set_index(["event_type", "window"])
    sh_df = da[da["window"] == "Lag-window share of total (median)"
               ].set_index("event_type")
    SEGS = [("Stress window", "Stress window", "0.55"),
            ("Pre-recovery window", "Pre-recovery window", "0.8"),
            ("Lag window", "Lag window", "#B2182B")]
    w2 = 0.22
    for xi, et in enumerate(TYPES):
        for si, (metric, lab, fc) in enumerate(SEGS):
            r = bs.loc[(et, metric)]
            mu, lo, hi = (r["mean_gC_m2_or_share"], r["ci95_lo"],
                          r["ci95_hi"])
            x = xi + (si - 1) * w2
            ax.bar(x, mu, width=w2 * 0.9, color=fc, alpha=0.85, lw=0)
            ax.errorbar(x, mu, yerr=[[mu - lo], [hi - mu]], fmt="none",
                        ecolor="black", elinewidth=0.7, capsize=2)
        share = sh_df.loc[et]
        ax.annotate(f"{share['mean_gC_m2_or_share'] * 100:.0f}%",
                    (xi + w2, -2.0), ha="center", va="center", fontsize=9.5,
                    color="#B2182B")
    ax.axhline(0, color="0.4", lw=0.7, ls="--")
    ax.set_ylim(-10, 10)
    ax.set_yticks([-10, -5, 0, 5, 10])
    ax.set_xlim(-0.6, 2.6)
    ax.set_xticks(range(3)); ax.set_xticklabels(TYPES, fontsize=9)
    ax.set_ylabel("Mean NEE$_{corr}$ anomaly (gC m$^{-2}$)", fontsize=9)
    ax.set_title("d", loc="left", fontsize=13, fontweight="bold")
    for _metric, lab, fc in SEGS:
        ax.plot([], [], "s", color=fc, alpha=0.85, label=lab)
    ax.legend(fontsize=7.5, loc="lower right", borderpad=0.3,
              labelspacing=0.25)

    save_fig(fig, "fig2")


if __name__ == "__main__":
    main()
