"""Phase 24 figure: T1 coupled aggregation-settling phase diagram."""
from __future__ import annotations

import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scienceplots

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
plt.style.use(["science", "no-latex"])

ts = pd.read_csv(RES / "phase24_aggregation_timeseries.csv")
reg = pd.read_csv(RES / "phase24_coupled_regime.csv")

fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.6), constrained_layout=True)

# (a) v_eff(t) selected scenarios
ax = axes[0]
curves = [
    (2.0, 10.0, 1.0, "#0173B2", "-", "Df2 C0=10 α=1"),
    (3.0, 10.0, 1.0, "#DE8F05", "-", "Df3 C0=10 α=1"),
    (2.0, 30.0, 1.0, "#029E73", "--", "Df2 C0=30 α=1"),
    (2.0, 10.0, 0.0705, "#CC78BC", ":", "Df2 C0=10 α=0.07"),
]
for df, c0, al, col, ls, lab in curves:
    s = ts[(ts.Df == df) & (ts.C0_mg_L == c0) & np.isclose(ts.alpha, al)].sort_values("t_s")
    ax.plot(s.t_s, s.mass_weighted_settling_m_per_s, marker="o", ms=3.0, lw=1.2,
            ls=ls, color=col, label=lab)
ax.set_xscale("symlog", linthresh=60.0)
ax.set_yscale("log")
ax.set_xticks([0, 60, 600, 1800])
ax.set_xticklabels(["0", "60", "600", "1800"], fontsize=6.5)
ax.set_xlabel("aggregation time $t$ (s)")
ax.set_ylabel("mass-weighted settling velocity (m/s)")
ax.set_title("(a) Aggregation raises effective settling velocity", fontsize=8.2)
ax.grid(True, which="both", alpha=0.22)
ax.legend(fontsize=5.7, frameon=False, loc="lower right")

# (b) regime heatmap at t=1800, alpha=1, selected Df/C0
ax = axes[1]
sub = reg[(reg.t_s == 1800.0) & np.isclose(reg.alpha, 1.0) &
          ((reg.Df == 2.0) | (reg.Df == 2.5) | (reg.Df == 3.0))]
scen_order = []
for df in [2.0, 2.5, 3.0]:
    for c0 in [10.0, 30.0]:
        scen_order.append((df, c0))
u_vals = sorted(sub.u_m_per_s.unique())
mat = np.zeros((len(scen_order), len(u_vals)))
for i, (df, c0) in enumerate(scen_order):
    s = sub[(sub.Df == df) & (sub.C0_mg_L == c0)].sort_values("u_m_per_s")
    mat[i, :] = s.deposited_fraction.values
im = ax.imshow(mat, aspect="auto", origin="lower", cmap="viridis", vmin=0, vmax=1)
ax.set_xticks(range(len(u_vals)))
ax.set_xticklabels([f"{u:.0e}" for u in u_vals], fontsize=6.5)
ax.set_yticks(range(len(scen_order)))
ax.set_yticklabels([f"Df{df:g} C0={c0:g}" for df, c0 in scen_order], fontsize=6.5)
ax.set_xlabel("flow velocity $u$ (m/s)")
ax.set_ylabel("aggregation scenario")
ax.set_title("(b) Deposited fraction at t=1800 s, $\\alpha$=1", fontsize=8.2)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        val = mat[i, j]
        ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=5.2,
                color="white" if val < 0.55 else "black")
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
cb.set_label("deposited fraction ($L$=1000 m, $H$=10 m)", fontsize=6.5)

fig.text(0.5, -0.02, "No new measurements; one-way coupling, Ag 130 °C scenario, illustrative L/H/u grid.",
         ha="center", fontsize=5.8, color="0.35")
fig.savefig(FIG / "phase24_t1_coupled_phase_diagram.png", dpi=300)
plt.close(fig)
print("wrote phase24 figure")
