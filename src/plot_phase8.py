"""Phase 8 figure: one-at-a-time parameter sensitivity and bin-resolution audit."""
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

opt = pd.read_csv(RES / "phase8_optima.csv")
conv = pd.read_csv(RES / "phase8_resolution_convergence.csv")
labels = {
    "baseline": "baseline",
    "alpha_0.1": r"$\alpha$=0.1",
    "alpha_0.3": r"$\alpha$=0.3",
    "C0_1mgL": "$C_0$=1 mg/L",
    "C0_3mgL": "$C_0$=3 mg/L",
    "C0_30mgL": "$C_0$=30 mg/L",
    "H_0.1mm": "$H$=0.1 mm",
    "H_10mm": "$H$=10 mm",
    "G_10": "$G$=10 s$^{-1}$",
    "G_1000": "$G$=1000 s$^{-1}$",
}
sel = opt[~opt.case.str.startswith("n_bins_")].copy()
sel["label"] = sel.case.map(labels)
sel = sel.iloc[::-1].reset_index(drop=True)
y = np.arange(len(sel))
base = opt[opt.case == "baseline"].iloc[0]

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

ax = axes[0, 0]
colors = [COLORS[0] if case == "baseline" else COLORS[2] for case in sel.case]
ax.hlines(y, 1e3, sel.best_T_eff_s, color="0.8", lw=0.8)
ax.scatter(sel.best_T_eff_s, y, c=colors, s=22, zorder=3)
ax.axvline(base.best_T_eff_s, color="0.4", ls="--", lw=0.8)
ax.set_yticks(y)
ax.set_yticklabels(sel.label, fontsize=6.2)
ax.set_xscale("log")
ax.set_xlim(1e3, 3e4)
ax.set_xlabel("optimal $T_{\\mathrm{eff}}$ (s)")
ax.set_title("(a) Optimal fast-path transit time", fontsize=8.5)
ax.grid(True, which="both", axis="x", alpha=0.22)

ax = axes[0, 1]
for yi, row in sel.iterrows():
    ax.plot([row.acceleration_min, row.acceleration_max], [yi, yi],
            color=COLORS[0] if row.case == "baseline" else COLORS[1], lw=1.4)
    ax.plot([row.acceleration_min, row.acceleration_max], [yi, yi], "|", color="0.25", ms=5)
ax.set_yticks(y)
ax.set_yticklabels(sel.label, fontsize=6.2)
ax.set_xscale("log")
ax.set_xlim(5e5, 3e8)
ax.set_xlabel("required acceleration factor (min–max over $\\phi$)")
ax.set_title("(b) Acceleration requirement across OAT cases", fontsize=8.5)
ax.grid(True, which="both", axis="x", alpha=0.22)

ax = axes[1, 0]
ax.plot(conv.n_bins, conv.downstream_half_yield, marker="o", ms=3.5, lw=1.2,
        color=COLORS[2])
ax.axvline(48, color="0.5", ls=":", lw=0.8)
ax.set_xlabel("number of sectional bins $n_{\\mathrm{bins}}$")
ax.set_ylabel("downstream-half yield")
ax.set_title("(c) Yield vs bin resolution at baseline point", fontsize=8.5)
ax.grid(True, alpha=0.22)

ax = axes[1, 1]
ax.plot(conv.n_bins, conv.downstream_half_fraction_of_deposit, marker="s", ms=3.5,
        lw=1.2, color=COLORS[3])
ax.axvline(48, color="0.5", ls=":", lw=0.8)
ax.set_xlabel("number of sectional bins $n_{\\mathrm{bins}}$")
ax.set_ylabel("downstream half share of deposit")
ax.set_title("(d) Localization share vs bin resolution", fontsize=8.5)
ax.grid(True, alpha=0.22)

fig.savefig(FIG / "phase8_sensitivity.png", dpi=300)
plt.close(fig)
print("wrote phase8 figure")
