"""Shared plotting style, colours and statistics helpers for the
main-text figure reproduction scripts. Everything the four scripts
need beyond numpy / pandas / matplotlib lives here.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "svg.fonttype": "none", "pdf.fonttype": 42,
    "font.size": 9,
    "axes.spines.left": True, "axes.spines.bottom": True,
    "axes.spines.right": True, "axes.spines.top": True,
    "axes.linewidth": 0.5,
    "xtick.direction": "out", "ytick.direction": "out",
    "xtick.major.size": 3.0, "ytick.major.size": 3.0,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "legend.frameon": True, "legend.framealpha": 1.0,
    "legend.facecolor": "white", "legend.edgecolor": "#D9D9D9",
})

ROOT = Path(__file__).resolve().parent.parent
OUT_FIG = ROOT / "figures" / "main"
CLASS_COLORS = {"AD": "#E8830C", "SD": "#1F77B4", "AD+SD": "#2E9E44"}
TYPES = ["AD", "SD", "AD+SD"]
RNG = np.random.default_rng(17)
MIN_SITES = 8

XLSX = {i: ROOT / f"Fig{i}_plotting_data.xlsx" for i in (1, 2, 3, 4)}


def save_fig(fig, name):
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG / f"{name}.png", bbox_inches="tight",
                pad_inches=0.08, dpi=300)
    fig.savefig(OUT_FIG / f"{name}.tiff", bbox_inches="tight",
                pad_inches=0.08, dpi=600)
    fig.savefig(OUT_FIG / f"{name}.svg", bbox_inches="tight",
                pad_inches=0.08)
    print(f"{name} saved -> {OUT_FIG}", flush=True)
    plt.close(fig)


# ---------------------------------------------------------- stats helpers
def boot_frac(x, n_boot=2000, rng=None):
    rng = rng or RNG
    x = np.asarray(x)
    x = x[np.isfinite(x.astype(float))]
    if len(x) < MIN_SITES:
        return np.nan, np.nan, np.nan
    idx = rng.integers(0, len(x), (n_boot, len(x)))
    frac = x.astype(float).mean()
    return frac, *np.percentile(x[idx].mean(axis=1), [2.5, 97.5])


def cluster_med(v, site, n_boot=2000, rng=None):
    """Median with cluster bootstrap CI over sites."""
    rng = rng or RNG
    v = np.asarray(v, float)
    site = np.asarray(site)
    ok = np.isfinite(v)
    v, site = v[ok], site[ok]
    if len(v) < 20:
        return np.nan, np.nan, np.nan, len(v)
    sites = pd.unique(site)
    index_of = {s: np.flatnonzero(site == s) for s in sites}
    boots = []
    for _ in range(n_boot):
        bs = rng.choice(sites, len(sites), replace=True)
        idx = np.concatenate([index_of[s] for s in bs])
        boots.append(np.median(v[idx]))
    return np.median(v), *np.percentile(boots, [2.5, 97.5]), len(v)


def cluster_mean(v, site, n_boot=2000, rng=None):
    rng = rng or RNG
    v = np.asarray(v, float)
    site = np.asarray(site)
    ok = np.isfinite(v)
    v, site = v[ok], site[ok]
    if len(v) < 20:
        return np.nan, np.nan, np.nan, len(v)
    sites = pd.unique(site)
    index_of = {s: np.flatnonzero(site == s) for s in sites}
    boots = []
    for _ in range(n_boot):
        bs = rng.choice(sites, len(sites), replace=True)
        idx = np.concatenate([index_of[s] for s in bs])
        boots.append(np.mean(v[idx]))
    return np.mean(v), *np.percentile(boots, [2.5, 97.5]), len(v)


# -------------------------------------------------- hatch legend (Fig. 3a)
class _HatchKeyPatch(Patch):
    """Dummy handle carrying a pattern tag for _HatchKeyHandler."""
    def __init__(self, kind):
        super().__init__()
        self._kind = kind


class _HatchKeyHandler:
    """Legend handler drawing centred pattern keys for pathway hatches."""
    def legend_artist(self, legend, orig_handle, fontsize, handlebox):
        from matplotlib.patches import Circle, Rectangle
        from matplotlib.lines import Line2D
        kind = orig_handle._kind
        x0, y0 = handlebox.xdescent, handlebox.ydescent
        w, h = handlebox.width, handlebox.height
        base = Rectangle((x0, y0), w, h, facecolor="0.85",
                         edgecolor="0.25", lw=0.5)
        base.set_transform(handlebox.get_transform())
        handlebox.add_artist(base)
        if kind == "dots":
            for fx in (0.32, 0.68):
                c = Circle((x0 + fx * w, y0 + 0.5 * h),
                           radius=0.16 * h, facecolor="0.25",
                           edgecolor="none",
                           transform=handlebox.get_transform())
                handlebox.add_artist(c)
        elif kind == "slashes":
            for fx in (0.18, 0.52):
                ln = Line2D([x0 + fx * w, x0 + (fx + 0.30) * w],
                            [y0 + 0.18 * h, y0 + 0.82 * h],
                            color="0.25", lw=0.9,
                            transform=handlebox.get_transform())
                handlebox.add_artist(ln)
