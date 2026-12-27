"""Regenerate Final Report figures from retained measurements (requires matplotlib)."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT / "measurements/results.json").read_text())
labels = ["Baseline", "Array\nAPIs", "Object/Value\nAPIs", "String\nserialization", "Deep\ncopy"]
metrics = [("Line", "LH", "LF", 92, "#2267ac"),
           ("Function", "FNH", "FNF", 98, "#23856b"),
           ("Branch", "BRH", "BRF", 85, "#a64b20")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "svg.fonttype": "none", "svg.hashsalt": "parson-issue7"})
fig, axes = plt.subplots(1, 3, figsize=(15, 5.3), sharey=True)
for ax, (name, hit, total, goal, color) in zip(axes, metrics):
    values = [100 * r["coverage"][hit] / r["coverage"][total] for r in rows]
    ax.plot(range(5), values, marker="o", color=color, linewidth=2.5, markersize=7)
    ax.axhline(goal, color="#555555", linestyle="--", linewidth=1)
    ax.text(0.02, goal + 0.7, f"Goal: {goal}%", color="#555555", fontsize=10)
    for i, value in enumerate(values):
        ax.annotate(f"{value:.2f}", (i, value), xytext=(0, -17),
                    textcoords="offset points", ha="center", fontsize=10, color=color)
    ax.set_title(f"{name} coverage", fontweight="bold", color=color, pad=15)
    ax.set_xticks(range(5), labels, fontsize=9)
    ax.set_ylim(65, 104)
    ax.set_yticks(range(65, 101, 5))
    ax.grid(axis="y", color="#e4e8ec")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
axes[0].set_ylabel("Coverage (%)")
fig.suptitle("Parson coverage across five testing stages", fontsize=20, fontweight="bold", y=0.98)
fig.text(0.5, 0.88, "Same source and GCC/gcov 13.3.0 throughout | parson.c only | measured 2026-12-26",
         ha="center", color="#505b66", fontsize=11)
fig.text(0.06, 0.035, "Axes start at 65%. Branch coverage counts branches taken at least once.\n"
         "Source: measurements/results.json. Deep Copy adds ownership and lifetime checks beyond coverage gains.",
         fontsize=10, color="#505b66")
fig.subplots_adjust(top=0.75, bottom=0.23, left=0.06, right=0.985, wspace=0.15)
out = ROOT / "figures"
out.mkdir(exist_ok=True)
fig.savefig(out / "coverage-comparison.png", dpi=200, facecolor="white")
fig.savefig(out / "coverage-comparison.svg", facecolor="white", metadata={"Date": None})
plt.close(fig)
