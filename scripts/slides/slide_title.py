from __future__ import annotations
from matplotlib.figure import Figure
from scripts.slides.renderer import make_fig, add_footer, TITLE_SIZE, SUBTITLE_SIZE


def render(data) -> Figure:
    fig = make_fig()
    fig.text(0.5, 0.55, "BPMN Model Analysis",
             ha="center", va="center", fontsize=TITLE_SIZE + 8,
             fontweight="bold", color="#333333")
    fig.text(0.5, 0.44, "SAP Signavio Academic Models Dataset",
             ha="center", va="center", fontsize=SUBTITLE_SIZE + 2, color="#555555")
    fig.text(0.5, 0.36, "Organization Statistics · Business Area Breakdown · Top 3 Organizations",
             ha="center", va="center", fontsize=SUBTITLE_SIZE - 2, color="#888888")
    add_footer(fig)
    return fig
