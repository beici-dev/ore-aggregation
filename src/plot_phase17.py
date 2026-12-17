"""Phase 17 figure: joint alpha x heterogeneous travel-time ensemble."""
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

openp = pd.read_csv(RES / "phase17_joint_open_pass.csv")
opt = pd.read_csv(RES / "phase17_joint_ensemble_optima.csv")
frac = pd.read_csv(RES / "phase17_joint_fastflow_fraction.csv")
alphas = sorted(openp.alpha.unique())

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a) open-pass curves at Df=3 for all alpha
ax = axes[0, 0]
for alpha, color in zip(alphas, COLORS):
    s = openp[(openp.Df == 3.0) & np.isclose(openp.alpha, alpha)].sort_values("T_eff_s")
    ax.plot(s.T_eff_s, s.downstream_half_yield, lw=1.1, color=color, label=f"$\\alpha$={alpha:g}")
ax.set_xscale("log")
ax.set_xlim(1e2, 2e6)
ax.set_xlabel("effective transit time $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("uniform open-pass yield")
ax.set_title("(a) Open-pass curves vs $\\alpha$ ($D_f$=3)", fontsize=8.5)
ax.legend(fontsize=5.0, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (b) max expected yield vs sigma for selected alphas, Df=3
ax = axes[0, 1]
for alpha, color in zip([alphas[0], 0.0705, 1.0], [COLORS[0], COLORS[2], COLORS[4]]):
    s = opt[(opt.Df == 3.0) & np.isclose(opt.alpha, alpha)].sort_values("sigma_ln")
    ax.plot(s.sigma_ln, s.expected_downstream_yield, marker="o", ms=3.2, lw=1.1,
            color=color, label=f"$\\alpha$={alpha:g}")
ax.set_xlabel("travel-time lognormal spread $\\sigma_{\\ln T}$")
ax.set_ylabel("max expected downstream yield")
ax.set_title("(b) Joint alpha + heterogeneity penalty ($D_f$=3)", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="upper right")
ax.grid(True, alpha=0.22)

# (c) optimal median T_eff vs alpha for sigma values, Df=2
ax = axes[1, 0]
for sigma, color in [(0.0, COLORS[4]), (1.0, COLORS[2]), (2.0, COLORS[0])]:
    s = opt[(opt.Df == 2.0) & (opt.sigma_ln == sigma)].sort_values("alpha")
    ax.plot(s.alpha, s.median_T_eff_s, marker="s", ms=3.2, lw=1.1, color=color,
            label=f"$\\sigma_{{\\ln T}}$={sigma:g}")
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("$\\alpha$")
ax.set_ylabel("optimal median $T_{\\mathrm{eff}}$ (s)")
ax.set_title("(c) Lower $\\alpha$ pushes optimal time longer ($D_f$=2)", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="lower left")
ax.grid(True, which="both", alpha=0.22)

# (d) minimum fast-flow fraction for target 0.1 vs alpha
ax = axes[1, 1]
for df, color in [(2.0, COLORS[0]), (3.0, COLORS[4])]:
    s = frac[(np.isclose(frac.Df, df)) & (np.isclose(frac.target_downstream_yield, 0.10))].sort_values("alpha")
    ax.plot(s.alpha, s.min_fast_flow_fraction, marker="^", ms=3.3, lw=1.1,
            color=color, label=f"$D_f$={df:g}")
ax.set_xscale("log")
ax.set_xlabel("$\\alpha$")
ax.set_ylabel("minimum fast-flow fraction (yield 0.10)")
ax.set_title("(d) Partial channelization requirement vs $\\alpha$", fontsize=8.5)
ax.legend(fontsize=5.4, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase17_joint_ensemble.png", dpi=300)
plt.close(fig)
print("wrote phase17 figure")
