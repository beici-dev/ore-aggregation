"""Phase 15 figure: fractal/porous floc settling sensitivity at Ag 130 C."""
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

settle = pd.read_csv(RES / "phase15_settling_scaling.csv")
trans = pd.read_csv(RES / "phase15_fractal_transport.csv")
openp = pd.read_csv(RES / "phase15_fractal_open_pass.csv")
opt_open = pd.read_csv(RES / "phase15_fractal_open_pass_optima.csv")

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a)
ax = axes[0, 0]
for df, color in zip([2.0, 2.3, 2.5, 2.8, 3.0], COLORS):
    s = settle[settle.Df == df].sort_values("r_nm")
    ax.plot(s.r_nm, s.settling_velocity_m_per_s, marker="o", ms=2.8, lw=1.1,
            color=color, label=f"$D_f$={df:g}")
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("aggregate radius $r$ (nm)")
ax.set_ylabel("settling velocity $v_s$ (m/s)")
ax.set_title("(a) Fractal effective-density settling proxy", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.22)

# (b)
ax = axes[0, 1]
for df, color in zip([2.0, 2.3, 2.5, 2.8, 3.0], COLORS):
    s = trans[trans.Df == df].sort_values("transit_s")
    ax.plot(s.transit_s, s.downstream_half_yield, lw=1.1, color=color, label=f"$D_f$={df:g}")
ax.set_xscale("log")
ax.set_xlabel("mean transit time $T$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(b) Steady transport focusing window", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (c)
ax = axes[1, 0]
for df, color in zip([2.0, 2.3, 2.5, 2.8, 3.0], COLORS):
    s = openp[openp.Df == df].sort_values("T_eff_s")
    ax.plot(s.T_eff_s, s.downstream_half_yield, lw=1.1, color=color, label=f"$D_f$={df:g}")
ax.axvspan(1.6e10, 3.2e11, color="0.85", alpha=0.55, lw=0)
ax.text(2e8, 0.30, "2-D Darcy\n$T(\\phi)$ range", fontsize=5.2, color="0.3")
ax.set_xscale("log")
ax.set_xlim(5e2, 1e12)
ax.set_xlabel("effective transit time $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(c) Channelized open-pass bound", fontsize=8.5)
ax.legend(fontsize=5.2, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

# (d)
ax = axes[1, 1]
ax.plot(opt_open.Df, opt_open.acceleration_min, marker="o", ms=3.3, lw=1.1,
        color=COLORS[2], label="min over $\\phi$")
ax.plot(opt_open.Df, opt_open.acceleration_max, marker="s", ms=3.3, lw=1.1,
        color=COLORS[3], label="max over $\\phi$")
ax.set_yscale("log")
ax.set_xlabel("fractal dimension $D_f$")
ax.set_ylabel("required acceleration factor")
ax.set_title("(d) Channelization requirement vs $D_f$", fontsize=8.5)
ax.legend(fontsize=5.3, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.22)

fig.savefig(FIG / "phase15_fractal.png", dpi=300)
plt.close(fig)
print("wrote phase15 figure")
