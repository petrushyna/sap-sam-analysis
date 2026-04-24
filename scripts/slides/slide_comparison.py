from __future__ import annotations
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from scripts.slides.renderer import (
    make_fig, style_ax, add_slide_title, add_footer, PALETTE, LABEL_SIZE
)
from scripts.slides.data_loader import AnalysisData, AREAS_ORDER


def render(data: AnalysisData) -> Figure:
    n_areas = len(AREAS_ORDER)
    n_orgs = len(data.top20)
    bar_width = 0.25
    x = np.arange(n_areas)

    fig = make_fig()
    add_slide_title(fig, "Business Area Comparison — Top 3 Organizations")
    add_footer(fig)

    ax = fig.add_axes([0.06, 0.18, 0.90, 0.64])

    for i, org in enumerate(data.top20[:3]):
        counts = [org.area_counts.get(a, 0) for a in AREAS_ORDER]
        color = PALETTE[i * 8 % len(PALETTE)]
        offset = (i - 1) * bar_width
        ax.bar(x + offset, counts, width=bar_width,
               label=f"Org #{i+1}: {str(org.org_id)[:18]}", color=color)

    ax.set_xticks(x)
    ax.set_xticklabels(AREAS_ORDER, rotation=30, ha="right", fontsize=LABEL_SIZE - 1)
    ax.set_ylabel("Number of Models", fontsize=LABEL_SIZE)
    ax.legend(fontsize=LABEL_SIZE - 1, loc="upper right")
    style_ax(ax)

    return fig
