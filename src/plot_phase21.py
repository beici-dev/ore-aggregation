"""Phase 21 figure: T3 clumped-isotope detection-power design curves."""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import scienceplots

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
plt.style.use(["science", "no-latex"])

mult = pd.read_csv(RES / "phase21_detection_multipliers.csv")
scen = pd.read_csv(RES / "phase21_scenario_thresholds.csv")
summary = json.loads((RES / "phase21_summary.json").read_text(encoding="utf-8"))

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), constrained_layout=True)

ax = axes[0]
for power, color in [(0.8, "#0173B2"), (0.9, "#DE8F05")]:
    s = mult[mult.power == power].sort_values("n_per_group")
    ax.plot(s.n_per_group, s.min_detectable_difference_over_sigma, marker="o", ms=3.5,
            lw=1.2, color=color, label=f"power {power:g}")
ax.set_xlabel("replicates per group $n$")
ax.set_ylabel("MDS / $\\sigma_{analytical}$")
ax.set_title("(a) Minimum detectable offset (two-sided $\\alpha$=0.05)", fontsize=8)
ax.grid(True, alpha=0.22)
ax.legend(fontsize=6.5, frameon=False)

ax = axes[1]
colors = {0.01: "#029E73", 0.02: "#CC78BC", 0.03: "#CA9161"}
for sigma in sorted(scen.sigma_assumed_permil.unique()):
    s = scen[(scen.sigma_assumed_permil == sigma) & (scen.power == 0.8)].sort_values("n_per_group")
    ax.plot(s.n_per_group, s.min_detectable_offset_permil, marker="s", ms=3.3,
            lw=1.2, color=colors[sigma], label=f"$\\sigma$={sigma:g}‰ (hypothetical)")
ax.set_xlabel("replicates per group $n$")
ax.set_ylabel("minimum detectable $\\Delta_{47}$ offset (‰)")
ax.set_title("(b) Conditional thresholds; precision not measured", fontsize=8)
ax.grid(True, alpha=0.22)
ax.legend(fontsize=6.0, frameon=False)

fig.text(0.5, -0.02,
         "Design calculation only: no new measurements; replace hypothetical $\\sigma$ with D1 calibration.",
         ha="center", fontsize=5.8, color="0.35")
fig.savefig(FIG / "phase21_t3_detection_design.png", dpi=300)
plt.close(fig)
print("wrote phase21 figure")
