"""Phase 20 figure: tailored isotope/sedimentology opportunity dot plot."""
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

s = json.loads((RES / "phase20_summary.json").read_text(encoding="utf-8"))
labels = {
    "T1": "Colloidal sulfide fallout (sediment-hosted base metals)",
    "T2": "Nonclassical sulfide growth isotope fractionation",
    "T3": "Clumped isotopes + particle attachment (carbonates)",
    "T4": "Ag2S nanoparticle diagenesis + Ag isotopes",
    "T5": "REE claystone nanoparticle aggregation",
    "T6": "Lacustrine / geothermal colloidal metal archive",
    "T7": "Metal isotopes of particulate shuttle to euxinic sediments",
    "T8": "Microbial vs colloidal Ag enrichment (Burgess Shale-type)",
}
order = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"]
by_id = {p["idea_id"]: p for p in s["portfolio"]}
fig, ax = plt.subplots(figsize=(7.4, 4.6), constrained_layout=True)
for i, iid in enumerate(order):
    y = len(order) - 1 - i
    p = by_id[iid]
    sc = p["scores"]
    ni = (sc["novelty"] + sc["impact"]) / 2.0
    fe = sc["feasibility"]
    ax.plot([fe, ni], [y, y], color="0.78", lw=1.0, zorder=1)
    ax.scatter([ni], [y + 0.11], marker="o", s=70, color="#0173B2", edgecolor="0.15", zorder=3)
    ax.scatter([fe], [y - 0.11], marker="s", s=60, color="#029E73", edgecolor="0.15", zorder=3)
    tier = "near-term" if p["tier"] == "near_term_pilot" else "high-risk"
    ax.text(5.18, y, f"{tier}; fit {p['fit_to_profile']}/5", fontsize=6.3, va="center", color="0.35")
ax.set_yticks(range(len(order))[::-1])
ax.set_yticklabels([f"{iid}  {labels[iid]}" for iid in order], fontsize=7.0)
ax.set_xlim(1.5, 6.0)
ax.set_xticks([2, 3, 4, 5])
ax.set_ylim(-0.65, len(order) + 0.95)
ax.set_xlabel("Internal heuristic score (1-5; subjective pre-screening only)")
ax.set_title("Tailored opportunities: isotope geochemistry + sedimentology + ore deposits\n"
             "Internal heuristic pre-screening only; not peer-review or journal-level assessment",
             fontsize=8.5)
ax.grid(True, axis="x", alpha=0.22)
ax.text(0.01, 0.985, "Blue circle = mean novelty/impact; green square = near-term feasibility",
        transform=ax.transAxes, fontsize=6.3, va="top", color="0.35")
fig.savefig(FIG / "phase20_isotope_sediment_opportunities.png", dpi=300)
plt.close(fig)
print("wrote phase20 figure")
