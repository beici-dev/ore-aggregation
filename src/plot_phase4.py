"""Phase 4 DLVO-coupled viability maps."""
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

df = pd.read_csv(RES / "phase4_viability_map.csv")
piv_ret = df.pivot_table(index="psi_mV", columns="ionic_strength_M", values="retained_fraction")
piv_y = df.pivot_table(index="psi_mV", columns="ionic_strength_M", values="downstream_half_yield")
X, Y = np.meshgrid(piv_ret.columns.values, piv_ret.index.values)

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
for ax, Z, title, cbl in [
    (axes[0], piv_ret.values, "(a) Total retention", "retained fraction"),
    (axes[1], piv_y.values, "(b) Downstream-half yield", "downstream yield"),
]:
    im = ax.pcolormesh(X, Y, Z, shading="auto", cmap="viridis", vmin=0, vmax=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("ionic strength (M)")
    ax.set_ylabel("surface potential magnitude (mV)")
    ax.set_title(title, fontsize=8.5)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label(cbl, fontsize=7)
    cb.ax.tick_params(labelsize=6)
fig.savefig(FIG / "phase4_viability.png", dpi=300)
plt.close(fig)
print("wrote phase4 figure")
