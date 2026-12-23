"""Fig. 3: climatic and vegetation gradients in recovery sequences,
lag and net carbon exchange.

  a  pathway shares (stacked bars; colour = drought type,
     hatch = pathway)
  b  median recovery lag (site-cluster bootstrap 95% CI)
  c  mean cumulative drift-corrected NEE anomaly by lag sign
  d  share of Reco-first events switching from sink to source

All four panels share the same x groups: humid, drylands, Forest,
Grassland, Cropland, Savanna-shrubland, Wetland.

Input:  ../Fig3_plotting_data.xlsx
Output: ../figures/main/fig3.png/.tiff/.svg
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from plot_common import (CLASS_COLORS, TYPES, XLSX, _HatchKeyHandler,
                         _HatchKeyPatch, save_fig)

LETTER = dict(loc="left", fontsize=12.5, fontweight="bold")
PATH_HATCH = ["", "..", "//"]
PATH_LABS = ["lag > 0", "lag = 0", "lag < 0"]
STROKE = [pe.withStroke(linewidth=1.4, foreground="0.12")]
GROUPS = ["humid", "drylands", "Forest", "Grassland", "Cropland",
          "Sav-Shrub", "Wetland"]
GLAB = {"humid": "humid", "drylands": "drylands", "Forest": "Forest",
        "Grassland": "Grassland", "Cropland": "Cropland",
        "Sav-Shrub": "Savanna–\nshrubland", "Wetland": "Wetland"}
W = 0.26


def shares_panel(ax, k):
    for xi, g in enumerate(GROUPS):
        for ti, et in enumerate(TYPES):
            row = k[(k["group"] == g) & (k["event_type"] == et)]
            if row.empty:
                continue
            r0 = row.iloc[0]
            shares = np.array([r0["share_lag>0_pct"],
                               r0["share_lag=0_pct"],
                               r0["share_lag<0_pct"]])
            labs = [r0["label_lag>0"], r0["label_lag=0"],
                    r0["label_lag<0"]]
            x = xi + (ti - 1) * W
            bot = 0.0
            order = [shares[2], shares[1], shares[0]]
            labs_o = [labs[2], labs[1], labs[0]]
            hatch_o = [PATH_HATCH[2], PATH_HATCH[1], PATH_HATCH[0]]
            for si2, (sh, li) in enumerate(zip(order, labs_o)):
                ax.bar(x, sh, bottom=bot, width=W * 0.9,
                       color=CLASS_COLORS[et], alpha=0.92, lw=0.4,
                       edgecolor="white", hatch=hatch_o[si2])
                if sh >= 6:
                    ax.text(x, bot + sh / 2, f"{li}", ha="center",
                            va="center", fontsize=7.5, color="white",
                            rotation=90, path_effects=STROKE)
                bot += sh
    ax.add_artist(ax.legend(
        handles=[_HatchKeyPatch(k2) for k2 in ["solid", "dots", "slashes"]],
        labels=PATH_LABS,
        handler_map={_HatchKeyPatch: _HatchKeyHandler()},
        fontsize=7, loc="lower right", bbox_to_anchor=(1.0, 1.005),
        ncol=3, borderaxespad=0, frameon=True, borderpad=0.3,
        labelspacing=0.2, columnspacing=0.6))
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([GLAB[g] for g in GROUPS], fontsize=7.2,
                        rotation=18, ha="right")
    ax.set_xlim(-0.55, len(GROUPS) - 0.45)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Share of events (%)", fontsize=9.5)
    ax.set_title("a", **LETTER)
    ax.legend(handles=[Patch(fc=CLASS_COLORS[et], label=et)
                       for et in TYPES],
              fontsize=7, loc="upper right", bbox_to_anchor=(0.99, 0.99),
              ncol=1, borderaxespad=0, frameon=True, borderpad=0.3,
              labelspacing=0.2, handlelength=1.2)


def lag_panel(ax, k):
    for xi, g in enumerate(GROUPS):
        for ti, et in enumerate(TYPES):
            row = k[(k["group"] == g) & (k["event_type"] == et)]
            if row.empty:
                continue
            r0 = row.iloc[0]
            med, lo, hi = (r0["median_lag_d"], r0["ci95_lo"],
                           r0["ci95_hi"])
            x = xi + (ti - 1) * W
            ax.errorbar(x, med, yerr=[[med - lo], [hi - med]], fmt="o",
                        ms=4.5, color=CLASS_COLORS[et], ecolor="0.35",
                        elinewidth=0.8, capsize=2, mfc=CLASS_COLORS[et],
                        mec="black", mew=0.6)
    ax.axhline(0, color="0.4", lw=0.7, ls="--")
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([GLAB[g] for g in GROUPS], fontsize=7.2,
                        rotation=18, ha="right")
    ax.set_xlim(-0.55, len(GROUPS) - 0.45)
    ax.set_ylim(-1, 10)
    ax.set_ylabel("Median recovery lag (d)", fontsize=9.5)
    ax.set_title("b", **LETTER)
    ax.legend(handles=[Patch(fc=CLASS_COLORS[et], label=et)
                       for et in TYPES],
              fontsize=7, loc="upper left", bbox_to_anchor=(0.01, 0.99),
              ncol=1, borderaxespad=0, frameon=True, borderpad=0.3,
              labelspacing=0.2, handlelength=1.2)


def s2s_panel(ax, m):
    for xi, g in enumerate(GROUPS):
        for ti, et in enumerate(TYPES):
            row = m[(m["group"] == g) & (m["event_type"] == et)]
            if row.empty:
                continue
            r0 = row.iloc[0]
            frac, lo, hi = (r0["sink_to_source_pct"] / 100,
                            r0["ci95_lo"] / 100, r0["ci95_hi"] / 100)
            x = xi + (ti - 1) * W
            ax.bar(x, frac * 100, width=W * 0.9,
                   color=CLASS_COLORS[et], alpha=0.85, lw=0)
            ax.errorbar(x, frac * 100,
                        yerr=[[(frac - lo) * 100], [(hi - frac) * 100]],
                        fmt="none", ecolor="black", elinewidth=0.7,
                        capsize=2)
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([GLAB[g] for g in GROUPS], fontsize=7.2,
                        rotation=18, ha="right")
    ax.set_xlim(-0.55, len(GROUPS) - 0.45)
    ax.set_ylim(0, 50)
    ax.set_ylabel("Reco-first events switching\nfrom sink to source (%)",
                  fontsize=9.5)
    ax.set_title("d", **LETTER)
    ax.legend(handles=[Patch(fc=CLASS_COLORS[et], label=et)
                       for et in TYPES],
              fontsize=7, loc="upper right", bbox_to_anchor=(0.99, 0.99),
              ncol=1, borderaxespad=0, frameon=True, borderpad=0.3,
              labelspacing=0.2, handlelength=1.2)


def mirror_panel(ax, m):
    w2 = 0.26
    series = [(1, "#B2182B", "lag > 0"), (0, "0.55", "lag = 0"),
              (-1, "#2166AC", "lag < 0")]
    for xi, g in enumerate(GROUPS):
        for si, (sign, fc, lab) in enumerate(series):
            row = m[(m["group"] == g) & (m["lag_sign"] == sign)]
            if row.empty:
                continue
            r0 = row.iloc[0]
            mu, lo, hi = (r0["mean_cum_gC_m2"], r0["ci95_lo"],
                          r0["ci95_hi"])
            x = xi + (si - 1) * w2
            ax.bar(x, mu, width=w2 * 0.9, color=fc, alpha=0.75, lw=0)
            ax.errorbar(x, mu, yerr=[[mu - lo], [hi - mu]], fmt="none",
                        ecolor="black", elinewidth=0.7, capsize=2)
    ax.axhline(0, color="0.4", lw=0.7)
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([GLAB[g] for g in GROUPS], fontsize=7.2,
                        rotation=18, ha="right")
    ax.set_xlim(-0.55, len(GROUPS) - 0.45)
    ax.set_ylim(-80, 80)
    ax.set_ylabel("Mean NEE$_{corr}$ anomaly (gC m$^{-2}$)",
                  fontsize=9.5)
    ax.set_title("c", **LETTER)
    ax.legend(handles=[Patch(fc="#B2182B", alpha=0.75, label="lag > 0"),
                       Patch(fc="0.55", alpha=0.75, label="lag = 0"),
                       Patch(fc="#2166AC", alpha=0.75, label="lag < 0")],
              fontsize=7, loc="upper right", bbox_to_anchor=(0.99, 0.99),
              ncol=1, borderaxespad=0, frameon=True, borderpad=0.3,
              labelspacing=0.2, handlelength=1.2)


def main():
    S = pd.read_excel(XLSX[3], sheet_name=None)
    k = S["a_pathway_shares"]
    m = S["c_mirror_means"]

    fig = plt.figure(figsize=(7.2, 6.3))
    gs = fig.add_gridspec(2, 2, left=0.08, right=0.99, top=0.95,
                          bottom=0.09, wspace=0.30, hspace=0.38)
    shares_panel(fig.add_subplot(gs[0, 0]), k)
    lag_panel(fig.add_subplot(gs[0, 1]), S["b_median_lag"])
    mirror_panel(fig.add_subplot(gs[1, 0]), m)
    s2s_panel(fig.add_subplot(gs[1, 1]), S["d_sink_to_source"])
    save_fig(fig, "fig3")


if __name__ == "__main__":
    main()
