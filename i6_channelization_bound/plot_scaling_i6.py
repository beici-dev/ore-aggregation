"""Dimensionless collapse figure for the I6 minimum-channelization pilot."""
from __future__ import annotations

import json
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
    "legend.fontsize": 6.2,
})

m = pd.read_csv(RES / "pilot_i6_scaling_refined.csv")
fits = json.loads((RES / "pilot_i6_scaling_fits.json").read_text(encoding="utf-8"))
COLORS = {2.0: "#0F4D92", 2.5: "#1F7A7A", 3.0: "#973F4E"}
MARKERS = {2.0: "o", 2.5: "s", 3.0: "^"}
DFS = [2.0, 2.5, 3.0]

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.7), constrained_layout=False)
fig.subplots_adjust(left=0.08, right=0.985, top=0.965, bottom=0.12,
                    wspace=0.30, hspace=0.36)


def scatter_series(ax, ycol, logx=True, logy=False):
    for df in DFS:
        sub = m[m["Df"] == df]
        ax.scatter(sub["Pi_H"], sub[ycol], s=8.0, color=COLORS[df],
                   marker=MARKERS[df], alpha=0.85, linewidths=0, zorder=3,
                   label=f"$D_f$ = {df:g}")
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel("$\\Pi_H = H / (v_0 t_B)$")
    ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
    ax.set_axisbelow(True)


# (a) tau_opt master collapse
ax = axes[0, 0]
scatter_series(ax, "tau_opt", logy=True)
xg = np.logspace(np.log10(m["Pi_H"].min()) - 0.15,
                 np.log10(m["Pi_H"].max()) + 0.15, 200)
for df in DFS:
    coef = fits["per_Df"][f"{df:g}"]["quad_logtau"]["coeff_descending"]
    ax.plot(xg, np.exp(np.polyval(coef, np.log(xg))), color=COLORS[df], lw=1.1,
            zorder=2)
ax.set_ylabel("$\\tau_{\\mathrm{opt}} = t_{\\mathrm{opt}} / t_B$")
ax.set_title("(a) Optimal-time master curves", loc="left")
ax.legend(frameon=False, loc="upper left", handletextpad=0.4, borderaxespad=0.2)
ax.text(0.98, 0.04, "quadratic fits: $R^2$ = 0.996 / 0.997 / 0.999",
        transform=ax.transAxes, ha="right", fontsize=5.9, color="#374151")

# (b) Y_max master curves
ax = axes[0, 1]
scatter_series(ax, "y_max_ref", logy=False)
for df in DFS:
    coef = fits["per_Df"][f"{df:g}"]["cubic_logY"]["coeff_descending"]
    ax.plot(xg, np.exp(np.polyval(coef, np.log(xg))), color=COLORS[df], lw=1.1,
            zorder=2)
ax.set_ylim(0.27, 0.72)
ax.set_ylabel("peak downstream-half yield $Y_{\\max}$")
ax.set_title("(b) Peak-yield master curves", loc="left")
ax.text(0.98, 0.04, "cubic fits: $R^2$ = 0.980 / 0.993 / 0.992",
        transform=ax.transAxes, ha="right", fontsize=5.9, color="#374151")

# (c) effective power-law exponent vs Brownian-only scaling
ax = axes[1, 0]
obs_e = [fits["per_Df"][f"{df:g}"]["power_tau"]["e"] for df in DFS]
df_line = np.linspace(1.95, 3.05, 100)
ax.plot(df_line, 3.0 / (df_line + 2.0), color="#6B7280", ls=(0, (4, 3)),
        lw=1.0, label="Brownian-only $3/(D_f+2)$")
ax.plot(DFS, obs_e, color="#1F2937", marker="o", ms=3.6, lw=1.0,
        label="fitted power law")
for df, e in zip(DFS, obs_e):
    offset = (-14, -10) if df == 3.0 else (4, -9)
    ha = "right" if df == 3.0 else "left"
    ax.annotate(f"{e:.3f}", (df, e), textcoords="offset points",
                xytext=offset, fontsize=6.0, color="#1F2937", ha=ha)
ax.set_xlim(1.93, 3.07)
ax.set_ylim(0.50, 0.79)
ax.set_xticks(DFS)
ax.set_xlabel("fractal dimension $D_f$")
ax.set_ylabel("power-law exponent $e$ in $\\tau_{\\mathrm{opt}} \\propto \\Pi_H^e$")
ax.set_title("(c) Effective exponent vs simple theory", loc="left")
ax.legend(frameon=False, loc="upper right")
ax.grid(True, color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)

# (d) observed vs fitted tau parity
ax = axes[1, 1]
for df in DFS:
    sub = m[m["Df"] == df]
    coef = fits["per_Df"][f"{df:g}"]["quad_logtau"]["coeff_descending"]
    pred = np.exp(np.polyval(coef, sub["logPiH"].to_numpy()))
    ax.scatter(pred, sub["tau_opt"], s=8.0, color=COLORS[df],
               marker=MARKERS[df], alpha=0.85, linewidths=0, zorder=3)
lims = [40, 2.2e6]
ax.plot(lims, lims, color="#111827", lw=0.8, zorder=1)
for factor in [1.65, 1.0 / 1.65]:
    ax.plot(lims, [v * factor for v in lims], color="#6B7280",
            ls=(0, (3, 3)), lw=0.7, zorder=1)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(lims)
ax.set_ylim(lims)
ax.set_xlabel("master-curve prediction $\\tau_{\\mathrm{opt}}$")
ax.set_ylabel("interpolated $\\tau_{\\mathrm{opt}}$")
ax.set_title("(d) Collapse parity (dashed: $\\times 1.65$)", loc="left")
ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)
ax.text(0.04, 0.93, "max factor error: 1.60 / 1.44 / 1.34",
        transform=ax.transAxes, fontsize=5.9, color="#374151")

fig.text(0.08, 0.022,
         "Exploratory 108-combination scan; peaks from local log-parabolic interpolation; "
         "uncalibrated 1-D plug-flow model (not natural calibration).",
         fontsize=5.9, color="#4B5563", ha="left")

fig.savefig(FIG / "i6_dimensionless_collapse.png", dpi=300)
fig.savefig(FIG / "i6_dimensionless_collapse.pdf")
plt.close(fig)
print("wrote", FIG / "i6_dimensionless_collapse.png")
