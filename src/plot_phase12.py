"""Phase 12 figure: full-text parameter constraints and Ag vs Au target screening."""
from __future__ import annotations

import pathlib
import numpy as np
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

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.15), constrained_layout=True)

# (a) temperature ranges and salinities
ax = axes[0]
systems = [
    ("Poshan early\n(Ag-Pb-Zn)", 263, 347, "sal ≤5.1 wt%", COLORS[0]),
    ("Poshan late\n(Ag2S stage)", 130, 130, "sal n/r", COLORS[2]),
    ("El Hilo\n(Au-Ag boiling)", 273, 397, "sal 13.9–18.7 wt%", COLORS[1]),
    ("Black smokers\n(colloidal Au)", 250, 325, "sal n/r", COLORS[3]),
]
x = np.arange(len(systems))
for i, (name, lo, hi, note, color) in enumerate(systems):
    if hi > lo:
        ax.plot([i, i], [lo, hi], color=color, lw=3, solid_capstyle="round")
        ax.plot([i, i], [lo, hi], "o", color=color, ms=3)
    else:
        ax.plot([i], [lo], "o", color=color, ms=6)
    ax.text(i, hi + 12, note, ha="center", va="bottom", fontsize=5.2, color="0.25")
ax.axhline(250, color="0.35", ls="--", lw=0.9)
ax.text(3.45, 252, "model default 250 °C", ha="right", va="bottom", fontsize=5.2, color="0.35")
ax.set_xticks(x)
ax.set_xticklabels([s[0] for s in systems], fontsize=6)
ax.set_xlim(-0.55, 3.45)
ax.set_ylim(80, 445)
ax.set_ylabel("temperature (°C)")
ax.set_title("(a) Natural fluid temperature and salinity regimes", fontsize=8.5)
ax.grid(True, axis="y", alpha=0.22)

# (b) metal concentrations vs model C0
ax = axes[1]
rows = [
    ("Ag ore fluids\n(ppb–<30 ppm)", 1e-3, 30.0, COLORS[2]),
    ("Model C0 LHS\n(1–100 mg/L)", 1.0, 100.0, COLORS[0]),
    ("Au vent, focused", 3.15e-4, 1.06e-3, COLORS[1]),
    ("Au vent, diffuse", 5.26e-3, 5.26e-3, COLORS[1]),
    ("Au epithermal\nsolubility ~0.1 ppm", 0.1, 0.1, COLORS[1]),
    ("Au colloid exp.\nup to ~95 ppm", 95.0, 95.0, COLORS[3]),
    ("Ag2S solubility\n~50 ppm", 50.0, 50.0, COLORS[4]),
]
y = np.arange(len(rows))[::-1]
for yi, (name, lo, hi, color) in zip(y, rows):
    if hi > lo * 1.05:
        ax.plot([lo, hi], [yi, yi], color=color, lw=2.6, solid_capstyle="round")
    else:
        ax.plot([lo], [yi], marker="o", color=color, ms=4.5)
ax.axvline(10.0, color=COLORS[0], lw=1.0, ls="--")
ax.set_xscale("log")
ax.set_xlim(1e-4, 2e2)
ax.set_yticks(y)
ax.set_yticklabels([r[0] for r in rows], fontsize=5.7)
ax.set_xlabel("concentration (mg/L; Ag ppm ≈ mg/L)")
ax.set_title("(b) Fluid/particle concentrations vs model loading", fontsize=8.5)
ax.grid(True, which="both", axis="x", alpha=0.22)

fig.savefig(FIG / "phase12_evidence.png", dpi=300)
plt.close(fig)
print("wrote phase12 figure")
