"""Figures for Phase 2 transport/deposition sweeps."""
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

g = pd.read_csv(RES / "phase2_transport_grid.csv")
gs = pd.read_csv(RES / "phase2_shear_sweep.csv")
prof = pd.read_csv(RES / "phase2_profiles.csv")

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
ax = axes[0]
for i, alpha in enumerate(sorted(g["alpha"].unique())):
    s = g[g["alpha"] == alpha].sort_values("transit_s")
    ax.plot(s["transit_s"], s["retained_fraction"], marker="o", ms=3, lw=1.4,
            color=COLORS[i % len(COLORS)], label=f"alpha={alpha:g}")
ax.set_xscale("log")
ax.set_xlabel("fluid transit time (s)")
ax.set_ylabel("retained fraction")
ax.set_title("(a) Retention vs transit time", fontsize=8.5)
ax.legend(fontsize=6, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.25)

ax = axes[1]
for i, alpha in enumerate(sorted(g["alpha"].unique())):
    s = g[g["alpha"] == alpha].sort_values("transit_s")
    ax.plot(s["transit_s"], s["downstream_half_fraction_of_deposit"], marker="o", ms=3, lw=1.4,
            color=COLORS[i % len(COLORS)], label=f"alpha={alpha:g}")
ax.set_xscale("log")
ax.set_xlabel("fluid transit time (s)")
ax.set_ylabel("fraction of deposit in downstream half")
ax.set_title("(b) Downstream localization", fontsize=8.5)
ax.set_ylim(0, 1)
ax.grid(True, which="both", alpha=0.25)
fig.savefig(FIG / "phase2_transport.png", dpi=300)
plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
ax = axes[0]
for i, label in enumerate(prof["label"].unique()):
    s = prof[prof["label"] == label].sort_values("xi")
    ax.plot(s["xi"], s["deposited_fraction"], lw=1.5, color=COLORS[i % len(COLORS)], label=label)
ax.set_xlabel("normalized flow-path coordinate $\\xi=x/L$")
ax.set_ylabel("cumulative deposited fraction")
ax.set_title("(a) Deposition profiles", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper left")
ax.grid(True, alpha=0.25)

ax = axes[1]
for i, label in enumerate(prof["label"].unique()):
    s = prof[prof["label"] == label].sort_values("xi")
    ax.plot(s["xi"], s["median_mass_radius_um"], lw=1.5, color=COLORS[i % len(COLORS)], label=label)
ax.set_xlabel("normalized flow-path coordinate $\\xi=x/L$")
ax.set_ylabel("mass-weighted median radius ($\\mu$m)")
ax.set_title("(b) Downstream aggregate size", fontsize=8.5)
ax.set_yscale("log")
ax.grid(True, which="both", alpha=0.25)
fig.savefig(FIG / "phase2_profiles.png", dpi=300)
plt.close(fig)
print("wrote phase2 figures")
