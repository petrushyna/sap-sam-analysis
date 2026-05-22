# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> Global instructions are in `~/.claude/CLAUDE.md`. This file adds project-specific context only.

## Project

The underlying dataset is SAP Signavio Academic Models (SAP-SAM): ~1M business process models (BPMN 2.0, EPC, DMN, Value Chain, etc.). See the [paper](https://arxiv.org/abs/2208.12223) and [dataset on Zenodo](https://zenodo.org/record/7012043).

## Git

- Push to `public` remote (`github.com/petrushyna/sap-sam-analysis`) — this is the active fork
- Do NOT push to `origin` (upstream SAP-SAM) or `private` (old fork)
- Always confirm with the user before pushing

## Setup & Commands

**Python**: always use `poetry run python` or `.venv/Scripts/python.exe` (project virtualenv):
```bash
poetry run python scripts/analyze_bpmn.py
poetry run jupyter notebook
```

**Install:**
```bash
poetry install
```

There are no lint or test commands — this is a research/analysis project.

## Architecture

Source code lives in `src/sapsam/`. The data flow is:

1. **Raw data** placed in `data/raw/sap_sam_2022/models/` (103 CSV files, ~38 GB)
2. **Parsing** (`parser.py`) — `parse_csv_raw()`, `parse_model_metadata()`, `parse_model()`, and `BpmnModelParser` (flattens recursive child shapes into flat element records)
3. **Filtering** (`filters.py`) — `DataFilter` removes example/template models, filters by notation namespace, and filters BPMN models by structural criteria (start/end/task elements)
4. **Language detection** (`detector.py`) — `ModelLanguageDetector` uses spaCy + `spacy_langdetect` to identify natural language in model labels
5. **Analysis** — Jupyter notebooks (`1_tutorial.ipynb` through `4_conventions.ipynb`)

**Supporting modules:**
- `constants.py` — project paths, notation namespaces, color palettes, dummy values used for privacy masking
- `SignavioAPITool.py` / `SignavioAuthenticator.py` — live API integration with SAP Signavio Process Manager
- `RepresentationGenerator.py` — generates diagram images via the Signavio API
- `SignavioConventionsChecker.py` — validates models against naming conventions
- `SGXConverter.py` — converts Signavio workspace export (`.sgx`) files

**Key data shape:** models are stored as JSON blobs inside CSV rows; `BpmnModelParser` is the primary entry point for turning a model JSON into a flat pandas DataFrame of BPMN elements with their attributes (id, category, label, glossary links, parent).

## Analysis Scripts

`scripts/analyze_bpmn.py` — generates `reports/bpmn_analysis.pdf` (minimalist slide deck):
- Models per organization statistics
- Top 3 orgs: models categorized by business area (Finance, Manufacturing, R&D, Service, Professional Services, Supply Chain, Sourcing & Procurement, HR, Asset Management)
- Classification uses keyword matching on English model names + element labels (`langdetect` for language filtering)
- Slide registry pattern: add new slides by appending a render function to `SLIDES` list in `analyze_bpmn.py`
- Slide modules live in `scripts/slides/`; spec at `docs/superpowers/specs/2026-04-17-bpmn-analysis-design.md`
