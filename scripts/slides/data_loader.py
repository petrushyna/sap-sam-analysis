from __future__ import annotations
import sys
import json
import logging
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
from langdetect import detect, LangDetectException
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))
from sapsam.parser import get_csv_paths, parse_csv_raw
from sapsam.constants import BPMN2_NAMESPACE, DATA_DATASET
from scripts.slides.classifier import classify_model

log = logging.getLogger(__name__)

TOP_N = 20
AREAS_ORDER = [
    "Finance", "Manufacturing", "R&D", "Service", "Professional Services",
    "Supply Chain", "Sourcing & Procurement", "Human Resources",
    "Asset Management", "Other", "Non-English",
]
_CACHE_PATH = Path(__file__).parent / "config" / "top20_csv_cache.json"
_ORG_AREAS_PATH = Path(__file__).parents[2] / "data" / "interim" / "org_model_areas.json"
_PARALLEL_WORKERS = 2


@dataclass
class OrgAnalysis:
    org_id: str
    total_models: int
    bpmn_models: int
    area_counts: dict[str, int] = field(default_factory=dict)


@dataclass
class AnalysisData:
    org_total_counts: pd.Series  # org_id -> total model count (all namespaces)
    org_bpmn_counts: pd.Series   # org_id -> BPMN model count
    top20: list[OrgAnalysis]


def _load_one_csv_meta(csv_path: Path) -> pd.DataFrame:
    df = parse_csv_raw(csv_path, usecols=lambda s: s != "Model JSON")
    df["_csv_source"] = str(csv_path)
    return df


def _load_metadata_parallel(csv_paths: list[Path]) -> pd.DataFrame:
    frames: list[pd.DataFrame] = [None] * len(csv_paths)
    with ThreadPoolExecutor(max_workers=_PARALLEL_WORKERS) as ex:
        futs = {ex.submit(_load_one_csv_meta, p): i for i, p in enumerate(csv_paths)}
        for fut in tqdm(as_completed(futs), total=len(futs), desc="Loading metadata"):
            frames[futs[fut]] = fut.result()
    return pd.concat(frames)


def _is_english(text: str) -> bool:
    try:
        return detect(str(text)[:400]) == "en"
    except LangDetectException:
        return False


def _extract_labels(model_json_str: str) -> list[str]:
    model_dict = json.loads(model_json_str)
    stack = deque([model_dict])
    labels: list[str] = []
    while stack:
        el = stack.pop()
        for c in el.get("childShapes", []):
            stack.append(c)
        if el["resourceId"] == model_dict["resourceId"]:
            continue
        lbl = el.get("properties", {}).get("name", "").strip()
        if lbl:
            labels.append(lbl)
    return labels


def _build_cache(
    df_meta: pd.DataFrame,
    top_ids: list[str],
    org_total: pd.Series,
    org_bpmn: pd.Series,
    ds_root: Path,
) -> dict:
    log.info("Building cache for top-%d orgs...", len(top_ids))

    df_bpmn = df_meta[df_meta["namespace"] == BPMN2_NAMESPACE]
    org_model_ids: dict[str, set] = {
        org_id: set(df_bpmn[df_bpmn["organization_id"] == org_id].index)
        for org_id in top_ids
    }

    non_english_org_ids: set[str] = set()
    for org_id, model_ids in org_model_ids.items():
        names = df_bpmn.loc[list(model_ids), "name"].dropna().tolist()
        for name in names[:10]:
            if not _is_english(str(name)):
                log.info("Org %s: non-English name detected in metadata — skipping", org_id)
                non_english_org_ids.add(org_id)
                break

    org_csv_paths: dict[str, list[Path]] = {}
    for org_id, model_ids in org_model_ids.items():
        sources = df_bpmn.loc[list(model_ids), "_csv_source"].unique()
        org_csv_paths[org_id] = [Path(p) for p in sources]

    cache: dict = {}
    for org_id in top_ids:
        model_ids = org_model_ids[org_id]
        if org_id in non_english_org_ids:
            cache[org_id] = {
                "csv_paths": [str(p.relative_to(ds_root)) for p in org_csv_paths[org_id]],
                "model_areas": {str(mid): "Non-English" for mid in model_ids},
            }
        else:
            cache[org_id] = {
                "csv_paths": [str(p.relative_to(ds_root)) for p in org_csv_paths[org_id]],
                "model_areas": {},
            }

    english_org_ids = [oid for oid in top_ids if oid not in non_english_org_ids]
    if english_org_ids:
        all_needed_csvs: list[Path] = sorted(
            set(p for oid in english_org_ids for p in org_csv_paths[oid]),
            key=lambda p: p.stat().st_size,
            reverse=True,
        )

        org_stopped: set[str] = set()

        for csv_path in tqdm(all_needed_csvs, desc="Classifying"):
            df_csv = parse_csv_raw(csv_path)

            for org_id in english_org_ids:
                if org_id in org_stopped:
                    remaining = org_model_ids[org_id] - set(cache[org_id]["model_areas"].keys())
                    for mid in remaining:
                        cache[org_id]["model_areas"][str(mid)] = "Non-English"
                    continue

                if csv_path not in org_csv_paths[org_id]:
                    continue

                df_org = df_csv[df_csv.index.isin(org_model_ids[org_id])]
                if df_org.empty:
                    continue

                for row in df_org.reset_index().itertuples():
                    labels = _extract_labels(row.model_json)
                    text = " ".join([row.name] + labels)
                    if not _is_english(text):
                        cache[org_id]["model_areas"][str(row.model_id)] = "Non-English"
                        log.info("Org %s: non-English label detected — stopping", org_id)
                        org_stopped.add(org_id)
                        break
                    cache[org_id]["model_areas"][str(row.model_id)] = classify_model(
                        row.name, labels
                    )

    cache["_org_total_counts"] = org_total.to_dict()
    cache["_org_bpmn_counts"] = org_bpmn.to_dict()
    cache["_top_ids"] = top_ids

    _CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    log.info("Cache written to %s", _CACHE_PATH)

    _write_org_model_areas(cache, top_ids)
    return cache


def _write_org_model_areas(cache: dict, top_ids: list[str]) -> None:
    result: dict = {}
    for org_id in top_ids:
        inverted: dict[str, list[str]] = {}
        for model_id, area in cache[org_id]["model_areas"].items():
            inverted.setdefault(area, []).append(model_id)
        result[org_id] = inverted

    _ORG_AREAS_PATH.parent.mkdir(parents=True, exist_ok=True)
    _ORG_AREAS_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    log.info("Org model areas written to %s", _ORG_AREAS_PATH)


def _org_analysis_from_cache(org_id: str, org_cache: dict,
                              total: int, bpmn_total: int) -> OrgAnalysis:
    area_counts: dict[str, int] = {a: 0 for a in AREAS_ORDER}
    for area in org_cache["model_areas"].values():
        area_counts[area if area in area_counts else "Other"] += 1
    return OrgAnalysis(org_id=org_id, total_models=total,
                       bpmn_models=bpmn_total, area_counts=area_counts)


def load_analysis_data(ds_root: Path = DATA_DATASET) -> AnalysisData:
    logging.basicConfig(level=logging.INFO)
    csv_paths = get_csv_paths(ds_root)

    if _CACHE_PATH.exists():
        cache = json.loads(_CACHE_PATH.read_text(encoding="utf-8"))
        top_ids = cache.get("_top_ids", [])
        if top_ids:
            log.info("Full cache hit — skipping metadata load")
            org_total = pd.Series(cache["_org_total_counts"]).sort_values(ascending=False)
            org_bpmn = pd.Series(cache["_org_bpmn_counts"]).sort_values(ascending=False)
            top20 = [
                _org_analysis_from_cache(
                    oid, cache[oid],
                    int(cache["_org_total_counts"].get(oid, 0)),
                    int(cache["_org_bpmn_counts"].get(oid, 0)),
                )
                for oid in top_ids
            ]
            return AnalysisData(org_total_counts=org_total,
                                org_bpmn_counts=org_bpmn, top20=top20)

    log.info("Cache miss — loading metadata in parallel...")
    df_meta = _load_metadata_parallel(csv_paths)

    org_total = df_meta.groupby("organization_id").size().sort_values(ascending=False)
    df_bpmn = df_meta[df_meta["namespace"] == BPMN2_NAMESPACE]
    org_bpmn = df_bpmn.groupby("organization_id").size().sort_values(ascending=False)

    top_ids = list(org_bpmn.head(TOP_N).index)
    log.info("Top %d orgs: %s", TOP_N, top_ids)

    cache = _build_cache(df_meta, top_ids, org_total, org_bpmn, ds_root)

    top20 = [
        _org_analysis_from_cache(
            oid, cache[oid],
            int(org_total.get(oid, 0)),
            int(org_bpmn.get(oid, 0)),
        )
        for oid in top_ids
    ]
    return AnalysisData(org_total_counts=org_total, org_bpmn_counts=org_bpmn, top20=top20)
