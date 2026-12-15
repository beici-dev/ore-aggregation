"""Phase 23 figure: T1 sediment-hosted settling-vs-advection regime screening."""
from __future__ import annotations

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

part = pd.read_csv(RES / "phase23_particle_settling_scales.csv")
thr = pd.read_csv(RES / "phase23_threshold_velocities.csv")

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), constrained_layout=True)

ax = axes[0]
for df, color, lab in [(2.0, "#0173B2", "$D_f$=2"), (3.0, "#DE8F05", "$D_f$=3")]:
    s = part[part.Df == df].sort_values("r_nm")
    ax.plot(s.r_nm, s.settling_timescale_H1m_yr, marker="o", ms=3.3, lw=1.2,
            color=color, label=lab)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("aggregate radius $r$ (nm)")
ax.set_ylabel("settling time over $H$=1 m (yr)")
ax.set_title("(a) Settling time (Ag 130 °C proxy)", fontsize=8)
ax.grid(True, which="both", alpha=0.22)
ax.legend(fontsize=6.5, frameon=False)

ax = axes[1]
for df, color, lab in [(2.0, "#0173B2", "$D_f$=2"), (3.0, "#DE8F05", "$D_f$=3")]:
    s = thr[(thr.Df == df) & (thr.L_m == 1000.0) & (thr.H_m == 10.0)].sort_values("r_nm")
    ax.plot(s.r_nm, s.u_50pct_deposition_m_per_s, marker="o", ms=3.3, lw=1.2,
            color=color, label=lab)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("aggregate radius $r$ (nm)")
ax.set_ylabel("flow velocity for 50% deposition (m/s)")
ax.set_title("(b) Threshold at $L$=1000 m, $H$=10 m", fontsize=8)
ax.grid(True, which="both", alpha=0.22)
ax.legend(fontsize=6.5, frameon=False)

fig.text(0.5, -0.02, "Illustrative parameter scenarios only; not sediment-hosted brine calibration.",
         ha="center", fontsize=5.8, color="0.35")
fig.savefig(FIG / "phase23_t1_settling_regime.png", dpi=300)
plt.close(fig)
print("wrote phase23 figure")
