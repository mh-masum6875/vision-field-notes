"""Helpers for the January 2027 measured posts: load result files and draw the two chart types they use."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from style import C, INK2, save

RESULTS = Path(__file__).resolve().parents[1] / "bench" / "results_month"


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def bars(file, labels, series, ylabel, title, fmt="{:.2f}", ylim=None, rotate=0):
    """series: list of (legend label, values). One series draws no legend."""
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    w = 0.8 / len(series)
    for i, (label, vals) in enumerate(series):
        xs = [k + (i - (len(series) - 1) / 2) * w for k in range(len(labels))]
        ax.bar(xs, vals, w * 0.92, color=C[i], label=label)
        if len(labels) * len(series) <= 24:
            for x, v in zip(xs, vals):
                ax.text(x, v, fmt.format(v), ha="center", va="bottom", fontsize=9, color=INK2)
    ax.set_xticks(range(len(labels)), labels, rotation=rotate, ha="right" if rotate else "center")
    ax.grid(axis="x", visible=False)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if ylim:
        ax.set_ylim(*ylim)
    else:
        ax.margins(y=0.14)
    if len(series) > 1:
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1 - (0.1 if rotate else 0)), ncol=min(3, len(series)))
    save(fig, file)


def lines(file, x, series, xlabel, ylabel, title, ylim=None):
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    for i, (label, vals) in enumerate(series):
        ax.plot(x, vals, marker="o", color=C[i], label=label)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if ylim:
        ax.set_ylim(*ylim)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=min(3, len(series)))
    save(fig, file)
