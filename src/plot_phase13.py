"""Phase 13 figure: Ag-first (Poshan-like ~130 C) benchmark update."""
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

agg = pd.read_csv(RES / "phase13_aggregation_ag.csv")
scan = pd.read_csv(RES / "phase13_transport_ag_scan.csv")
sens = pd.read_csv(RES / "phase13_transport_sensitivity.csv")
openp = pd.read_csv(RES / "phase13_open_pass_ag.csv")
old2 = pd.read_csv(RES / "phase2_transport_grid.csv")
old2 = old2[(old2.alpha == 1.0) & (old2.G == 100.0)].sort_values("transit_s")
old2["yld"] = old2.retained_fraction * old2.downstream_half_fraction_of_deposit

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

ax = axes[0, 0]
for alpha, color, marker in [(0.3, COLORS[1], "s"), (1.0, COLORS[2], "o")]:
    s = agg[agg.alpha == alpha].sort_values("C0_mg_L")
    ax.plot(s.C0_mg_L, np.maximum(s.mass_fraction_gt1um, 1e-12), marker=marker,
            ms=3.2, lw=1.1, color=color, label=f"$\\alpha$={alpha:g}")
ax.axhline(0.01, color="0.45", ls=":", lw=0.8)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_ylim(1e-12, 1.5)
ax.set_xlabel("$C_0$ (mg/L)")
ax.set_ylabel("mass fraction $>1\\ \\mu$m")
ax.set_title("(a) Aggregation at 130 °C (Ag$_2$S density)", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.22)

ax = axes[0, 1]
ax.plot(scan.transit_s, scan.downstream_half_yield, marker="o", ms=3.0, lw=1.2,
        color=COLORS[2], label="Ag 130 °C baseline")
ax.plot(old2.transit_s, old2["yld"], lw=1.0, ls="--", color="0.45",
        label="old default 250 °C")
ax.set_xscale("log")
ax.set_xlabel("mean transit time $T$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(b) Downstream-focusing window after update", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

ax = axes[1, 0]
case_styles = [
    ("baseline", COLORS[2], "-"),
    ("C0_1mgL", COLORS[0], "-"),
    ("C0_30mgL", COLORS[3], "-"),
    ("rho_p_3500", COLORS[4], "--"),
]
labels = {"baseline": "baseline", "C0_1mgL": "$C_0$=1 mg/L",
          "C0_30mgL": "$C_0$=30 mg/L", "rho_p_3500": "$\\rho_p$=3500"}
for case, color, ls in case_styles:
    s = sens[sens.case == case].sort_values("transit_s")
    ax.plot(s.transit_s, s.downstream_half_yield, lw=1.1, color=color, ls=ls,
            label=labels[case])
ax.set_xscale("log")
ax.set_xlabel("mean transit time $T$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(c) Parameter sensitivity around Ag baseline", fontsize=8.5)
ax.legend(fontsize=5.3, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

ax = axes[1, 1]
for alpha, color in [(0.1, COLORS[0]), (0.3, COLORS[1]), (1.0, COLORS[2])]:
    s = openp[openp.alpha == alpha].sort_values("T_eff_s")
    ax.plot(s.T_eff_s, s.downstream_half_yield, lw=1.2, color=color,
            label=f"$\\alpha$={alpha:g}")
ax.axvspan(1.6e10, 3.2e11, color="0.85", alpha=0.55, lw=0)
ax.text(2e8, 0.20, "2-D Darcy\n$T(\\phi)$ range", fontsize=5.3, color="0.3")
ax.set_xscale("log")
ax.set_xlim(5e1, 1e12)
ax.set_xlabel("effective transit time $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(d) Channelized open-pass bound (Ag benchmark)", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase13_ag_benchmark.png", dpi=300)
plt.close(fig)
print("wrote phase13 figure")
