import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

from evaluation import LEVELS
from report import pct

COLORS = ["#2a78d6", "#eb6834", "#1baf7a"]
TOKEN_COLORS = {"input": "#cfcdc4", "output": "#85837b", "thinking": "#3d3c39"}

plt.rcParams.update({
    "font.size": 12,
    "axes.titlesize": 16,
    "axes.titleweight": "bold",
    "axes.titlepad": 16,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": "#e4e3df",
    "axes.axisbelow": True,
})


def num(value):
    return float("nan") if value is None else value


def percent_axis(ax):
    ax.set_ylim(0, 1.1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))


def accuracy_chart(ax, summary):
    names = [s["technique"] for s in summary]
    bars = ax.bar(names, [num(s["accuracy"]) for s in summary], width=0.5, color=COLORS)
    ax.bar_label(bars, labels=[pct(s["accuracy"]) for s in summary], padding=4)
    percent_axis(ax)
    ax.set_title("Accuracy by prompting technique")
    ax.set_ylabel("Correct answers")


def tokens_chart(ax, summary):
    names = [s["technique"] for s in summary]
    bottom = [0] * len(summary)
    for kind, color in TOKEN_COLORS.items():
        values = [s[kind] for s in summary]
        if not any(values):
            continue
        ax.bar(names, values, width=0.5, bottom=bottom, label=kind.capitalize(), color=color)
        bottom = [b + v for b, v in zip(bottom, values)]
    for x, total in enumerate(bottom):
        ax.annotate(f"{total:.0f}", (x, total), xytext=(0, 4), textcoords="offset points", ha="center", fontweight="bold")
    ax.set_ylim(0, max(bottom) * 1.18 or 1)
    ax.set_title("Average tokens per request (cost)")
    ax.set_ylabel("Tokens")
    ax.legend(frameon=False, loc="upper left")


def difficulty_chart(ax, summary):
    width = 0.25
    for i, s in enumerate(summary):
        x = [n + (i - 1) * width for n in range(len(LEVELS))]
        ax.bar(x, [num(s["by_level"][level]) for level in LEVELS], width=width, label=s["technique"], color=COLORS[i])
    ax.set_xticks(range(len(LEVELS)), [level.capitalize() for level in LEVELS])
    percent_axis(ax)
    ax.set_title("Accuracy by difficulty")
    ax.set_ylabel("Correct answers")
    ax.legend(frameon=False, ncols=3, loc="upper center", bbox_to_anchor=(0.5, -0.08))


def cost_chart(ax, summary):
    ax.grid(True, axis="both")
    for i, s in enumerate(summary):
        if s["accuracy"] is None:
            continue
        ax.scatter(s["cost_1k"], s["accuracy"], s=160, color=COLORS[i], zorder=3)
        ax.annotate(s["technique"], (s["cost_1k"], s["accuracy"]), xytext=(10, 8), textcoords="offset points")
    percent_axis(ax)
    ax.set_xlim(0, max(s["cost_1k"] for s in summary) * 1.3 or 1)
    ax.xaxis.set_major_formatter(StrMethodFormatter("${x:.3f}"))
    ax.set_title("Cost vs accuracy (top-left is best value)")
    ax.set_xlabel("Cost per 1,000 requests")
    ax.set_ylabel("Accuracy")


def value_chart(ax, summary):
    ax.grid(True, axis="x")
    ax.grid(False, axis="y")
    rows = [(s["accuracy"] * 100 / s["cost_1k"], COLORS[i], s["technique"])
            for i, s in enumerate(summary) if s["accuracy"] is not None and s["cost_1k"]]
    rows.sort()
    bars = ax.barh([r[2] for r in rows], [r[0] for r in rows], height=0.5, color=[r[1] for r in rows])
    ax.bar_label(bars, labels=[f"{r[0]:.0f}" for r in rows], padding=4)
    ax.set_xlim(0, max((r[0] for r in rows), default=1) * 1.15)
    ax.set_title("Accuracy per dollar (higher is better value)")
    ax.set_xlabel("Accuracy points per $1 spent on 1,000 requests")


CHARTS = {
    "1_accuracy_by_technique": accuracy_chart,
    "2_tokens_by_technique": tokens_chart,
    "3_accuracy_by_difficulty": difficulty_chart,
    "4_cost_vs_accuracy": cost_chart,
    "5_accuracy_per_dollar": value_chart,
}


def draw_charts(summary, subtitle, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, draw in CHARTS.items():
        fig, ax = plt.subplots(figsize=(10, 6.5), dpi=150)
        draw(ax, summary)
        fig.text(0.99, 0.01, subtitle, ha="right", va="bottom", fontsize=9, color="gray")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(folder / f"{name}.png")
        plt.close(fig)
