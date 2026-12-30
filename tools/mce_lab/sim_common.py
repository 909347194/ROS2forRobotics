# -*- coding: utf-8 -*-
"""共用绘图风格：与课件的暖白纸感皮肤一致。"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG = "#FAF8F4"
INK = "#22201C"
SUB = "#7A7368"
GREEN = "#2F5D50"
ORANGE = "#C4611F"
BLUE = "#4A6FA5"
TEAL = "#3F8F6B"
FAINT = "#8A8378"
LINE = "#D8D2C8"
GRID = "#E4DED4"

PALETTE = [GREEN, ORANGE, BLUE, TEAL, FAINT]

FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.edgecolor": SUB,
    "axes.linewidth": 0.8,
    "axes.labelcolor": INK,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "xtick.color": SUB,
    "ytick.color": SUB,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "legend.fontsize": 9.2,
    "legend.frameon": False,
    "lines.linewidth": 1.8,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
})


def style_axes(ax, grid=True):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid:
        ax.grid(True, linestyle="-", linewidth=0.7, color=GRID)
        ax.set_axisbelow(True)
    return ax


def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=240, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("saved", path)
    return path
