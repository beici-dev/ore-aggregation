"""Figure for the I6 minimum-channelization pilot scan.

All values are read from results/pilot_i6_summary.csv. The plot is exploratory:
it summarizes an uncalibrated 1-D plug-flow transport scan, not natural data.
"""
from __future__ import annotations

import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scienceplots

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)
plt.style.use(["science", "no-latex"])
plt.rcParams.update({
    "font.size": 7.4,
    "axes.titlesize": 8.4,
    "axes.labelsize": 7.4,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.4,
})

s = pd.read_csv(RES / "pilot_i6_summary.csv")
T2D_MIN = 15958592758.921165
T2D_MAX = 319171855178.42334
COLORS = {2.0: "#0F4D92", 2.5: "#1F7A7A", 3.0: "#973F4E"}
MARKERS = {2.0: "o", 2.5: "s", 3.0: "^"}
ALPHAS = [2.26e-4, 0.0705, 0.3, 1.0]
ALPHA_LABELS = ["$2.26\\times10^{-4}$", "0.0705", "0.3", "1.0"]


def grouped(metric: str) -> pd.DataFrame:
    rows = []
    for df in sorted(s["Df"].unique()):
        for alpha in ALPHAS:
            sub = s[(s["Df"] == df) & np.isclose(s["alpha"], alpha)][metric]
            rows.append({
                "Df": df, "alpha": alpha, "median": float(sub.median()),
                "lo": float(sub.min()), "hi": float(sub.max()),
            })
    return pd.DataFrame(rows)


def draw_metric(ax, metric: str, logy: bool = False):
    g = grouped(metric)
    for df in sorted(g["Df"].unique()):
        sub = g[g["Df"] == df].sort_values("alpha")
        y = sub["median"].to_numpy()
        lo = sub["lo"].to_numpy()
        hi = sub["hi"].to_numpy()
        ax.errorbar(sub["alpha"], y, yerr=[y - lo, hi - y],
                    color=COLORS[df], marker=MARKERS[df], ms=3.4, lw=1.0,
                    capsize=1.6, elinewidth=0.8, label=f"$D_f$ = {df:g}")
    ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xticks(ALPHAS)
    ax.set_xticklabels(ALPHA_LABELS)
    ax.minorticks_off()
    ax.set_xlabel("attachment efficiency $\\alpha$")
    ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
    ax.set_axisbelow(True)


fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.5), constrained_layout=False)
fig.subplots_adjust(left=0.075, right=0.985, top=0.965, bottom=0.115,
                    wspace=0.28, hspace=0.34)

# (a) maximum downstream-half yield
ax = axes[0, 0]
draw_metric(ax, "max_yield")
ax.set_ylim(0.0, 0.70)
ax.axhline(0.10, color="#6B7280", ls=(0, (4, 3)), lw=0.8)
ax.text(2.05e-4, 0.115, "target = 0.10", fontsize=6.1, color="#4B5563")
ax.set_ylabel("maximum downstream-half yield")
ax.set_title("(a) Yield capacity across parameter grid", loc="left")
ax.legend(frameon=False, loc="upper left", handlelength=1.8)

# (b) optimal effective transit time vs 2-D Darcy range
ax = axes[0, 1]
draw_metric(ax, "best_T_eff_s", logy=True)
ax.axhspan(T2D_MIN, T2D_MAX, color="#E5E7EB", zorder=0)
ax.text(2.0e-4, 4.5e10, "Phase 6 2-D Darcy\nresidence-time range",
        fontsize=6.0, color="#374151", va="center")
ax.set_ylim(2e2, 1.2e12)
ax.set_ylabel("optimal $T_{\\mathrm{eff}}$ (s)")
ax.set_title("(b) Residence-time gap", loc="left")

# (c) minimum fast-flow fraction for target yield 0.10
ax = axes[1, 0]
draw_metric(ax, "f_min_target_0.10")
ax.set_ylim(0.12, 0.37)
ax.set_ylabel("minimum fast-flow fraction")
ax.set_title("(c) Fast-flow fraction for yield 0.10", loc="left")

# (d) acceleration relative to fastest 2-D Darcy transit time
ax = axes[1, 1]
draw_metric(ax, "accel_min_at_peak", logy=True)
ax.axhline(1.0, color="#6B7280", ls=(0, (4, 3)), lw=0.8)
ax.text(2.05e-4, 1.35, "no acceleration", fontsize=6.1, color="#4B5563")
ax.set_ylim(0.7, 2e9)
ax.set_ylabel("required acceleration factor")
ax.set_title("(d) Acceleration relative to fastest 2-D transit", loc="left")

fig.text(0.075, 0.022,
         "Exploratory pilot (108 parameter combinations, uncalibrated 1-D plug-flow model); "
         "points are medians and bars span C$_0$ and H at each ($\\alpha$, $D_f$).",
         fontsize=5.9, color="#4B5563", ha="left")

fig.savefig(FIG / "pilot_i6_summary.png", dpi=300)
fig.savefig(FIG / "pilot_i6_summary.pdf")
plt.close(fig)
print("wrote", FIG / "pilot_i6_summary.png")
