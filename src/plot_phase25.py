"""Phase 25 figure: T1 reduced-order two-way coupling vs no-feedback control."""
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

r = pd.read_csv(RES / "phase25_two_way_regime.csv")

fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4), constrained_layout=True)

# (a) deposited fraction vs u for selected scenarios, feedback vs no feedback
ax = axes[0]
sel = [
    (2.0, 1.0, 10.0, "#0173B2", "Df2 C0=10 α=1"),
    (3.0, 1.0, 10.0, "#DE8F05", "Df3 C0=10 α=1"),
    (2.0, 0.0705, 10.0, "#CC78BC", "Df2 C0=10 α=0.07"),
]
for df, al, c0, col, lab in sel:
    for mode, ls, alpha_line in [("feedback", "-", 1.0), ("no_feedback", "--", 0.7)]:
        s = r[(r.Df == df) & np.isclose(r.alpha, al) & (r.C0_mg_L == c0) & (r["mode"] == mode)].sort_values("u_m_per_s")
        ax.plot(s.u_m_per_s, s.deposited_fraction, marker="o", ms=2.8, lw=1.1,
                ls=ls, color=col, alpha=alpha_line, label=(lab if mode == "feedback" else None))
ax.set_xscale("log")
ax.set_xlabel("flow velocity $u$ (m/s)")
ax.set_ylabel("deposited fraction at $x=L$")
ax.set_ylim(-0.03, 1.05)
ax.set_title("(a) Two-way feedback (solid) vs no-feedback (dashed)", fontsize=8.2)
ax.grid(True, which="both", alpha=0.22)
ax.legend(fontsize=5.7, frameon=False, loc="lower left")

# (b) distance to 50% deposition vs u (feedback only; where defined)
ax = axes[1]
for df, al, c0, col, lab in sel:
    s = r[(r.Df == df) & np.isclose(r.alpha, al) & (r.C0_mg_L == c0) & (r["mode"] == "feedback")].sort_values("u_m_per_s")
    s = s[s.distance_50pct_deposition_m != ""]
    if len(s) == 0:
        continue
    x = s.u_m_per_s.astype(float)
    y = s.distance_50pct_deposition_m.astype(float)
    ax.plot(x, y, marker="s", ms=2.8, lw=1.1, color=col, label=lab)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("flow velocity $u$ (m/s)")
ax.set_ylabel("distance to 50% deposition (m)")
ax.set_title("(b) Localization distance ($L$=1000 m, $H$=10 m)", fontsize=8.2)
ax.grid(True, which="both", alpha=0.22)
ax.legend(fontsize=5.7, frameon=False, loc="best")

fig.text(0.5, -0.02, "Reduced-order model: no new measurements; plateau extrapolation after 1800 s; illustrative scenarios.",
         ha="center", fontsize=5.8, color="0.35")
fig.savefig(FIG / "phase25_t1_two_way_regime.png", dpi=300)
plt.close(fig)
print("wrote phase25 figure")
