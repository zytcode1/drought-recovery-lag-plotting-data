"""Fig. 1: study sites, example recovery sequences and the global
distribution of recovery lag.

  a      site map (humid / drylands, example events marked by stars)
  b-d    drift-corrected GPP and Reco trajectories of three example
         events (Reco-first / synchronous / GPP-first)
  e-g    lag histograms per drought type, with median lag (site-cluster
         bootstrap 95% CI) and pathway-share pies

Input:  ../Fig1_plotting_data.xlsx (sheets a_site_map,
        bcd_example_trajectories, bcd_recovery_days, efg_lag_values)
Output: ../figures/main/fig1.png/.tiff/.svg
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import to_rgba

from plot_common import CLASS_COLORS, TYPES, XLSX, cluster_med

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "font.size": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.5, "svg.fonttype": "none",
})

OUT = Path(__file__).resolve().parent.parent / "figures" / "main"

EXAMPLES = [("US-xJR_20220501", "Reco first"),
            ("US-MOz_20060813", "synchronous"),
            ("CZ-KrP_20190720", "GPP first")]

# per-type broken-axis cuts (lower segment max, upper segment min)
CUTS = {"AD": (200, 600), "SD": (40, 80), "AD+SD": (75, 125)}
BINS1 = np.arange(-92.5, 94, 1)

# panel geometry (figure fractions)
FIG_W, FIG_H = 7.2, 6.4
MAP_RECT = [0.160, 0.700, 0.680, 0.260]          # centred map
ROW2_Y0, ROW2_Y1 = 0.065, 0.615
COL_L = [0.065, 0.460]
COL_R = [0.560, 0.955]                          # histograms
GAP = 0.06
PANEL_H = (ROW2_Y1 - ROW2_Y0 - 2 * GAP) / 3
LABEL_ALIGN_Y = {"AD": 200, "SD": 30, "AD+SD": 55}


def _fmt_signed_int(v):
    """Format integer without leading '+' for positive values."""
    return f"{int(v):d}"


def draw_map(ax):
    import cartopy.io.shapereader as shpreader
    import geopandas as gpd
    land = gpd.read_file(shpreader.natural_earth(
        resolution="110m", category="physical", name="land"))
    land.plot(ax=ax, color="#EFEFEF", edgecolor="#CCCCCC", linewidth=0.2,
              zorder=0)
    ll = pd.read_excel(XLSX[1], sheet_name="a_site_map")
    from matplotlib.lines import Line2D
    handles, labels = [], []
    for cls, c, lab in [("humid", "#1F77B4", "humid"),
                        ("drylands", "#B2182B", "drylands")]:
        d = ll[ll["ai_class2"] == cls]
        ax.scatter(d["location_long"], d["location_lat"], s=5, color=c,
                   alpha=0.6, lw=0, rasterized=True,
                   label=f"{lab} ({len(d)})", zorder=3)
    hs, ls_ = ax.get_legend_handles_labels()
    handles += hs
    labels += ls_
    for uid, lab in EXAMPLES:
        sid = uid.split("_")[0]
        srow = ll[ll["site_id"] == sid]
        if srow.empty:
            continue
        srow = srow.iloc[0]
        sc = "#B2182B" if srow["ai_class2"] == "drylands" else "#1F77B4"
        ax.scatter([srow["location_long"]], [srow["location_lat"]],
                   marker="*", s=130, color=sc, edgecolor="white",
                   linewidth=0.6, zorder=6)
        handles.append(Line2D([], [], marker="*", color=sc,
                              markeredgecolor="white", markeredgewidth=0.5,
                              markersize=7, lw=0))
        labels.append(sid)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    ax.set_xlabel("longitude", fontsize=9)
    ax.set_ylabel("latitude", fontsize=9)
    ax.set_title("a", loc="left", fontsize=13, fontweight="bold")
    ax.legend(handles, labels, fontsize=6.5, loc="lower left",
              borderpad=0.35, labelspacing=0.3, markerscale=1.2)


TRAJ = pd.read_excel(XLSX[1], sheet_name="bcd_example_trajectories")
RECD = pd.read_excel(
    XLSX[1], sheet_name="bcd_recovery_days").set_index("event_uid")


def load_traj(uid):
    tr = TRAJ[TRAJ["event_uid"] == uid]
    ar = RECD.loc[uid]
    return (tr["t_rel"].to_numpy(), tr["gpp_z"].to_numpy(),
            tr["reco_z"].to_numpy(), int(ar["reco_recovery_day"]),
            int(ar["gpp_recovery_day"]))


def draw_example(ax, uid, lab, letter, first=False, last=False):
    t, g, r, rec_d, gpp_d = load_traj(uid)
    ax.axvspan(t[0], 0, color="0.9", lw=0, zorder=0)
    if rec_d != gpp_d:
        ax.axvspan(min(rec_d, gpp_d), max(rec_d, gpp_d), color="#FDB863",
                   alpha=0.45, lw=0, zorder=0)
    ax.plot(t, g, color="#2E9E44", lw=1.0, label="GPP" if first else None)
    ax.plot(t, r, color="#B2182B", lw=1.0, label="Reco" if first else None)
    ax.axhline(0, color="0.4", lw=0.6)
    ax.axvline(rec_d, color="#B2182B", lw=0.8, ls="--")
    ax.axvline(gpp_d, color="#2E9E44", lw=0.8, ls="--")
    ax.set_xlim(0, max(rec_d, gpp_d) + 5)
    ymax = np.nanpercentile(np.abs(np.concatenate([g, r])), 99) * 1.15
    ax.set_ylim(-max(ymax, 1.5), max(ymax, 1.5))
    if uid == "US-xJR_20220501":
        ax.set_ylim(-6, 6)
    if uid == "CZ-KrP_20190720":
        ax.set_yticks([-3, 0, 3])
    if rec_d != gpp_d:
        mid = (rec_d + gpp_d) / 2
        y0, y1 = ax.get_ylim()
        ax.annotate("lag window", xy=(mid, y0 + (y1 - y0) * 0.30),
                    xytext=(mid, y0 + (y1 - y0) * 0.80), fontsize=7,
                    ha="center", va="center", color="#8A4B00",
                    fontweight="bold",
                    bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.8),
                    arrowprops=dict(arrowstyle="->", color="#8A4B00",
                                    lw=0.9))
    lag = gpp_d - rec_d
    ax.set_ylabel("$z_{corr}$", fontsize=9)
    ax.text(0.015, 0.96, f"{uid}  ({lab}, lag {_fmt_signed_int(lag)} d)",
            transform=ax.transAxes, fontsize=7, fontweight="bold",
            va="top", ha="left",
            bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.5))
    ax.tick_params(labelsize=7)
    # hide the tick label at 0 on the x axis
    xt = ax.get_xticks()
    ax.set_xticks(xt)
    ax.set_xticklabels(["" if np.isclose(x, 0) else f"{x:g}" for x in xt])
    ax.set_title(letter, loc="left", fontsize=13, fontweight="bold")
    if last:
        ax.set_xlabel("Days since event end", fontsize=9)


def draw_histogram(fig, x0, y0, w, h, k, et, letter):
    d = k[k["event_type"] == et]
    lag = d["lag"].to_numpy()
    med, lo, hi, nn = cluster_med(lag, d["site_id"].to_numpy())
    pos = (lag > 0).mean() * 100
    zer = (lag == 0).mean() * 100
    neg = (lag < 0).mean() * 100
    ymax = max(np.histogram(lag, bins=BINS1)[0]) * 1.10
    cut_lo, cut_hi = CUTS[et]

    # narrow seam between the two broken-axis segments
    seam = 0.006
    h_bot = (h - seam) * cut_lo / (ymax - cut_hi + cut_lo)
    h_top = h - seam - h_bot
    axb = fig.add_axes([x0, y0, w, h_bot])
    axt = fig.add_axes([x0, y0 + h_bot + seam, w, h_top])
    for ax, yl in [(axb, (0, cut_lo)), (axt, (cut_hi, ymax))]:
        for sel, col, alpha in [(lag < 0, CLASS_COLORS[et], 0.30),
                                (lag == 0, "0.55", 0.9),
                                (lag > 0, CLASS_COLORS[et], 0.8)]:
            ax.hist(lag[sel], bins=BINS1, color=col, alpha=alpha, lw=0)
        ax.axvline(med, color=CLASS_COLORS[et], lw=0.8, ls="--")
        ax.set_xlim(-94, 94)
        ax.set_ylim(*yl)
        ax.tick_params(labelsize=7)
        ax.spines["top"].set_visible(ax is axt)
        ax.spines["bottom"].set_visible(ax is axb)
        if ax is axt:
            ax.set_xticks([])
            # drop the first y tick of the upper segment
            yt = list(ax.get_yticks())
            if len(yt) > 1:
                yt = yt[1:]
            if et == "SD" and 90 in yt:
                yt.remove(90)
            if et == "AD+SD" and 150 in yt:
                yt.remove(150)
            ax.set_yticks(yt)
        else:
            # lower segment: keep only ticks within [0, cut_lo]
            yt = [y for y in ax.get_yticks() if y <= cut_lo and y >= 0]
            ax.set_yticks(yt)
    y_target = LABEL_ALIGN_Y[et]
    if y_target <= cut_lo:
        # label position inside the lower segment
        yy_axes = axb.transData.transform((0, y_target))[1]
        yy_axes = axb.transAxes.inverted().transform((0, yy_axes))[1]
    else:
        # label position inside the upper segment: convert its axes
        # fraction into the lower segment's coordinate system
        yy_axes = axt.transData.transform((0, y_target))[1]
        yy_axes = axt.transAxes.inverted().transform((0, yy_axes))[1]
        yy_axes = (h_bot + seam) / h_bot + yy_axes * h_top / h_bot

    # break marks + seam connectors (figure coords)
    kw = dict(marker=[(-1, -0.5), (1, 0.5)], markersize=7,
              linestyle="none", color="0.25", mec="0.25", mew=1.0,
              clip_on=False)
    axt.plot([1], [0], transform=axt.transAxes, **kw)
    axb.plot([1], [1], transform=axb.transAxes, **kw)
    for yy in (y0 + h_bot + seam, y0 + h_bot):
        fig.add_artist(mpl.lines.Line2D([x0, x0 + w], [yy, yy],
                                        transform=fig.transFigure,
                                        color="0.55", lw=0.5, zorder=20))
    axt.text(0.015, 0.90,
             f"{et}  |  median lag {_fmt_signed_int(med)} d "
             f"[{_fmt_signed_int(lo)},{_fmt_signed_int(hi)}]",
             transform=axt.transAxes, fontsize=7, va="top",
             fontweight="bold", color=CLASS_COLORS[et],
             bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.5))
    # fixed-size pie, top-right of the bottom segment
    pw = 0.085
    ph = pw * FIG_W / FIG_H
    pie = fig.add_axes([x0 + w - pw - 0.006, y0 + h_bot - ph + 0.022,
                        pw, ph])
    pie.set_zorder(30)
    shares = [pos, zer, neg]
    # standard per-value rounding (may not sum to exactly 100)
    nums = [int(np.floor(v + 0.5)) for v in shares]
    cols = [to_rgba(CLASS_COLORS[et], 0.8), "0.75",
            to_rgba(CLASS_COLORS[et], 0.3)]
    pie.pie(shares, colors=cols, startangle=90, counterclock=False,
            wedgeprops=dict(lw=0.3, edgecolor="white"))
    acc = 0.0
    for vv, nn in zip(shares, nums):
        mid = np.deg2rad(90 - 3.6 * (acc + vv / 2))
        pie.text(0.60 * np.cos(mid), 0.60 * np.sin(mid), f"{nn}%",
                 ha="center", va="center", fontsize=7.5, color="white",
                 fontweight="bold")
        acc += vv
    axt.set_title(letter, loc="left", fontsize=13, fontweight="bold")
    events_y_pos = {"AD": 0.549, "SD": 0.340, "AD+SD": 0.141}
    fig.text(0.502, events_y_pos[et], "Event number",
             rotation=90, ha="center", va="center", fontsize=8.5)
    return axb


def main():
    k = pd.read_excel(XLSX[1], sheet_name="efg_lag_values")
    fig = plt.figure(figsize=(FIG_W, FIG_H))

    # a: map (row 1, centred)
    draw_map(fig.add_axes(MAP_RECT))

    # b-d: example trajectories (row 2, left column)
    for pi, (uid, lab) in enumerate(EXAMPLES):
        y0 = ROW2_Y1 - (pi + 1) * PANEL_H - pi * GAP
        ax = fig.add_axes([COL_L[0], y0, COL_L[1] - COL_L[0], PANEL_H])
        draw_example(ax, uid, lab, "bcd"[pi],
                     first=(pi == 0), last=(pi == 2))
    fig.axes[1].legend(fontsize=6.5, loc="upper right", borderpad=0.25,
                       labelspacing=0.25)

    # e-g: lag histograms (row 2, right column)
    for pi, et in enumerate(TYPES):
        y0 = ROW2_Y1 - (pi + 1) * PANEL_H - pi * GAP
        axb = draw_histogram(fig, COL_R[0], y0, COL_R[1] - COL_R[0],
                             PANEL_H, k, et, "efg"[pi])
        if pi == 2:
            axb.set_xlabel("Lag (d)", fontsize=9)

    fig.savefig(OUT / "fig1.png", dpi=300)
    fig.savefig(OUT / "fig1.tiff", dpi=600)
    fig.savefig(OUT / "fig1.svg")
    print("fig1.png/.tiff/.svg saved ->", OUT, flush=True)
    plt.close(fig)


if __name__ == "__main__":
    main()
