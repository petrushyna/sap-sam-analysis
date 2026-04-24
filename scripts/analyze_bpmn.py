from __future__ import annotations
import sys
import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.slides.data_loader import load_analysis_data
from scripts.slides.slide_title import render as slide_title
from scripts.slides.slide_org_stats import render_bar as slide_org_bar, render_table as slide_org_table
from scripts.slides.slide_divider import render as slide_divider
from scripts.slides.slide_area_org import render as slide_area_org
from scripts.slides.slide_comparison import render as slide_comparison

OUTPUT_PATH = Path(__file__).parents[1] / "reports" / "bpmn_analysis.pdf"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def _find_data_root() -> Path:
    # When running from a worktree, data lives in the main checkout two levels up
    candidate = Path(__file__).resolve().parents[1] / "data" / "raw" / "sap_sam_2022" / "models"
    if candidate.exists():
        return candidate
    fallback = Path(__file__).resolve().parents[3] / "data" / "raw" / "sap_sam_2022" / "models"
    if fallback.exists():
        return fallback
    raise FileNotFoundError(f"Dataset not found at {candidate} or {fallback}")


def main() -> None:
    log.info("Loading analysis data...")
    data = load_analysis_data(_find_data_root())

    SLIDES = [
        lambda d: slide_title(d),
        lambda d: slide_org_bar(d),
        lambda d: slide_org_table(d),
        lambda d: slide_divider(d),
        lambda d: slide_area_org(d, org_idx=0),
        lambda d: slide_area_org(d, org_idx=1),
        lambda d: slide_area_org(d, org_idx=2),
        lambda d: slide_comparison(d),
    ]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    log.info("Rendering %d slides to %s ...", len(SLIDES), OUTPUT_PATH)

    with PdfPages(OUTPUT_PATH) as pdf:
        for i, render_fn in enumerate(SLIDES, 1):
            log.info("  slide %d/%d", i, len(SLIDES))
            fig = render_fn(data)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

    log.info("Done. PDF written to %s", OUTPUT_PATH)


if __name__ == "__main__":
    main()
