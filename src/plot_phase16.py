"""Phase 16 figure: heterogeneous fast-path travel-time ensemble."""
from __future__ import annotations

import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scienceplots

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
plt.style.use(["science", "no-latex"])
COLORS = ["#0F4D92", "#1F7A7A", "#973F4E", "#A26E12", "#4F7A4E", "#6A56A3"]
plt.rcParams.update({"font.size": 7.5, "axes.titlesize": 8.5, "axes.labelsize": 7.5})

openp = pd.read_csv(RES / "phase15_fractal_open_pass.csv")
opt = pd.read_csv(RES / "phase16_lognormal_optima.csv")
frac = pd.read_csv(RES / "phase16_fastflow_fraction.csv")

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a) uniform open-pass curves
ax = axes[0, 0]
for df, color in [(2.0, COLORS[0]), (2.5, COLORS[2]), (3.0, COLORS[4])]:
    s = openp[np.isclose(openp.Df, df)].sort_values("T_eff_s")
    ax.plot(s.T_eff_s, s.downstream_half_yield, lw=1.1, color=color, label=f"$D_f$={df:g}")
ax.set_xscale("log")
ax.set_xlim(1e2, 1e6)
ax.set_xlabel("effective transit time $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("uniform open-pass yield")
ax.set_title("(a) Input travel-time curves", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (b) max yield vs sigma
ax = axes[0, 1]
for df, color in [(2.0, COLORS[0]), (2.5, COLORS[2]), (3.0, COLORS[4])]:
    s = opt[np.isclose(opt.Df, df)].sort_values("sigma_ln")
    ax.plot(s.sigma_ln, s.expected_downstream_yield, marker="o", ms=3.2,
            lw=1.1, color=color, label=f"$D_f$={df:g}")
ax.set_xlabel("travel-time lognormal spread $\\sigma_{\\ln T}$")
ax.set_ylabel("max expected downstream yield")
ax.set_title("(b) Heterogeneity penalty on focusing", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="upper right")
ax.grid(True, alpha=0.22)

# (c) optimal median T_eff vs sigma
ax = axes[1, 0]
for df, color in [(2.0, COLORS[0]), (2.5, COLORS[2]), (3.0, COLORS[4])]:
    s = opt[np.isclose(opt.Df, df)].sort_values("sigma_ln")
    ax.plot(s.sigma_ln, s.median_T_eff_s, marker="s", ms=3.2, lw=1.1,
            color=color, label=f"$D_f$={df:g}")
ax.axhspan(1.6e10, 3.2e11, color="0.85", alpha=0.55, lw=0)
ax.text(1.05, 7e10, "2-D Darcy\n$T(\\phi)$ range", fontsize=5.2, color="0.3")
ax.set_yscale("log")
ax.set_xlabel("travel-time lognormal spread $\\sigma_{\\ln T}$")
ax.set_ylabel("optimal median $T_{\\mathrm{eff}}$ (s)")
ax.set_title("(c) Median fast-path time still far below Darcy", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="center left")
ax.grid(True, which="both", alpha=0.22)

# (d) minimum fast-flow fraction
ax = axes[1, 1]
for df, color in [(2.0, COLORS[0]), (2.5, COLORS[2]), (3.0, COLORS[4])]:
    s = frac[np.isclose(frac.Df, df)].sort_values("target_downstream_yield")
    ax.plot(s.target_downstream_yield, s.min_fast_flow_fraction, marker="^", ms=3.4,
            lw=1.1, color=color, label=f"$D_f$={df:g}")
ax.set_yscale("log")
ax.set_xlim(0.008, 0.11)
ax.set_xticks([0.01, 0.05, 0.10])
ax.set_xticklabels(["0.01", "0.05", "0.10"])
ax.set_xlabel("target downstream yield from fast flow")
ax.set_ylabel("minimum fast-flow fraction")
ax.set_title("(d) Partial channelization requirement", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase16_heterogeneity.png", dpi=300)
plt.close(fig)
print("wrote phase16 figure")
