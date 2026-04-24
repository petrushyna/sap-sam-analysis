from __future__ import annotations
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from scripts.slides.renderer import (
    make_fig, style_ax, add_slide_title, add_footer, PALETTE, LABEL_SIZE
)
from scripts.slides.data_loader import AnalysisData

TOP_N = 20


def render_bar(data: AnalysisData) -> Figure:
    top = data.org_bpmn_counts.head(TOP_N)
    fig = make_fig()
    add_slide_title(fig, f"Top {TOP_N} Organizations by BPMN Model Count")
    add_footer(fig)

    ax = fig.add_axes([0.28, 0.08, 0.68, 0.76])
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(top))]
    ax.barh(range(len(top)), top.values, color=colors, height=0.7)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(
        [str(oid)[:18] for oid in top.index],
        fontsize=LABEL_SIZE - 1
    )
    ax.invert_yaxis()
    ax.set_xlabel("Number of BPMN Models", fontsize=LABEL_SIZE)
    style_ax(ax)

    for i, v in enumerate(top.values):
        ax.text(v + max(top.values) * 0.005, i, f"{v:,}", va="center", fontsize=9)

    return fig


def render_table(data: AnalysisData) -> Figure:
    top_ids = list(data.org_bpmn_counts.head(TOP_N).index)
    rows = []
    for org_id in top_ids:
        total = int(data.org_total_counts.get(org_id, 0))
        bpmn = int(data.org_bpmn_counts.get(org_id, 0))
        share = f"{bpmn / total * 100:.1f}%" if total > 0 else "—"
        rows.append([str(org_id)[:24], f"{total:,}", f"{bpmn:,}", share])

    fig = make_fig()
    add_slide_title(fig, f"Top {TOP_N} Organizations — Model Statistics")
    add_footer(fig)

    ax = fig.add_axes([0.03, 0.08, 0.94, 0.76])
    ax.axis("off")

    col_labels = ["Organization ID", "Total Models", "BPMN Models", "BPMN Share"]
    col_widths = [0.40, 0.18, 0.18, 0.14]

    table = ax.table(
        cellText=rows,
        colLabels=col_labels,
        colWidths=col_widths,
        loc="center",
        cellLoc="right",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.4)

    for j in range(len(col_labels)):
        table[0, j].set_facecolor("#f0f0f0")
        table[0, j].set_text_props(fontweight="bold")
        table[0, j].set_text_props(ha="center")

    for i in range(len(rows) + 1):
        table[i, 0].set_text_props(ha="left")

    return fig
