from __future__ import annotations
import json
from pathlib import Path

_CONFIG = Path(__file__).parent / "config" / "area_keywords.json"

AREA_KEYWORDS: dict[str, list[str]] = json.loads(_CONFIG.read_text(encoding="utf-8"))

AREAS = list(AREA_KEYWORDS.keys())


def classify_model(name: str, labels: list[str]) -> str:
    """Return the best-matching business area or 'Other'."""
    text = " ".join([name] + labels).lower()
    scores: dict[str, int] = {}
    for area, keywords in AREA_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scores[area] = score
    if not scores:
        return "Other"
    # ties broken by AREAS priority order (order in area_keywords.json)
    best_score = max(scores.values())
    for area in AREAS:
        if scores.get(area, 0) == best_score:
            return area
    return "Other"


if __name__ == "__main__":
    assert classify_model("Invoice Processing", ["approve invoice", "payment"]) == "Finance"
    assert classify_model("Purchase Order Approval", ["vendor", "po"]) == "Sourcing & Procurement"
    assert classify_model("xyz abc 123", []) == "Other"
    print("classifier smoke test passed")
