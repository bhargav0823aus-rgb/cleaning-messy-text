"""Draw the results chart."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GREEN, PURPLE, GREY = "#2563a8", "#c2571a", "#2e7d4f", "#7b4aa3", "#8a8a8a"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "figure.dpi": 150})


def main():
    m = json.loads(Path("results/metrics.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(9, 2.6))
    for ax, key, title in zip(axes, ("words", "sentences"), ("Finding the words", "Finding the sentences")):
        rows = list(m[key].items())[::-1]
        bars = ax.barh([k for k, _ in rows], [v["f1"] for _, v in rows], color=[BLUE, GREY], height=0.55)
        ax.bar_label(bars, fmt="%.3f", padding=4)
        ax.set(title=title, xlim=(0, 1.12), xlabel="F1 against splits made by people")
    fig.tight_layout()
    fig.savefig("results/scores.png")


if __name__ == "__main__":
    main()
