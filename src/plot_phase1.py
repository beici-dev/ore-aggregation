"""Figures for Phase 1 exploratory aggregation sweeps."""
from __future__ import annotations

import pathlib
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scienceplots  # registers the "science" styles

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

plt.style.use(["science", "no-latex"])
COLORS = ["#0F4D92", "#1F7A7A", "#973F4E", "#A26E12", "#4F7A4E", "#6A56A3"]

g = pd.read_csv(RES / "phase1_grid.csv")
cs = pd.read_csv(RES / "phase1_concentration_sweep.csv")
tc = pd.read_csv(RES / "phase1_time_curves.csv")

# ---------------- Figure 1: attachment efficiency, shear, concentration ----------------
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
ax = axes[0]
sub = g[g["C0_mg_L"] == 10.0]
for i, G in enumerate(sorted(sub["G"].unique())):
    s = sub[sub["G"] == G].sort_values("alpha")
    ax.plot(s["alpha"], np.maximum(s["mass_fraction_gt1um"], 1e-12),
            marker="o", ms=3, lw=1.4, color=COLORS[i % len(COLORS)], label=f"G = {G:g} s$^{{-1}}$")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("attachment efficiency $\\alpha$")
ax.set_ylabel("mass fraction in aggregates $>1\\,\\mu$m")
ax.set_title("(a) Coagulation after 30 min, $C_0=10$ mg L$^{-1}$", fontsize=8.5)
ax.set_ylim(1e-8, 1.0)
ax.legend(fontsize=6, frameon=False, loc="upper left")
ax.grid(True, which="both", alpha=0.25)

ax = axes[1]
for i, G in enumerate(sorted(cs["G"].unique())):
    s = cs[cs["G"] == G].sort_values("C0_mg_L")
    ax.plot(s["C0_mg_L"], np.maximum(s["mass_fraction_gt1um"], 1e-12),
            marker="s", ms=3, lw=1.4, color=COLORS[i % len(COLORS)], label=f"G = {G:g} s$^{{-1}}$")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("suspended particle mass $C_0$ (mg L$^{-1}$)")
ax.set_ylabel("mass fraction in aggregates $>1\\,\\mu$m")
ax.set_title("(b) Concentration sensitivity, $\\alpha=1$, 30 min", fontsize=8.5)
ax.set_ylim(1e-8, 1.0)
ax.legend(fontsize=6, frameon=False, loc="upper left")
ax.grid(True, which="both", alpha=0.25)

fig.savefig(FIG / "phase1_regimes.png", dpi=300)
plt.close(fig)

# ---------------- Figure 2: time evolution ----------------
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
ax = axes[0]
for i, label in enumerate(tc["label"].unique()):
    s = tc[tc["label"] == label].sort_values("t_s")
    ax.plot(s["t_s"], s["median_mass_radius_um"], lw=1.5, color=COLORS[i % len(COLORS)], label=label)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("time (s)")
ax.set_ylabel("mass-weighted median radius ($\\mu$m)")
ax.set_title("(a) Aggregate growth, $C_0=10$ mg L$^{-1}$", fontsize=8.5)
ax.legend(fontsize=6, frameon=False, loc="upper left")
ax.grid(True, which="both", alpha=0.25)

ax = axes[1]
for i, label in enumerate(tc["label"].unique()):
    s = tc[tc["label"] == label].sort_values("t_s")
    ax.plot(s["t_s"], s["mass_fraction_gt1um"], lw=1.5, color=COLORS[i % len(COLORS)], label=label)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("time (s)")
ax.set_ylabel("mass fraction $>1\\,\\mu$m")
ax.set_title("(b) Settling-capable fraction", fontsize=8.5)
ax.set_ylim(1e-8, 1.0)
ax.grid(True, which="both", alpha=0.25)

fig.savefig(FIG / "phase1_time_evolution.png", dpi=300)
plt.close(fig)
print("wrote figures")
