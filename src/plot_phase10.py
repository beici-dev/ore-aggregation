"""Phase 10 figure: literature evidence constraints vs model parameters."""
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

path = pd.read_csv(RES / "phase10_pathlength_bounds.csv")
summary = pd.read_json(RES / "phase10_summary.json", typ="series")
au_min = float(summary["conversions"]["Au_focused_min_mg_per_L"])
au_max = float(summary["conversions"]["Au_focused_max_mg_per_L"])
au_diff = float(summary["conversions"]["Au_diffuse_mg_per_L"])

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.15), constrained_layout=True)

# (a) concentrations
ax = axes[0]
ax.axvspan(1.0, 100.0, color=COLORS[0], alpha=0.18, lw=0, label="model LHS $C_0$ range")
ax.axvline(10.0, color=COLORS[0], lw=1.2, label="model baseline $C_0$ = 10 mg/L")
ax.plot([au_min, au_max], [0.45, 0.45], color=COLORS[1], lw=2.4,
        solid_capstyle="round", label="observed Au, focused vent")
ax.plot([au_diff], [0.30], marker="o", ms=4.5, color=COLORS[1],
        label="observed Au, diffuse vent")
ax.set_xscale("log")
ax.set_xlim(1e-5, 2e2)
ax.set_ylim(0.1, 0.6)
ax.set_yticks([])
ax.set_xlabel("concentration (mg/L; Au observations converted from nM)")
ax.set_title("(a) Au observations vs model particle loading", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="center left")
ax.grid(True, which="both", axis="x", alpha=0.22)
ax.text(2.5e-5, 0.54, "Au focused\n$3.2\\times10^{-4}$–$1.1\\times10^{-3}$ mg/L",
        fontsize=5.2, color="#8a5a00", va="top")
ax.text(1.2e-2, 0.52, "baseline is\n$\\sim10^4$–$3\\times10^4\\times$ above\nobserved Au",
        fontsize=5.2, color="#0b4a6f", va="top")

# (b) path-length bounds
ax = axes[1]
labels = {
    "open_pass_best_T_eff": "open-pass optimum",
    "open_pass_window_lower": "open-pass win. lower",
    "open_pass_window_upper": "open-pass win. upper",
    "local_valve_best_T_eff": "local-valve optimum",
    "lhs_median_T_eff": "LHS median",
    "lhs_q05_T_eff": "LHS 5%",
    "lhs_q95_T_eff": "LHS 95%",
    "regional_8km_at_vmax": "regional 8 km path",
}
rows = path.copy()
rows["label"] = rows.case.map(labels)
rows = rows.iloc[::-1].reset_index(drop=True)
y = np.arange(len(rows))
colors = [COLORS[4] if c == "regional_8km_at_vmax" else COLORS[2] for c in rows.case]
ax.hlines(y, 100.0, rows.max_path_length_m, color="0.85", lw=0.8)
ax.scatter(rows.max_path_length_m, y, c=colors, s=22, zorder=3)
ax.axvspan(float(summary["flow_rate_bound"]["open_window_upper_max_path_m"]), 8000.0,
           color="0.88", alpha=0.5, lw=0)
ax.set_yticks(y)
ax.set_yticklabels(rows.label, fontsize=5.8)
ax.set_xscale("log")
ax.set_xlim(100, 1.5e4)
ax.set_xlabel("maximum fast-path length $v_{\\max} T_{\\mathrm{eff}}$ at $v_{\\max}=0.1$ m/s (m)")
ax.set_title("(b) Path-length bound from reported flow rate", fontsize=8.5)
ax.axvline(8000.0, color=COLORS[4], ls="--", lw=0.9)
ax.grid(True, which="both", axis="x", alpha=0.22)

fig.savefig(FIG / "phase10_evidence.png", dpi=300)
plt.close(fig)
print("wrote phase10 figure")
