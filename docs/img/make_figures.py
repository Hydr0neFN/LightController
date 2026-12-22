"""Draws the figures in this folder from figures.json. Run: python make_figures.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))

# Palette shared by all repos. OURS = our result; STOCK = baseline.
OURS, OURS_LIGHT, OURS_PALE = "#f47230", "#f9a77e", "#fcd3be"
STOCK, STOCK_DARK = "#8c8c8c", "#555555"
BLUE, SKY, GREEN, PURPLE = "#0072b2", "#56b4e9", "#009e73", "#cc79a7"
INK, MUTED = "#222222", "#666666"

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11,
    "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTED, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": INK, "figure.dpi": 150, "savefig.dpi": 150,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "font.family": "DejaVu Sans",
})


def clean(ax, grid="x"):
    ax.grid(axis=grid, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def finish(fig, name, source, y=-0.06):
    fig.text(0.01, y, source, fontsize=8.5, color=MUTED, ha="left", va="top")
    fig.savefig(HERE / name, bbox_inches="tight", pad_inches=0.2, facecolor="white")
    plt.close(fig)


def resistor_power():
    d = D["resistor_power"]
    w = [(v - d["vdd_v"]) ** 2 / d["r_ohm"] for v in d["vbus_v"]]
    rating = d["rating_0805_w"]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = range(len(w))
    ax.bar(x, w, width=0.6, color=[OURS if p > rating else STOCK for p in w])
    for i, p in enumerate(w):
        ax.text(i, p + 0.006, f"{p:.2f} W" if p >= 0.01 else f"{p:.3f} W", ha="center", va="bottom", fontsize=10)
    ax.axhline(rating, color=STOCK_DARK, lw=1.2, ls="--")
    ax.text(-0.35, rating + 0.008, "0805 rating, 0.125 W", color=STOCK_DARK, fontsize=10)
    ax.set_xticks(list(x), [f"{v} V" for v in d["vbus_v"]])
    ax.set_xlabel("USB-PD voltage on VBUS")
    ax.set_ylim(0, max(w) * 1.15)
    ax.set_ylabel("power in the 1 kΩ resistor (W)")
    ax.set_title("From 15 V up, the 1 kΩ supply resistor is over an 0805's rating", loc="left")
    clean(ax, "y")
    finish(fig, "resistor-power.png", "Calculated: (VBUS - 3.3 V)² / 1 kΩ. Rating: Vishay CRCW0805. 2026-12.", y=-0.04)


if __name__ == "__main__":
    resistor_power()
