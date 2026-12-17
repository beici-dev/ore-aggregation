"""Phase 5 pulsed-flow (fault-valve proxy) figure."""
from __future__ import annotations

import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
import scienceplots

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
plt.style.use(["science", "no-latex"])
COLORS = ["#0F4D92", "#1F7A7A", "#973F4E", "#A26E12", "#4F7A4E", "#6A56A3"]
plt.rcParams.update({"font.size": 7.5, "axes.titlesize": 8.5, "axes.labelsize": 7.5})

grid = pd.read_csv(RES / "phase5_valve_grid.csv")
alpha_df = pd.read_csv(RES / "phase5_alpha_sensitivity.csv")
summary = pd.read_json(RES / "phase5_summary.json", typ="series")
steady_yield = float(summary["steady"]["downstream_half_yield"])
steady_ret = float(summary["steady"]["retained_fraction"])
steady_share = float(summary["steady"]["downstream_half_fraction_of_deposit"])

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)
duty_styles = {0.25: ("o", COLORS[0]), 0.5: ("s", COLORS[1]), 0.75: ("^", COLORS[2])}

ax = axes[0, 0]
for duty, (marker, color) in duty_styles.items():
    s = grid[grid.duty == duty].sort_values("period_ratio_P_over_T")
    ax.plot(s.period_ratio_P_over_T, s.downstream_half_yield, marker=marker, ms=3.5,
            lw=1.2, color=color, label=f"duty f = {duty:g}")
ax.axhline(steady_yield, color="0.35", ls="--", lw=0.9, label="steady plug flow")
ax.set_xscale("log")
ax.set_xticks([0.125, 0.25, 0.5, 1, 2, 4, 8])
ax.set_xticklabels(["0.125", "0.25", "0.5", "1", "2", "4", "8"])
ax.set_xlabel("period / mean transit time, $P/T$")
ax.set_ylabel("downstream-half yield")
ax.set_title("(a) Downstream focusing vs valve period", fontsize=8.5)
ax.xaxis.set_minor_formatter(NullFormatter())
ax.legend(fontsize=5.5, frameon=False, loc="best")
ax.grid(True, which="both", alpha=0.22)

ax = axes[0, 1]
for duty, (marker, color) in duty_styles.items():
    s = grid[grid.duty == duty].sort_values("period_ratio_P_over_T")
    ax.plot(s.period_ratio_P_over_T, s.retained_fraction, marker=marker, ms=3.5,
            lw=1.2, color=color, label=f"f = {duty:g}")
ax.axhline(steady_ret, color="0.35", ls="--", lw=0.9, label="steady")
ax.set_xscale("log")
ax.set_xticks([0.125, 0.25, 0.5, 1, 2, 4, 8])
ax.set_xticklabels(["0.125", "0.25", "0.5", "1", "2", "4", "8"])
ax.set_xlabel("period / mean transit time, $P/T$")
ax.set_ylabel("total retained fraction")
ax.set_title("(b) Retention loss under long closures", fontsize=8.5)
ax.xaxis.set_minor_formatter(NullFormatter())
ax.legend(fontsize=5.5, frameon=False, loc="lower left")
ax.grid(True, which="both", alpha=0.22)

ax = axes[1, 0]
for duty, (marker, color) in duty_styles.items():
    s = grid[grid.duty == duty].sort_values("period_ratio_P_over_T")
    ax.plot(s.period_ratio_P_over_T, s.downstream_half_fraction_of_deposit,
            marker=marker, ms=3.5, lw=1.2, color=color, label=f"f = {duty:g}")
ax.axhline(steady_share, color="0.35", ls="--", lw=0.9, label="steady")
ax.set_xscale("log")
ax.set_xticks([0.125, 0.25, 0.5, 1, 2, 4, 8])
ax.set_xticklabels(["0.125", "0.25", "0.5", "1", "2", "4", "8"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("period / mean transit time, $P/T$")
ax.set_ylabel("downstream half share of deposit")
ax.set_title("(c) Downstream localization share", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper left")
ax.grid(True, which="both", alpha=0.22)

ax = axes[1, 1]
for alpha, marker, color in zip([0.1, 0.3, 1.0], ["v", "s", "o"], COLORS[:3]):
    s = alpha_df[(alpha_df.alpha == alpha) & (alpha_df.duty == 0.25)].sort_values("period_ratio_P_over_T")
    ax.plot(s.period_ratio_P_over_T, s.delta_downstream_yield_vs_steady,
            marker=marker, ms=3.5, lw=1.2, color=color, label=f"$\\alpha$ = {alpha:g}")
ax.axhline(0.0, color="0.35", ls="--", lw=0.9)
ax.set_xscale("log")
ax.set_xticks([0.25, 1, 4])
ax.set_xticklabels(["0.25", "1", "4"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("period / mean transit time, $P/T$")
ax.set_ylabel("$\\Delta$ downstream yield vs steady")
ax.set_title("(d) Pulsing benefit requires high $\\alpha$", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="lower left")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase5_valve.png", dpi=300)
plt.close(fig)
print("wrote phase5 figure")
