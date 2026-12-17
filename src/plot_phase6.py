"""Phase 6 figure: 2-D Darcy valve forcing, low-duty window, and scale gap."""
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

darcy = pd.read_csv(RES / "phase6_darcy_cycles.csv")
grid = pd.read_csv(RES / "phase6_lowduty_grid.csv")
alpha_df = pd.read_csv(RES / "phase6_lowduty_alpha.csv")
scale = pd.read_csv(RES / "phase6_transit_scale.csv")
summary = pd.read_json(RES / "phase6_summary.json", typ="series")
tr_map = pd.read_csv(RES / "phase6_transit_mapping.csv")

steady_yield = float(summary["steady"]["downstream_half_yield"])
d2 = summary["darcy"]
duty_2d = float(d2["duty_mean"])
pt_lo = float(summary["transit_mapping"]["P_over_T_min_meanflux"])
pt_hi = float(summary["transit_mapping"]["P_over_T_max_meanflux"])
T_yr_lo = float(summary["transit_mapping"]["T_yr_min_meanflux"])
T_yr_hi = float(summary["transit_mapping"]["T_yr_max_meanflux"])
SEC_YR = 365.25 * 86400.0

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a) 2-D Darcy valve cycle convergence
ax = axes[0, 0]
ax.plot(darcy.cycle, darcy.period_yr, marker="o", ms=3.0, lw=1.1,
        color=COLORS[0], label="period $P$")
ax.plot(darcy.cycle, darcy.open_dur_yr, marker="s", ms=3.0, lw=1.1,
        color=COLORS[1], label="open duration")
ax.axvspan(18.5, 26.5, color="0.8", alpha=0.45, lw=0)
ax.set_yscale("log")
ax.set_xlabel("valve cycle")
ax.set_ylabel("duration (yr)")
ax.set_title("(a) 2-D Darcy valve limit cycle", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="center right")
ax.grid(True, which="both", alpha=0.22)

# (b) low-duty pulsed yields
ax = axes[0, 1]
styles = [
    (0.02, "v", COLORS[0]),
    (0.05, "D", COLORS[1]),
    (0.08, "o", COLORS[2]),
    (0.15, "^", COLORS[3]),
    (0.25, "s", COLORS[4]),
]
ax.axvspan(pt_lo, pt_hi, color="0.85", alpha=0.55, lw=0,
           label="2-D-derived $P/T$ range")
for duty, marker, color in styles:
    s = grid[grid.duty == duty].sort_values("period_ratio_P_over_T")
    lw = 1.5 if abs(duty - 0.08) < 1e-9 else 1.0
    ax.plot(s.period_ratio_P_over_T, s.downstream_half_yield,
            marker=marker, ms=3.2, lw=lw, color=color, label=f"$f$ = {duty:g}")
ax.axhline(steady_yield, color="0.3", ls="--", lw=0.9, label="steady")
ax.set_xscale("log")
ax.set_xticks([0.125, 0.25, 0.5, 1, 2, 4, 8])
ax.set_xticklabels(["0.125", "0.25", "0.5", "1", "2", "4", "8"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("period / mean transit time, $P/T$")
ax.set_ylabel("downstream-half yield")
ax.set_title("(b) Low-duty pulsed focusing at $T$=562 s", fontsize=8.5)
ax.legend(fontsize=5.0, frameon=False, loc="upper right", ncol=1)
ax.grid(True, which="both", alpha=0.22)

# (c) alpha sensitivity at f=0.08
ax = axes[1, 0]
for alpha, marker, color, ls in [
    (0.1, "v", COLORS[0], "-"),
    (0.3, "s", COLORS[1], "-"),
    (1.0, "o", COLORS[2], "-"),
]:
    s = alpha_df[alpha_df.alpha == alpha].sort_values("period_ratio_P_over_T")
    ax.plot(s.period_ratio_P_over_T, s.pulsed_downstream_half_yield,
            marker=marker, ms=3.5, lw=1.2, color=color, ls=ls,
            label=f"pulsed $\\alpha$={alpha:g}")
    st = s.steady_downstream_half_yield.iloc[0]
    ax.axhline(st, color=color, lw=0.8, ls=":", alpha=0.9)
ax.set_xscale("log")
ax.set_xticks([0.25, 1, 4])
ax.set_xticklabels(["0.25", "1", "4"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("period / mean transit time, $P/T$")
ax.set_ylabel("downstream-half yield")
ax.set_title("(c) Low duty ($f=0.08$) needs high $\\alpha$", fontsize=8.5)
ax.legend(fontsize=5.3, frameon=False, loc="upper right")
ax.text(0.02, 0.04, "dotted: matching steady baseline",
        transform=ax.transAxes, fontsize=5.2, color="0.35")
ax.grid(True, which="both", alpha=0.22)

# (d) absolute transit-time scale gap
ax = axes[1, 1]
ax.plot(scale.transit_s, scale.steady_downstream_half_yield,
        marker="s", ms=3.2, lw=1.1, color="0.35", label="steady")
ax.plot(scale.transit_s, scale.pulsed_downstream_half_yield,
        marker="o", ms=3.2, lw=1.2, color=COLORS[2], label="pulsed $f=0.08$, $P/T=1$")
T_lo_s, T_hi_s = T_yr_lo * SEC_YR, T_yr_hi * SEC_YR
ax.axvspan(T_lo_s, T_hi_s, color="#CC78BC", alpha=0.25, lw=0)
ax.text(T_hi_s * 1.3, 0.36, "2-D Darcy\n$T(\\phi)$ range\n$5\\times10^2$–$10^4$ yr",
        fontsize=5.4, color="#7a2e6e", va="center")
ax.set_xscale("log")
ax.set_xlim(1e2, 1e13)
ax.set_ylim(-0.01, 0.5)
ax.set_xlabel("mean transit time $T$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(d) Absolute time-scale gap", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase6_coupling.png", dpi=300)
plt.close(fig)
print("wrote phase6 figure")
