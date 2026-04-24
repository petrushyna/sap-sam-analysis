from __future__ import annotations
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.figure import Figure

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))
from sapsam.constants import COLORS_SIGNAVIO_

# A4 landscape in inches
FIG_W, FIG_H = 11.69, 8.27

PALETTE = COLORS_SIGNAVIO_

TITLE_SIZE = 28
SUBTITLE_SIZE = 16
LABEL_SIZE = 11
TICK_SIZE = 10


def make_fig() -> Figure:
    """Return a blank A4-landscape figure with white background."""
    fig = plt.figure(figsize=(FIG_W, FIG_H), facecolor="white")
    return fig


def clear_axes(fig: Figure) -> None:
    """Remove all axes from figure (for text-only slides)."""
    for ax in fig.get_axes():
        ax.set_visible(False)


def style_ax(ax: plt.Axes) -> None:
    """Apply minimalist spine/tick style to an axes."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=TICK_SIZE)


def add_slide_title(fig: Figure, title: str, subtitle: str = "") -> None:
    """Add a top-aligned title and optional subtitle to a figure."""
    fig.text(0.5, 0.93, title, ha="center", va="top",
             fontsize=TITLE_SIZE, fontweight="bold", color="#333333")
    if subtitle:
        fig.text(0.5, 0.87, subtitle, ha="center", va="top",
                 fontsize=SUBTITLE_SIZE, color="#666666")


def add_footer(fig: Figure, text: str = "SAP-SAM Dataset Analysis · 2022") -> None:
    fig.text(0.5, 0.02, text, ha="center", va="bottom",
             fontsize=9, color="#999999")
