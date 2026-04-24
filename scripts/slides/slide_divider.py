from __future__ import annotations
from matplotlib.figure import Figure
from scripts.slides.renderer import make_fig, add_footer, PALETTE, TITLE_SIZE, SUBTITLE_SIZE


def render(data) -> Figure:
    fig = make_fig()
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axhspan(0.44, 0.56, color=PALETTE[0], alpha=0.12)
    ax.axis("off")

    fig.text(0.5, 0.52, "Deep Dive",
             ha="center", va="center", fontsize=TITLE_SIZE + 4,
             fontweight="bold", color="#333333")
    fig.text(0.5, 0.44, "Top 3 Organizations — Business Area Breakdown",
             ha="center", va="center", fontsize=SUBTITLE_SIZE, color="#555555")
    add_footer(fig)
    return fig
