"""Fig. 4: suppression asymmetry, soil-rewetting modulation and
predictability of the recovery sequences.

  a  Reco-first share of events stratified by suppression-asymmetry
     tercile (rows) and soil-rewetting-rate tercile (columns); each
     cell split into three strips (AD top, SD middle, AD+SD bottom);
     //// marks cells with fewer than 30 events
  b  row-normalised confusion grid of the nine-factor pathway model
     (rows = true pathway, columns = predicted pathway; diagonal
     = recall)
  c  exact-lag regression: out-of-fold observed versus predicted
     lag, scatter plus 15-day binned means

Input:  ../Fig4_plotting_data.xlsx
Output: ../figures/main/fig4.png/.tiff/.svg
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
XLS = BASE.parent / "Fig4_plotting_data.xlsx"
FIG = BASE.parent / "figures" / "main"
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "font.size": 10, "axes.linewidth": 0.5,
    "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.size": 3.0, "ytick.major.size": 3.0,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
    "legend.frameon": False,
})
TC = {"AD": "#E8830C", "SD": "#1F77B4", "AD+SD": "#2E9E44"}
TYPES = ["AD", "SD", "AD+SD"]


def letter(ax, s):
    ax.text(-0.14, 1.04, s, transform=ax.transAxes, fontsize=14,
            fontweight="bold", va="bottom", ha="left")


grid = pd.read_excel(XLS, sheet_name="a_grid").set_index(
    ["asym_tercile", "rewet_tercile", "drought_type"])

fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.9))

# ================= a: stratification grid
ax = axes[0]
cmap = mpl.colormaps["Blues"]
norm = mpl.colors.Normalize(30, 80)
gap = 0.05
strip_h = (1 - 2 * gap) / 3
for i in range(3):          # 0 bottom = Reco deeper, 2 top = GPP deeper
    for j in range(3):      # 0 left = slowest rewetting
        for k, t in enumerate(TYPES):
            r = grid.loc[(i, j, t)]
            yb = i + gap + (2 - k) * strip_h
            if r["n_events"] >= 30:
                v = r["reco_first_share_pct"]
                ax.add_patch(mpl.patches.Rectangle(
                    (j + gap, yb), 1 - 2 * gap, strip_h,
                    facecolor=cmap(norm(v)), edgecolor="none"))
                ax.text(j + 0.5, yb + strip_h / 2, f"{v:.0f}",
                        ha="center", va="center", fontsize=10,
                        color="black")
            else:
                ax.add_patch(mpl.patches.Rectangle(
                    (j + gap, yb), 1 - 2 * gap, strip_h,
                    facecolor="0.93", edgecolor="none"))
                ax.text(j + 0.5, yb + strip_h / 2, "////",
                        ha="center", va="center", fontsize=6.5,
                        color="0.6")
ax.set_xlim(0, 3)
ax.set_ylim(0, 3)
ax.set_xticks(np.arange(3) + 0.5)
ax.set_xticklabels(["slowest", "intermediate", "fastest"], fontsize=9)
ax.set_yticks(np.arange(3) + 0.5)
ax.set_yticklabels(["Reco deeper", "comparable", "GPP deeper"],
                   fontsize=9)
ax.set_xlabel("Rewetting-rate tercile")
ax.set_ylabel("Suppression asymmetry tercile")
ax.tick_params(length=0)
letter(ax, "a")

# ================= b: confusion grid
ax = axes[1]
greens = mpl.colormaps["Greens"]
reds = mpl.colormaps["Reds"]
norm2 = mpl.colors.Normalize(0, 0.7)
cm_files = {t: pd.read_excel(
    XLS, sheet_name=f"b_confusion_{t}"
    )[["pred_<0", "pred_=0", "pred_>0"]].to_numpy() for t in TYPES}
for i in range(3):          # true class row (0 top = GPP-first)
    for j in range(3):      # predicted col
        for k, t in enumerate(TYPES):
            v = cm_files[t][i, j]
            yb = (2 - i) + gap + (2 - k) * strip_h
            face = (greens if i == j else reds)(norm2(v))
            ax.add_patch(mpl.patches.Rectangle(
                (j + gap, yb), 1 - 2 * gap, strip_h,
                facecolor=face, edgecolor="none"))
            ax.text(j + 0.5, yb + strip_h / 2, f"{v:.2f}",
                    ha="center", va="center", fontsize=10,
                    color="black")
ax.set_xlim(0, 3)
ax.set_ylim(0, 3)
ax.set_xticks(np.arange(3) + 0.5)
ax.set_xticklabels(["<0", "=0", ">0"], fontsize=9)
ax.set_yticks(np.arange(3) + 0.5)
ax.set_yticklabels([">0", "=0", "<0"], fontsize=9)
ax.set_xlabel("Predicted lag class")
ax.set_ylabel("True lag class")
ax.tick_params(length=0)
letter(ax, "b")

# ================= c: regression scatter
ax = axes[2]
rng = np.random.default_rng(7)
for t in TYPES:
    o = pd.read_excel(XLS, sheet_name=f"c_oof_predictions_{t}")
    sub = o.iloc[rng.choice(len(o), min(700, len(o)), replace=False)]
    ax.scatter(sub.y, sub.pred, s=5, alpha=0.16, color=TC[t],
               linewidths=0)
    bins = np.arange(-90, 91, 15)
    bc = pd.cut(o.y, bins, include_lowest=True, duplicates="drop")
    gm = o.groupby(bc, observed=True).agg(x=("y", "median"),
                                          m=("pred", "mean"))
    ax.plot(gm.x, gm.m, "o-", ms=4, lw=1.6, color=TC[t], label=t, zorder=5)
lims = [-90, 90]
ax.plot(lims, lims, ls="--", lw=0.8, c="0.3")
ax.text(60, 66, "1:1 line", fontsize=8, rotation=45, color="0.35",
        ha="center", va="center")
ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_xticks([-90, -45, 0, 45, 90])
ax.set_yticks([-90, -45, 0, 45, 90])
ax.set_xlabel("Observed lag (d)")
ax.set_ylabel("Predicted lag (d)")
ax.text(-86, 62, "R$^2$ ≤ 0.013\nmean absolute error 10.5–12.3 d",
        fontsize=8.5, va="top", color="0.25")
ax.legend(fontsize=8.5, loc="lower right", markerscale=0.8)
letter(ax, "c")

for a in axes:
    a.set_box_aspect(1)
fig.tight_layout()
fig.savefig(FIG / "fig4.png", dpi=300, bbox_inches="tight")
fig.savefig(FIG / "fig4.tiff", dpi=600, bbox_inches="tight")
fig.savefig(FIG / "fig4.svg", bbox_inches="tight")
plt.close(fig)
print("fig4 saved to", FIG)
