"""
Quick exploration: sample element labels and model names from a few BPMN models.
Run: .venv/Scripts/python.exe scripts/explore_labels.py
"""
import sys
import json
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from sapsam.parser import parse_csv_raw, get_csv_paths
from sapsam.constants import BPMN2_NAMESPACE

SAMPLE_CSV = Path(__file__).parents[1] / "data/raw/sap_sam_2022/models/0.csv"
N_MODELS = 20

df = parse_csv_raw(SAMPLE_CSV)
bpmn = df[df["namespace"] == BPMN2_NAMESPACE].head(N_MODELS)
print(f"Sampled {len(bpmn)} BPMN models from {SAMPLE_CSV.name}\n")

labels = []
print("=== Model names ===")
for row in bpmn.reset_index().itertuples():
    print(f"  {row.model_id!r:>12}  {row.name!r}")
    model_dict = json.loads(row.model_json)
    stack = deque([model_dict])
    while stack:
        el = stack.pop()
        for c in el.get("childShapes", []):
            stack.append(c)
        if el["resourceId"] == model_dict["resourceId"]:
            continue
        lbl = el.get("properties", {}).get("name", "").strip()
        if lbl:
            labels.append(lbl)

print(f"\n=== Element labels ({len(labels)} total, showing first 120) ===")
for lbl in labels[:120]:
    print(f"  {lbl!r}")
