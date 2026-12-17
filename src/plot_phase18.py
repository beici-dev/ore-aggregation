"""Phase 18 figure: time-scale hierarchy and salinity/stability regime gaps."""
from __future__ import annotations

import json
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

summary = json.loads((RES / "phase18_summary.json").read_text(encoding="utf-8"))
a = summary["model_anchors"]
anchors = pd.read_csv(RES / "phase18_quantitative_anchors.csv")

sec_per_yr = 365.25 * 86400.0
p17 = a["phase17_joint_T_eff_range_s"]
p15 = [anchors.loc[anchors.anchor_id == "A13", "value_min"].iloc[0],
       anchors.loc[anchors.anchor_id == "A13", "value_max"].iloc[0]]
darcy = a["phase6_T2D_range_s"]
period_p6 = a["phase6_period_yr"] * sec_per_yr
period_bh = [x * sec_per_yr for x in a["bhuyan_period_range_yr"]]

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), constrained_layout=True)

# (a) time scales
ax = axes[0]
items = [
    ("Phase 17 fast-path\noptimal median $T_{eff}$", p17[0], p17[1], COLORS[0]),
    ("Phase 15 fast-path\noptimal $T_{eff}$ ($D_f$ 2-3)", p15[0], p15[1], COLORS[2]),
    ("Phase 6 2-D Darcy\ntransit $T(\\phi)$", darcy[0], darcy[1], COLORS[4]),
    ("Bhuyan 2026 model\nrupture interval", period_bh[0], period_bh[1], COLORS[3]),
]
for i, (label, lo, hi, color) in enumerate(items):
    y = len(items) - 1 - i
    ax.plot([lo, hi], [y, y], lw=6, color=color, solid_capstyle="butt", alpha=0.85)
    ax.plot([lo, hi], [y, y], lw=1.0, color="0.15")
# Phase 6 single period marker
y_p6 = -1
ax.plot([period_p6], [y_p6], marker="D", ms=6, color="0.25")
ax.set_yticks(list(range(len(items)))[::-1] + [y_p6])
ax.set_yticklabels([it[0] for it in items] + ["Phase 6 model\nperiod 1168 yr"], fontsize=6.2)
ax.set_xscale("log")
ax.set_xlim(1e3, 1e12)
ax.axvspan(1e10, 1e11, color="0.9", alpha=0.35, lw=0)
ax.set_xlabel("time (s)")
ax.set_title("(a) Required fast-path vs Darcy/model time scales", fontsize=8.0)
ax.grid(True, which="both", axis="x", alpha=0.22)

# annotate the acceleration span
acc = a["derived_acceleration_range"]
ax.annotate("", xy=(darcy[0], 2.15), xytext=(p17[1], 2.15),
            arrowprops=dict(arrowstyle="<->", color="0.35", lw=0.9))
ax.text(np.sqrt(p17[1] * darcy[0]), 2.35,
        f"derived $\\times${acc[0]:.2g}-{acc[1]:.2g}", ha="center", fontsize=5.6, color="0.3")
ax.set_ylim(-1.6, 3.2)

# (b) salinity regimes and stability anchors
ax = axes[1]
dlvo = a["dlvo_upper_limit_M"]
ax.axvspan(1e-2, dlvo, color=COLORS[2], alpha=0.18, lw=0)
ax.axvspan(dlvo, 5.0, color=COLORS[1], alpha=0.13, lw=0)
ax.text(0.045, 2.55, "classical DLVO\nvalidity range", fontsize=5.8, ha="center", color="#017a57")
ax.text(1.35, 2.55, "natural hydrothermal\nsalinities: Ag$_2$S data gap", fontsize=5.8,
        ha="center", color="#8a5a00")
# points: CCC anchor, Poshan, El Hilo
ax.plot([a["phase14_ccc_anchor_M"]], [2.0], "o", ms=6, color=COLORS[0])
ax.text(a["phase14_ccc_anchor_M"] * 1.15, 2.15,
        "CCC 0.075 M\n(room-T AuNP, NaNO$_3$)", fontsize=5.7, va="center")
ax.plot([a["poshan_early_salinity_mol_per_kg"]], [1.3], "s", ms=6,
        color=COLORS[4])
ax.text(a["poshan_early_salinity_mol_per_kg"] * 1.12, 1.45,
        "Poshan early\n0.92 mol/kg", fontsize=5.7, va="center")
eh = a["elhilo_salinity_mol_per_kg"]
ax.plot([eh[0], eh[1]], [0.6, 0.6], lw=6, color=COLORS[3], alpha=0.8, solid_capstyle="butt")
ax.text(4.8, 0.30, "El Hilo 2.76-3.94 mol/kg", fontsize=5.7, ha="right")
ax.axvline(dlvo, color="0.25", lw=1.0, ls="--")
ax.set_xscale("log")
ax.set_xlim(0.03, 5.0)
ax.set_ylim(-0.05, 2.9)
ax.set_yticks([])
ax.set_xlabel("ionic strength / salinity (mol kg$^{-1}$ or M)")
ax.set_title("(b) Where stability measurements exist vs natural brines", fontsize=8.0)
ax.grid(True, which="both", axis="x", alpha=0.20)

fig.savefig(FIG / "phase18_validation_map.png", dpi=300)
plt.close(fig)
print("wrote phase18 figure")
