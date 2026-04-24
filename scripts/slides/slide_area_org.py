from __future__ import annotations
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from scripts.slides.renderer import (
    make_fig, style_ax, add_slide_title, add_footer, PALETTE, LABEL_SIZE
)
from scripts.slides.data_loader import AnalysisData, AREAS_ORDER


def render(data: AnalysisData, org_idx: int) -> Figure:
    org = data.top20[org_idx]
    rank = org_idx + 1

    areas = AREAS_ORDER
    counts = [org.area_counts.get(a, 0) for a in areas]

    fig = make_fig()
    add_slide_title(
        fig,
        f"Organization #{rank}: {str(org.org_id)[:30]}",
        subtitle=f"BPMN Models by Business Area  ·  {org.bpmn_models:,} total BPMN models",
    )
    add_footer(fig)

    ax = fig.add_axes([0.30, 0.10, 0.65, 0.70])
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(areas))]
    ax.barh(range(len(areas)), counts, color=colors, height=0.65)
    ax.set_yticks(range(len(areas)))
    ax.set_yticklabels(areas, fontsize=LABEL_SIZE)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Models", fontsize=LABEL_SIZE)
    style_ax(ax)

    max_count = max(counts) if max(counts) > 0 else 1
    for i, v in enumerate(counts):
        ax.text(v + max_count * 0.01, i, str(v), va="center", fontsize=9)

    return fig
