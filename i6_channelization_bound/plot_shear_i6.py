"""Figure for the round-3 I6 shear / path-length scan."""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scienceplots

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)
plt.style.use(["science", "no-latex"])
plt.rcParams.update({
    "font.size": 7.4,
    "axes.titlesize": 8.4,
    "axes.labelsize": 7.4,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.0,
})

m = pd.read_csv(RES / "pilot_i6_shear_peaks.csv")
fits = json.loads((RES / "pilot_i6_shear_fits.json").read_text(encoding="utf-8"))
COLORS = {2.0: "#0F4D92", 3.0: "#973F4E"}
MARKERS = {2.26e-4: "o", 0.0705: "s", 1.0: "^"}
ALPHA_LABEL = {2.26e-4: "$2.26\\times10^{-4}$", 0.0705: "0.0705", 1.0: "1.0"}

base = m[~((m["C0_mg_L"] == 1.0) & (m["H_m"] == 1e-2))].copy()
base["curve"] = (base["Df"].astype(str) + "_a" + base["alpha"].astype(str)
                 + "_H" + base["H_m"].astype(str))
ref = base[np.isclose(base["G_s-1"], 0.1)].groupby("curve").agg(
    tau0=("tau_opt", "first")).reset_index()
base = base.merge(ref, on="curve")
base["R"] = base["tau_opt"] / base["tau0"]
base["X"] = base["Gamma"] * base["tau0"]

fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.7), constrained_layout=False)
fig.subplots_adjust(left=0.085, right=0.985, top=0.965, bottom=0.115,
                    wspace=0.29, hspace=0.35)

# (a) shear reduction master curve
ax = axes[0, 0]
for df in [2.0, 3.0]:
    sub = base[base["Df"] == df]
    for alpha in [2.26e-4, 0.0705, 1.0]:
        s = sub[np.isclose(sub["alpha"], alpha)]
        ax.scatter(s["X"], s["R"], s=8.0, color=COLORS[df],
                   marker=MARKERS[alpha], alpha=0.82, linewidths=0, zorder=3)
xr = np.logspace(-6, 3.2, 300)
sf = fits["shear_reduction"]
pred = 1.0 / (1.0 + (xr / sf["Xc"]) ** sf["q"])
ax.plot(xr, pred, color="#111827", lw=1.2, zorder=2)
ax.set_xscale("log")
ax.set_xlim(2e-7, 1.5e3)
ax.set_ylim(0.0, 1.05)
ax.set_xlabel("$X = \\Gamma\\,\\tau_{\\mathrm{opt},0}$")
ax.set_ylabel("$\\tau_{\\mathrm{opt}}(\\Gamma) / \\tau_{\\mathrm{opt},0}$")
ax.set_title("(a) Shear reduction master curve", loc="left")
ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)
ax.text(0.03, 0.08,
        "$R = [1+(X/X_c)^q]^{-1}$\n"
        f"$X_c$={sf['Xc']:.2f}, $q$={sf['q']:.2f}\n"
        f"$R^2$={sf['R2']:.3f} (72 points)",
        transform=ax.transAxes, fontsize=5.9, color="#1F2937", va="bottom")
# compact colour legend
from matplotlib.lines import Line2D
handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS[df],
                  markeredgecolor="none", markersize=4.2, label=f"$D_f$={df:g}")
           for df in [2.0, 3.0]]
ax.legend(handles=handles, frameon=False, loc="lower left",
          bbox_to_anchor=(0.02, 0.42), handletextpad=0.2)

# baseline curves for panels b and c
baseline = m[(m["C0_mg_L"] == 10.0) & (m["H_m"] == 1e-3)].copy()

# (b) peak yield vs G
ax = axes[0, 1]
for df in [2.0, 3.0]:
    for alpha in [2.26e-4, 0.0705, 1.0]:
        s = baseline[(baseline["Df"] == df) &
                     np.isclose(baseline["alpha"], alpha)].sort_values("G_s-1")
        ax.plot(s["G_s-1"], s["y_max"], color=COLORS[df], marker=MARKERS[alpha],
                ms=3.2, lw=1.0, alpha=0.9)
ax.set_xscale("log")
ax.set_ylim(0.27, 0.65)
ax.set_xlabel("open-phase shear rate $G$ (s$^{-1}$)")
ax.set_ylabel("peak downstream-half yield $Y_{\\max}$")
ax.set_title("(b) Shear effect on peak yield", loc="left")
ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)
ax.text(0.98, 0.04, "baseline $C_0$=10 mg/L, $H$=1 mm",
        transform=ax.transAxes, ha="right", fontsize=5.9, color="#374151")

# (c) required length-to-aperture ratio
ax = axes[1, 0]
for df in [2.0, 3.0]:
    for alpha in [2.26e-4, 0.0705, 1.0]:
        s = baseline[(baseline["Df"] == df) &
                     np.isclose(baseline["alpha"], alpha)].sort_values("G_s-1")
        ax.plot(s["G_s-1"], s["L_over_b"], color=COLORS[df],
                marker=MARKERS[alpha], ms=3.2, lw=1.0, alpha=0.9)
for yv, lab in [(1e4, "$L$=10 m"), (1e5, "$L$=100 m"),
                (1e6, "$L$=1 km"), (1e7, "$L$=10 km")]:
    ax.axhline(yv, color="#9CA3AF", ls=(0, (3, 3)), lw=0.65, zorder=0)
    ax.text(0.115, yv * 1.12, lab, fontsize=5.5, color="#4B5563",
            ha="left", va="bottom",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.9))
ax.text(0.115, 3.2e7, "for $b$=1 mm:", fontsize=5.5, color="#4B5563", ha="left")
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("open-phase shear rate $G$ (s$^{-1}$)")
ax.set_ylabel("required $L^*/b = G\\,t_{\\mathrm{opt}}^*$")
ax.set_title("(c) Length-to-aperture requirement", loc="left")
ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)

# (d) same-Pi_H invariance under varying G
ax = axes[1, 1]
a = m[(m["C0_mg_L"] == 10.0) & (m["H_m"] == 1e-3)]
b = m[(m["C0_mg_L"] == 1.0) & (m["H_m"] == 1e-2)]
d = pd.merge(a, b, on=["G_s-1", "alpha", "Df"], suffixes=("_a", "_b"))
for df in [2.0, 3.0]:
    sub = d[d["Df"] == df]
    ax.scatter(sub["tau_opt_a"], sub["tau_opt_b"], s=10.0, color=COLORS[df],
               marker="o", alpha=0.85, linewidths=0, zorder=3)
lims = [600, 1.4e7]
ax.plot(lims, lims, color="#111827", lw=0.8, zorder=1)
ax.plot(lims, [v * 1.05 for v in lims], color="#6B7280", ls=(0, (3, 3)),
        lw=0.7, zorder=1)
ax.plot(lims, [v / 1.05 for v in lims], color="#6B7280", ls=(0, (3, 3)),
        lw=0.7, zorder=1)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(lims)
ax.set_ylim(lims)
ax.set_xlabel("$\\tau_{\\mathrm{opt}}$: $C_0$=10 mg/L, $H$=1 mm")
ax.set_ylabel("$\\tau_{\\mathrm{opt}}$: $C_0$=1 mg/L, $H$=10 mm")
ax.set_title("(d) Same-$\\Pi_H$ invariance across $G$", loc="left")
ax.grid(True, which="major", color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)
inv = fits["same_PiH_invariance"]
ax.text(0.04, 0.93,
        f"{inv['n_pairs']} pairs; max ratio {inv['max_tau_ratio']:.3f}\n"
        f"max $\\Delta Y_{{\\max}}$ = {inv['max_y_abs_diff']:.4f}",
        transform=ax.transAxes, fontsize=5.8, color="#1F2937", va="top")

# combined marker legend for panels b/c
handles_alpha = [Line2D([0], [0], marker=MARKERS[a], color="#374151",
                        markerfacecolor="#374151", markersize=3.4, lw=0.8,
                        label=f"$\\alpha$={ALPHA_LABEL[a]}") for a in [2.26e-4, 0.0705, 1.0]]
axes[0, 1].legend(handles=handles_alpha, frameon=False, loc="upper left",
                  handletextpad=0.3, borderaxespad=0.2)

fig.text(0.085, 0.020,
         "Exploratory 108-combination shear scan (uncalibrated 1-D plug-flow model); "
         "$L^*/b$ mapping assumes simple shear $G=u/b$; not a natural-deposit prediction.",
         fontsize=5.8, color="#4B5563", ha="left")

fig.savefig(FIG / "i6_shear_length.png", dpi=300)
fig.savefig(FIG / "i6_shear_length.pdf")
plt.close(fig)
print("wrote", FIG / "i6_shear_length.png")
