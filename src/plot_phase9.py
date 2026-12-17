"""Phase 9 figure: high-resolution convergence and joint LHS uncertainty audit."""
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

res = pd.read_csv(RES / "phase9_resolution_transport.csv")
lhs = pd.read_csv(RES / "phase9_lhs_samples.csv")
summary = pd.read_json(RES / "phase9_summary.json", typ="series")

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

# (a) resolution convergence
ax = axes[0, 0]
ax.plot(res.n_bins, res.downstream_half_yield, marker="o", ms=3.2, lw=1.2,
        color=COLORS[2], label="yield")
ax.plot(res.n_bins, res.downstream_half_fraction_of_deposit, marker="s", ms=3.2,
        lw=1.2, color=COLORS[3], label="downstream share")
ax.axvline(48, color="0.5", ls=":", lw=0.8)
ax.axvline(320, color="0.5", ls=":", lw=0.8)
ax.set_xscale("log")
ax.set_xticks([16, 32, 64, 128, 320])
ax.set_xticklabels(["16", "32", "64", "128", "320"])
ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_xlabel("number of sectional bins $n_{\\mathrm{bins}}$")
ax.set_ylabel("fraction")
ax.set_title("(a) Open-pass resolution convergence", fontsize=8.5)
ax.legend(fontsize=5.5, frameon=False, loc="lower right")
ax.grid(True, which="both", alpha=0.22)

# (b) LHS scatter
ax = axes[0, 1]
sc = ax.scatter(lhs.best_T_eff_s, lhs.max_yield, c=np.log10(lhs.alpha),
                cmap="viridis", s=16, edgecolors="none", alpha=0.9)
ax.set_xscale("log")
ax.axhline(0.1, color="0.5", ls=":", lw=0.8)
ax.axvline(float(summary["uq"]["T_eff_s_q50"]), color="0.5", ls="--", lw=0.8)
ax.set_xlabel("optimal $T_{\\mathrm{eff}}$ (s)")
ax.set_ylabel("max downstream-half yield")
ax.set_title("(b) Joint LHS: optimal time vs yield", fontsize=8.5)
cb = fig.colorbar(sc, ax=ax, pad=0.02)
cb.set_label("$\\log_{10}\\alpha$", fontsize=6.5)
cb.ax.tick_params(labelsize=6)
ax.grid(True, which="both", alpha=0.22)

# (c) acceleration lower bound distribution
ax = axes[1, 0]
logA = np.log10(lhs.acceleration_min)
ax.hist(logA, bins=12, color=COLORS[0], alpha=0.8, edgecolor="white")
for xv, lab in [(5, "$10^5$"), (6, "$10^6$"), (7, "$10^7$")]:
    ax.axvline(xv, color="0.35", ls="--", lw=0.8)
ax.set_xlabel("$\\log_{10}$ required acceleration (lower bound)")
ax.set_ylabel("LHS samples")
ax.set_title("(c) Minimum channelization factor distribution", fontsize=8.5)
ax.grid(True, alpha=0.22)

# (d) gain over steady at T=562 s
ax = axes[1, 1]
ax.hist(lhs.delta_vs_steady, bins=12, color=COLORS[1], alpha=0.85, edgecolor="white")
ax.axvline(0.0, color="0.3", ls="--", lw=0.8)
ax.set_xlabel("optimal yield $-$ steady yield at $T$=562 s")
ax.set_ylabel("LHS samples")
ax.set_title("(d) Open-pass gain over matching steady case", fontsize=8.5)
ax.grid(True, alpha=0.22)

fig.savefig(FIG / "phase9_uq.png", dpi=300)
plt.close(fig)
print("wrote phase9 figure")
