"""Phase 11 figure: verified DLVO/experimental concentration constraints."""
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

dlvo = pd.read_csv(RES / "phase3_dlvo_map.csv")
summary = pd.read_json(RES / "phase11_summary.json", typ="series")

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.15), constrained_layout=True)

# (a) DLVO alpha vs ionic strength
ax = axes[0]
for psi, color, marker in [(40.0, COLORS[0], "o"), (60.0, COLORS[1], "s"), (80.0, COLORS[2], "^")]:
    s = dlvo[dlvo.psi_mV == psi].sort_values("ionic_strength_M")
    ax.plot(s.ionic_strength_M, s.alpha, lw=1.2, marker=marker, ms=2.8,
            color=color, label=f"$|\\psi|$={psi:g} mV")
ax.axvline(0.2, color="0.3", ls="--", lw=0.9)
ax.axvspan(0.2, 1.0, color="0.86", alpha=0.55, lw=0)
ax.text(0.24, 0.53, "outside classical\nDLVO applicability\n(>0.2 M NaCl)", fontsize=5.2, color="0.3")
ax.set_xscale("log")
ax.set_xlim(1e-3, 1.0)
ax.set_ylim(0, 1.02)
ax.set_xlabel("ionic strength (M, 1:1 electrolyte)")
ax.set_ylabel("attachment efficiency $\\alpha$")
ax.set_title("(a) Phase 3 DLVO screen vs salinity validity", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.22)

# (b) Au concentration scales
ax = axes[1]
ax.axvspan(1.0, 100.0, color=COLORS[0], alpha=0.16, lw=0, label="model LHS $C_0$ range")
ax.axvline(10.0, color=COLORS[0], lw=1.2, label="model baseline $C_0$=10 mg/L")
ax.plot([3.15e-4, 1.06e-3], [0.55, 0.55], color=COLORS[1], lw=2.4,
        solid_capstyle="round", label="black-smoker focused Au")
ax.plot([5.26e-3], [0.42], marker="o", ms=4.5, color=COLORS[1],
        label="black-smoker diffuse Au")
ax.plot([95.0], [0.27], marker="*", ms=8, color=COLORS[3],
        label="experimental colloidal Au max (~95 ppm)")
ax.set_xscale("log")
ax.set_xlim(1e-4, 2e2)
ax.set_ylim(0.15, 0.65)
ax.set_yticks([])
ax.set_xlabel("Au concentration (mg/L)")
ax.set_title("(b) Two Au regimes: vent fluids vs colloid experiments", fontsize=8.5)
ax.legend(fontsize=5.0, frameon=False, loc="center left")
ax.grid(True, which="both", axis="x", alpha=0.22)

fig.savefig(FIG / "phase11_evidence_update.png", dpi=300)
plt.close(fig)
print("wrote phase11 figure")
