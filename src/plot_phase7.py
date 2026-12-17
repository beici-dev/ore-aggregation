"""Phase 7 figure: bridge-mechanism tests for the Phase 6 scale gap."""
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

op = pd.read_csv(RES / "phase7_channelized_pass.csv")
loc = pd.read_csv(RES / "phase7_local_valve.csv")
cap = pd.read_csv(RES / "phase7_capture_height.csv")
tr = pd.read_csv(RES / "phase6_transit_mapping.csv")
summary = pd.read_json(RES / "phase7_summary.json", typ="series")
steady_yield = 0.33016427672684545
T2d_lo = tr.T_s_meanflux.min()
T2d_hi = tr.T_s_meanflux.max()

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a) channelized open-pass
ax = axes[0, 0]
for alpha, color, marker in [(1.0, COLORS[2], "o"), (0.3, COLORS[1], "s"), (0.1, COLORS[0], "v")]:
    s = op[op.alpha == alpha].sort_values("T_eff_s")
    ax.plot(s.T_eff_s, s.downstream_half_yield, lw=1.2, color=color, label=f"$\\alpha$={alpha:g}")
ax.axhline(steady_yield, color="0.3", ls="--", lw=0.9, label="steady")
ax.axvspan(T2d_lo, T2d_hi, color="0.82", alpha=0.6, lw=0)
ax.text(1.5e8, 0.23, "2-D Darcy\n$T(\\phi)$ range", fontsize=5.6, color="0.3")
ax.set_xscale("log")
ax.set_xlim(1e1, 1e12)
ax.set_ylim(0, 0.42)
ax.set_xticks([1e1, 1e3, 1e5, 1e7, 1e9, 1e11])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("effective transit time $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(a) Channelized open-episode pass", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (b) local matched-period valve
ax = axes[0, 1]
s1 = loc[loc.alpha == 1.0].sort_values("T_eff_s")
ax.plot(s1.T_eff_s, s1.downstream_half_yield, marker="o", ms=3.2, lw=1.2,
        color=COLORS[2], label="$\\alpha$=1, $P=T_{\\mathrm{eff}}$")
for alpha, color, marker in [(0.3, COLORS[1], "s"), (0.1, COLORS[0], "v")]:
    sa = loc[(loc.alpha == alpha) & (loc.T_eff_s <= 2000.0)].sort_values("T_eff_s")
    ax.plot(sa.T_eff_s, sa.downstream_half_yield, marker=marker, ms=4.0, lw=0,
            color=color, label=f"$\\alpha$={alpha:g} (points)")
ax.axhline(steady_yield, color="0.3", ls="--", lw=0.9)
ax.set_xscale("log")
ax.set_xlim(90, 2.2e4)
ax.set_ylim(0, 0.52)
ax.set_xticks([1e2, 3e2, 1e3, 3e3, 1e4, 2e4])
ax.set_xticklabels(["100", "300", "1000", "3000", "10000", "20000"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("transit time $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(b) Local valve with period $P=T_{\\mathrm{eff}}$", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (c) required acceleration factor
ax = axes[1, 0]
T_best = float(summary["open_pass_best"]["T_eff_s"])
A_mean = tr.T_s_meanflux / T_best
A_peak = tr.T_s_peakflux / T_best
ax.plot(tr.porosity, A_mean, marker="o", ms=3.5, lw=1.2, color=COLORS[0],
        label="mean fault flux")
ax.plot(tr.porosity, A_peak, marker="s", ms=3.5, lw=1.2, color=COLORS[3], ls="--",
        label="peak fault flux")
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xticks([0.005, 0.01, 0.02, 0.05, 0.1])
ax.set_xticklabels(["0.005", "0.01", "0.02", "0.05", "0.1"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("effective porosity $\\phi$")
ax.set_ylabel("required acceleration factor")
ax.set_title("(c) Channelization needed for open-pass optimum", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (d) capture-height sweep at 2-D transit times
ax = axes[1, 1]
for phi, color, marker in [(0.01, COLORS[2], "o"), (0.1, COLORS[1], "s")]:
    s = cap[cap.porosity == phi].sort_values("H_eff_m")
    ax.plot(s.H_eff_m, s.downstream_half_fraction_of_deposit,
            marker=marker, ms=3.5, lw=1.2, color=color, label=f"$\\phi$={phi:g}")
ax.axhline(0.0, color="0.5", lw=0.7)
ax.set_xscale("log")
ax.set_xticks([1e-3, 1e-2, 0.1, 1.0])
ax.set_xticklabels(["1 mm", "1 cm", "0.1 m", "1 m"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_ylim(-0.002, 0.05)
ax.set_xlabel("effective capture height $H_{\\mathrm{eff}}$")
ax.set_ylabel("downstream half share of deposit")
ax.set_title("(d) Capture-height increase at 2-D $T$", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper right")
ax.text(0.03, 0.55,
        "retention = 1.0\nmax share = $3.4\\times10^{-14}$\noutlet $r_{\\mathrm{med}}$ reaches 1 mm bin",
        transform=ax.transAxes, fontsize=5.6, color="0.25")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase7_bridge.png", dpi=300)
plt.close(fig)
print("wrote phase7 figure")
