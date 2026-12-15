"""Phase 19 figure: internal heuristic map of research-opportunity portfolio."""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scienceplots

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"
plt.style.use(["science", "no-latex"])

s = json.loads((RES / "phase19_summary.json").read_text(encoding="utf-8"))
labels = {
    "I1": "Colloidal chronometry",
    "I2": "Self-clogging fault valves",
    "I3": "Porosity paradox",
    "I4": "Ag isotope fingerprint",
    "I5": "Boiling-bubble flotation",
    "I6": "Minimum-channelization bound",
    "I7": "Aperture chromatography",
    "I8": "Silica-armored colloids",
}
colors = {"near_term_pilot": "#0173B2", "high_risk_high_reward": "#DE8F05"}
fig, ax = plt.subplots(figsize=(7.0, 4.3), constrained_layout=True)
# deterministic slight jitter for legibility only
jy = {"I1": 0.0, "I2": 0.06, "I3": -0.05, "I4": 0.05, "I5": -0.06,
      "I6": 0.03, "I7": -0.06, "I8": 0.05}
jx = {"I1": 0.0, "I2": 0.05, "I3": -0.05, "I4": 0.04, "I5": -0.04,
      "I6": 0.0, "I7": 0.05, "I8": -0.05}
text_pos = {
    "I1": (0.08, 0.03, "left"),
    "I2": (0.08, 0.07, "left"),
    "I3": (-0.12, 0.12, "right"),
    "I4": (0.08, 0.05, "left"),
    "I5": (0.08, -0.02, "left"),
    "I6": (-0.12, 0.12, "right"),
    "I7": (0.08, -0.12, "left"),
    "I8": (0.08, 0.03, "left"),
}
for p in s["portfolio"]:
    iid = p["idea_id"]
    sc = p["scores"]
    x = sc["feasibility"] + jx.get(iid, 0.0)
    y = (sc["novelty"] + sc["impact"]) / 2.0 + jy.get(iid, 0.0)
    ax.scatter([x], [y], s=110, color=colors[p["tier"]], edgecolor="0.15", zorder=3)
    dx, dy, ha = text_pos[iid]
    ax.text(x + dx, y + dy, f"{iid}  {labels[iid]}", fontsize=6.8, va="center", ha=ha)
ax.set_xlim(0.8, 5.8)
ax.set_ylim(3.5, 5.45)
ax.set_xticks([1, 2, 3, 4, 5])
ax.set_yticks([3.5, 4, 4.5, 5, 5.5])
ax.set_xlabel("Internal near-term feasibility score (1-5; subjective)")
ax.set_ylabel("Mean novelty/impact score (1-5; subjective)")
ax.set_title("Research-opportunity portfolio: internal pre-screening only", fontsize=9)
ax.grid(True, alpha=0.22)
handles = [plt.Line2D([0], [0], marker="o", ls="", ms=7, color=colors["near_term_pilot"],
                      markeredgecolor="0.15", label="Near-term pilot"),
           plt.Line2D([0], [0], marker="o", ls="", ms=7, color=colors["high_risk_high_reward"],
                      markeredgecolor="0.15", label="High-risk / high-reward")]
ax.legend(handles=handles, fontsize=7, frameon=False, loc="lower left")
ax.text(0.99, 0.02, "Scores are project-internal heuristics, not peer-review or\njournal-level assessments. Positions slightly jittered.",
        transform=ax.transAxes, fontsize=5.8, ha="right", va="bottom", color="0.35")
fig.savefig(FIG / "phase19_opportunity_map.png", dpi=300)
plt.close(fig)
print("wrote phase19 figure")
