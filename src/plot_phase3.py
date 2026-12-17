"""Phase 3 DLVO screening figure."""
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

m = pd.read_csv(RES / "phase3_dlvo_map.csv")
pr = pd.read_csv(RES / "phase3_energy_profiles.csv")

fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
ax = axes[0]
for i, (I, psi) in enumerate([(0.1, 0.0), (0.1, 40.0), (0.1, 60.0), (0.1, 80.0), (0.001, 80.0)]):
    s = pr[(pr.ionic_strength_M == I) & (pr.psi_mV == psi)].sort_values("h_nm")
    ax.plot(s["h_nm"], s["V_kT"], lw=1.4, color=COLORS[i % len(COLORS)],
            label=f"I={I:g} M, psi={psi:g} mV")
ax.set_xscale("log")
ax.set_xlim(0.15, 10)
ax.set_ylim(-4, 5)
ax.axhline(0, color="0.4", lw=0.7)
ax.set_xlabel("surface separation h (nm)")
ax.set_ylabel("total interaction energy / $k_BT$")
ax.set_title("(a) DLVO profiles, a = 5 nm, 250 °C", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="upper right")
ax.grid(True, which="both", alpha=0.25)

ax = axes[1]
piv = m.pivot_table(index="psi_mV", columns="ionic_strength_M", values="alpha")
X, Y = np.meshgrid(piv.columns.values, piv.index.values)
Z = np.log10(np.maximum(piv.values, 1e-6))
im = ax.pcolormesh(X, Y, Z, shading="auto", cmap="viridis", vmin=-3, vmax=0)
ax.set_xscale("log")
cs = ax.contour(X, Y, piv.values, levels=[0.1, 0.5], colors="white", linewidths=0.9)
ax.clabel(cs, fmt="%g", fontsize=6)
ax.set_xlabel("ionic strength (M)")
ax.set_ylabel("surface potential magnitude (mV)")
ax.set_title("(b) Attachment efficiency $\\alpha$", fontsize=8.5)
cb = fig.colorbar(im, ax=ax, pad=0.02)
cb.set_label("log$_{10}$ $\\alpha$", fontsize=7)
cb.ax.tick_params(labelsize=6)
fig.savefig(FIG / "phase3_dlvo_alpha.png", dpi=300)
plt.close(fig)
print("wrote phase3 figure")
