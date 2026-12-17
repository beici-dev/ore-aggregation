"""Phase 14 figure: empirical CCC-proxy stability and Ag-130C focusing sensitivity."""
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

dlvo = pd.read_csv(RES / "phase13_dlvo_130C.csv")
val = pd.read_csv(RES / "phase14_ccc_proxy_validation.csv")
scen = pd.read_csv(RES / "phase14_natural_scenarios.csv")
opt = pd.read_csv(RES / "phase14_transport_alpha_optima.csv")
summary = pd.read_json(RES / "phase14_summary.json", typ="series")

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a) alpha vs I proxies
ax = axes[0, 0]
Igrid = np.logspace(-3, 0.62, 200)
for p, color in [(3.0, COLORS[0]), (4.0, COLORS[2]), (6.0, COLORS[3])]:
    ax.plot(Igrid, 1.0 / (1.0 + (0.075 / Igrid) ** p), lw=1.2, color=color,
            label=f"CCC proxy p={p:g}")
for psi, color, ls in [(40.0, COLORS[1], "--"), (60.0, COLORS[4], "--")]:
    s = dlvo[dlvo.psi_mV == psi].sort_values("ionic_strength_M")
    ax.plot(s.ionic_strength_M, s.alpha, lw=1.0, ls=ls, color=color,
            label=f"DLVO 130°C |ψ|={psi:g} mV")
ax.axvspan(0.2, 4.2, color="0.88", alpha=0.5, lw=0)
ax.axvline(0.2, color="0.3", ls=":", lw=0.8)
for x, txt in [(0.9196, "Poshan"), (2.7625, "El Hilo")]:
    ax.axvline(x, color="0.5", ls="-.", lw=0.7)
ax.text(0.23, 0.90, "outside classical\nDLVO (>0.2 M)", fontsize=5.2, color="0.3")
ax.set_xscale("log")
ax.set_xlim(1e-3, 4.2)
ax.set_ylim(0, 1.04)
ax.set_xlabel("ionic strength (mol/L or mol/kg)")
ax.set_ylabel("attachment efficiency $\\alpha$")
ax.set_title("(a) Stability proxies vs natural salinity", fontsize=8.5)
ax.legend(fontsize=4.8, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.22)

# (b) alpha vs silica factor at natural salinities (temp_factor=1)
ax = axes[0, 1]
base = scen[(scen.temp_factor == 1.0) & (scen.p_exp == 4.0)]
for case, color, marker, lab in [
    ("Poshan_early_max", COLORS[2], "o", "Poshan early (0.92)"),
    ("ElHilo_low", COLORS[1], "s", "El Hilo low (2.76)"),
    ("ElHilo_high", COLORS[0], "^", "El Hilo high (3.94)"),
]:
    s = base[base.salinity_case == case].sort_values("silica_factor")
    ax.plot(s.silica_factor, s.alpha, marker=marker, ms=3.3, lw=1.1,
            color=color, label=lab)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_ylim(1e-4, 1.5)
ax.set_xlabel("silica-stabilization factor on CCC")
ax.set_ylabel("attachment efficiency $\\alpha$")
ax.set_title("(b) Silica protection lowers $\\alpha$ at fixed salinity", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="lower left")
ax.grid(True, which="both", alpha=0.22)

# (c) max yield vs alpha
ax = axes[1, 0]
ax.plot(opt.alpha, opt.max_yield, marker="o", ms=3.5, lw=1.2, color=COLORS[2])
ax.set_xscale("log")
ax.set_xlabel("attachment efficiency $\\alpha$")
ax.set_ylabel("max downstream-half yield")
ax.set_title("(c) Focusing peak vs $\\alpha$ (free $T$)", fontsize=8.5)
ax.grid(True, which="both", alpha=0.22)

# (d) optimal transit time vs alpha
ax = axes[1, 1]
ax.plot(opt.alpha, opt.best_transit_s, marker="s", ms=3.5, lw=1.2, color=COLORS[3])
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("attachment efficiency $\\alpha$")
ax.set_ylabel("optimal transit time $T$ (s)")
ax.set_title("(d) Lower $\\alpha$ needs much longer residence time", fontsize=8.5)
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase14_ccc_stability.png", dpi=300)
plt.close(fig)
print("wrote phase14 figure")
