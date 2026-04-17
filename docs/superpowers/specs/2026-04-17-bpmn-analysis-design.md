# BPMN Model Analysis — Design Spec
**Date:** 2026-04-17  
**Output:** `reports/bpmn_analysis.pdf`

## Goal
Produce a minimalist PDF slide deck that:
1. Shows model count statistics per organization across the full SAP-SAM dataset
2. For the top 3 organizations by model count, categorizes BPMN models by business area
3. Is structured so new slides can be added by appending to a registry list

## Data Flow

```
parse_model_metadata()          # all CSVs, no Model JSON column (fast)
  → filter BPMN2_NAMESPACE      # BPMN models only
  → group by organization_id    # → models-per-org table

top 3 orgs
  → BpmnModelParser per org     # reads Model JSON for those orgs' rows only
  → collect model name + element labels
  → langdetect filter           # English-only (non-English → counted as "Non-English" bucket)
  → keyword classifier          # model name + labels → business area
  → area counts per org
```

## Business Areas
Finance, Manufacturing, R&D, Service, Professional Services, Supply Chain, Sourcing & Procurement, Human Resources, Asset Management, Other (unmatched), Non-English (language-filtered).

## Classification
Keyword matching on model name + all element labels (English only). Each model assigned to the area whose keywords produce the most matches. Ties broken by area priority order. Keyword lists defined in `scripts/slides/classifier.py`.

## Slide Structure (registry — append to extend)

| # | Slide | Type |
|---|-------|------|
| 1 | Title | Static |
| 2 | Top 20 orgs by model count | Horizontal bar chart |
| 3 | Top 20 orgs — stats table (total, BPMN, share %) | Table |
| 4 | Section divider: "Deep Dive — Top 3 Organizations" | Static |
| 5 | Org 1 — models per business area | Horizontal bar chart |
| 6 | Org 2 — models per business area | Horizontal bar chart |
| 7 | Org 3 — models per business area | Horizontal bar chart |
| 8 | Top 3 orgs — area breakdown comparison | Grouped/stacked bar |

## Architecture

```
scripts/
  analyze_bpmn.py        # entry point: load → classify → render → PDF
  slides/
    __init__.py
    data_loader.py       # data loading + lang filter → AnalysisData dataclass
    classifier.py        # AREA_KEYWORDS dict + classify_model()
    renderer.py          # shared style: figsize, fonts, colors, layout helpers
    slide_title.py
    slide_org_stats.py   # slides 2 + 3
    slide_divider.py
    slide_area_org.py    # slides 5–7 (parameterized by org)
    slide_comparison.py  # slide 8
reports/
  bpmn_analysis.pdf      # output (gitignored)
```

**Slide registry pattern:**
```python
SLIDES = [
    slide_title,
    lambda d: slide_org_bar(d),
    lambda d: slide_org_table(d),
    slide_divider,
    lambda d: slide_area_org(d, org_idx=0),
    lambda d: slide_area_org(d, org_idx=1),
    lambda d: slide_area_org(d, org_idx=2),
    lambda d: slide_comparison(d),
]
with PdfPages(OUTPUT_PATH) as pdf:
    for fn in SLIDES:
        fig = fn(data)
        pdf.savefig(fig)
        plt.close(fig)
```

## Style
- Minimalist white background, no decorative elements
- Font: matplotlib default (DejaVu Sans), consistent sizing
- Color palette: `COLORS_SIGNAVIO_` from `sapsam/constants.py`
- Page size: A4 landscape (11.69 × 8.27 in)

## Constraints
- No new dependencies — uses pandas, matplotlib, langdetect already in pyproject.toml
- Run via: `poetry run python scripts/analyze_bpmn.py`
- English-only classification; non-English models counted separately, not excluded from totals
