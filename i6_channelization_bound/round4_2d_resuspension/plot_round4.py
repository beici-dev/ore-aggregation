"""Figure for round 4: 2-D Darcy field + resuspension pilot."""
from __future__ import annotations

import math
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.sparse.linalg as spla
import scienceplots

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
FIG = HERE / "figures"
FIG.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
import darcy_valve as dv  # noqa: E402

plt.style.use(["science", "no-latex"])
plt.rcParams.update({
    "font.size": 7.4, "axes.titlesize": 8.4, "axes.labelsize": 7.4,
    "xtick.labelsize": 6.8, "ytick.labelsize": 6.8, "legend.fontsize": 5.9,
})
COLORS = {2.0: "#0F4D92", 3.0: "#973F4E"}

# ---- reproduce Darcy field for panel (a) ----
g = dv.make_grid(h=100.0)
m = dv.fault_mask(g, dip=60.0, width=300.0)
k_open = np.full(m.shape, dv.K_BG); k_open[m] = 1000.0 * dv.K_BG
A, _ = dv.assemble(g, k_open)
q0 = 0.5 / dv.MMYR
src = np.zeros((g["nz"], g["nx"])); src[-1, :] = q0 * g["h"]
p = spla.spsolve(A.tocsc(), src.ravel()).reshape(g["nz"], g["nx"])
qh = dv.harm(k_open[:, :-1], k_open[:, 1:]) / dv.MU
qv = dv.harm(k_open[:-1, :], k_open[1:, :]) / dv.MU
h, nx, nz = g["h"], g["nx"], g["nz"]
qx = qh * (p[:, :-1] - p[:, 1:]) / h
wz = qv * (p[1:, :] - p[:-1, :]) / h
jm = nz // 2
mid_cols = m[jm - 1, :] | m[jm, :]
qmid0 = float(np.abs(qv[jm - 1, mid_cols] * (p[jm, mid_cols] - p[jm - 1, mid_cols]) / h).mean())
scale = 2.506486668609249e-9 / qmid0
ux = np.zeros((nz, nx)); uy = np.zeros((nz, nx))
ux[:, 1:-1] = 0.5 * (qx[:, :-1] + qx[:, 1:]); ux[:, 0], ux[:, -1] = qx[:, 0], qx[:, -1]
uy[1:-1, :] = 0.5 * (wz[:-1, :] + wz[1:, :]); uy[0, :], uy[-1, :] = wz[0, :], wz[-1, :]
ux *= scale; uy *= scale

# ---- load results ----
stream = pd.read_csv(RES / "round4_streamlines_2d.csv")
scan = pd.read_csv(RES / "round4_lambda_scan.csv")
opt = pd.read_csv(RES / "round4_optima.csv")
lb_model = pd.read_csv(RES / "round4_L_over_b_model.csv")
nat = pd.read_csv(RES / "round4_natural_geometry.csv")

fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.0), constrained_layout=False)
fig.subplots_adjust(left=0.085, right=0.985, top=0.955, bottom=0.105,
                    wspace=0.30, hspace=0.38)

# (a) 2-D Darcy field with streamlines
ax = axes[0, 0]
xkm = (np.arange(nx) + 0.5) * h / 1000.0
ykm = (np.arange(nz) + 0.5) * h / 1000.0  # ascending height above bottom
speed = np.hypot(ux, uy)
ax.imshow(np.log10(np.maximum(speed[::-1, :], 1e-30)), extent=(0, 14, 0, 8),
          origin="lower", cmap="Blues", alpha=0.55, aspect="auto",
          interpolation="bicubic")
ax.contour(xkm, ykm, m[::-1, :].astype(float), levels=[0.5], colors="#4B5563",
           linewidths=0.6, linestyles="--")
for _, r in stream.iterrows():
    ax.plot([r.start_x_m / 1000.0, r.end_x_m / 1000.0], [0.1, 7.9],
            color="#0F4D92", lw=0.65, alpha=0.85)
ax.set_xlim(0, 14); ax.set_ylim(0, 8)
ax.set_xlabel("x (km)")
ax.set_ylabel("height above bottom (km)")
ax.set_title("(a) 2-D Darcy open-valve field and streamlines", loc="left")
ax.text(0.03, 0.04, "fault: k = 1000 $k_{bg}$ (dashed)\n"
                    "field scaled to Phase 6 $q_{mid}$",
        transform=ax.transAxes, va="bottom", ha="left", fontsize=5.8, color="#1F2937",
        bbox=dict(boxstyle="square,pad=0.22", fc="white", ec="none", alpha=0.88))

# (b) transit time vs porosity and I6 optimal window
ax = axes[0, 1]
phis = np.array([0.005, 0.01, 0.02, 0.05, 0.1])
for phi in phis:
    T = stream["T_ref_s_phi0.05"].to_numpy() * phi / 0.05
    ax.plot([phi, phi], [T.min(), T.max()], color="#6B7280", lw=0.8)
    ax.scatter(np.full_like(T, phi), T, s=5, color="#0F4D92", zorder=3, linewidths=0)
ax.axhspan(951.3, 1.046e7, color="#F3E2B6", alpha=0.7, zorder=0)
ax.text(0.0052, 1.4e6, "I6 optimal $T_{eff}$ window", fontsize=5.9, color="#7A4B08",
        bbox=dict(boxstyle="square,pad=0.18", fc="#F5E6C4", ec="none", alpha=0.95))
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.004, 0.13); ax.set_ylim(3e2, 1e12)
ax.set_xticks(phis); ax.set_xticklabels(["0.005", "0.01", "0.02", "0.05", "0.1"])
ax.set_xlabel("effective porosity $\\phi$")
ax.set_ylabel("mean-flux transit time $T_{2D}$ (s)")
ax.set_title("(b) 2-D Darcy transit time vs I6 window", loc="left")
ax.grid(True, axis="y", which="major", color="#D9DEE5", lw=0.45)
ax.set_axisbelow(True)

# (c) downstream-half yield vs lambda
ax = axes[1, 0]
alpha_show = 0.0705
for df in [2.0, 3.0]:
    for phi, ls in [(0.005, "-"), (0.05, "--")]:
        sub = scan[(scan.alpha == alpha_show) & (scan.Df == df) & (scan.phi == phi)]
        sub = sub[sub["lambda_m-1"] >= 1e-12]
        sub = sub.groupby("lambda_m-1", as_index=False)["mean_y_down"].mean().sort_values("lambda_m-1")
        ax.plot(sub["lambda_m-1"], sub["mean_y_down"], color=COLORS[df], ls=ls, lw=1.0,
                label=f"$D_f$={df:g}, $\\phi$={phi:g}")
ax.axhline(0.10, color="#4B5563", ls=(0, (4, 3)), lw=0.8)
ax.text(1e-5, 0.108, "target 0.10", fontsize=5.9, color="#374151",
        ha="right", va="bottom")
ax.set_xscale("log")
ax.set_xlim(1e-12, 1e-4); ax.set_ylim(0, 0.25)
ax.set_xlabel("$\\lambda = f_{perm}/H$ (m$^{-1}$)")
ax.set_ylabel("downstream-half yield")
ax.set_title("(c) Resuspension shift of deposition window", loc="left")
ax.legend(frameon=False, loc="upper left", ncol=2, handlelength=1.6)
ax.grid(False)
ax.text(3e-5, 0.242, "no resuspension: $Y<10^{-10}$",
        ha="right", va="top", fontsize=5.9, color="#4B5563")

# (d) L/b model vs natural epithermal geometries
ax = axes[1, 1]
ax.fill_between(lb_model["G_s-1"], lb_model["Lb_min"], lb_model["Lb_max"],
                color="#CFE0F2", edgecolor="none", label="I6 model (baseline, min-max)")
ax.axhspan(2e3, 5.5e5, color="#F3E2B6", alpha=0.65, zorder=0)
ax.axhspan(4e1, 5e3, color="#D5EBEA", alpha=0.75, zorder=0)
label_box = dict(boxstyle="square,pad=0.18", fc="white", ec="none", alpha=0.78)
ax.text(0.12, 3.5e5, "narrow bonanza veins\nL/b ~ 2e4-5e5\n(Poshan/El Hilo widths;\nborrowed lengths)", fontsize=5.5, color="#7A4B08", va="top", bbox=label_box)
ax.text(0.12, 1.4e3, "wide epithermal veins\nL/b ~ 40-5e3\n(Caylloma/Osilo)", fontsize=5.5, color="#0F5F5F", va="top", bbox=label_box)
ax.axvline(1254.96, color="#973F4E", ls=":", lw=0.9)
ax.text(1.08e3, 1.25e8, "baseline\nG=1255", fontsize=5.5, color="#973F4E", ha="right", va="bottom")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.08, 1.5e4); ax.set_ylim(4e1, 2e9)
ax.set_xlabel("open-phase shear rate $G$ (s$^{-1}$)")
ax.set_ylabel("$L^*/b$")
ax.set_title("(d) Length-to-aperture criterion vs nature", loc="left")
ax.grid(False)

fig.text(0.085, 0.020,
         "Exploratory reduced-order pilot (2-D Darcy field scaled to Phase 6 q_mid; capped 48-bin aggregation; "
         "steady local deposition/resuspension balance; not a natural-deposit calibration).",
         fontsize=5.7, color="#4B5563", ha="left")
fig.savefig(FIG / "round4_2d_resuspension.png", dpi=300)
fig.savefig(FIG / "round4_2d_resuspension.pdf")
plt.close(fig)
print("wrote", FIG / "round4_2d_resuspension.png")
