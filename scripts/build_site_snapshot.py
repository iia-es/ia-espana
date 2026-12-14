"""Build the front-end snapshot the homepage and the fichas read.

Run after ``build_spain_v1_dataset.py``. It reads the committed pipeline
outputs and writes:

- ``site/occupations.js``: ``window.OCCUPATIONS`` with the 62 two-digit
  groups, a search index of the 502 four-digit occupations, the headline
  totals and the reference years.
- ``site/grupos/<NN>.json``: one file per two-digit group with the full group
  record and the detail of its four-digit occupations, so a page fetches a few
  kilobytes instead of the whole dataset.

Standard library only. The output is deterministic: rerunning it on the same
inputs reproduces the files byte for byte.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SITE_DIR = ROOT / "site"

# Bands used everywhere on the site. They match the headline counts:
# "exposición alta" is 6 or more, "exposición baja" is 2 or less.
BAND_HIGH = 6
BAND_LOW = 2


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_compact(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def field(record: dict[str, Any] | None, *keys: str) -> Any:
    current: Any = record
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def build_group(row: dict[str, Any]) -> dict[str, Any]:
    """Flatten one two-digit record, keeping the quality label of each field."""
    return {
        "code": row["id"],
        "title": row["short_label"],
        "major": row["major_group_code"],
        "majorLabel": row["major_group_label"],
        "exposure": field(row, "ai_exposure", "value"),
        "confidence": field(row, "ai_exposure", "confidence"),
        "exposureQuality": field(row, "ai_exposure", "quality"),
        "jobs": field(row, "jobs_stock", "value"),
        "jobsYear": field(row, "jobs_stock", "reference_year"),
        "jobsQuality": field(row, "jobs_stock", "quality"),
        "pay": field(row, "pay", "mean_annual_gross"),
        "payYear": field(row, "pay", "reference_year"),
        "payQuality": field(row, "pay", "quality"),
        "payLowReliability": bool(field(row, "pay", "mean_low_reliability")),
        "contracts": field(row, "trend_proxy", "contracts"),
        "contractsYoy": field(row, "trend_proxy", "contracts_yoy_pct"),
        "sepeYear": field(row, "trend_proxy", "reference_year"),
        "sepeQuality": field(row, "trend_proxy", "quality"),
        "education": field(row, "education", "dominant_level"),
        "educationYear": field(row, "education", "reference_year"),
        "children": len(row.get("children_4d") or []),
    }


def merge_occupation(detail: dict[str, Any], score: dict[str, Any] | None) -> dict[str, Any]:
    merged = dict(detail)
    if score:
        merged.setdefault("ai_exposure", score.get("exposure"))
        merged.setdefault("ai_confidence", score.get("confidence"))
        merged.setdefault("ai_model", score.get("model"))
        merged.setdefault("ai_rationale", score.get("rationale"))
        merged.setdefault("ai_scores_by_model", score.get("scores_by_model"))
        merged.setdefault("ai_rationale_model", score.get("rationale_model"))
    return merged


def main() -> None:
    groups_raw: list[dict[str, Any]] = read_json(DATA_DIR / "site_data_2d.json")
    summary: dict[str, Any] = read_json(DATA_DIR / "build_summary_v1.json")
    sepe_year = summary["sepe_reference_year"]
    details: list[dict[str, Any]] = read_json(
        DATA_DIR / f"occupation_4d_details_{sepe_year}.json"
    )["occupations"]
    scores = {row["cno_4d"]: row for row in read_json(DATA_DIR / "ai_scores_4d.json")}

    occupations = [merge_occupation(row, scores.get(row["cno_4d"])) for row in details]
    occupations.sort(key=lambda row: row["cno_4d"])

    groups = [build_group(row) for row in groups_raw]
    groups.sort(key=lambda row: row["code"])

    with_jobs = [g for g in groups if g["jobs"]]
    total_jobs = sum(g["jobs"] for g in with_jobs)
    high_jobs = sum(g["jobs"] for g in with_jobs if g["exposure"] is not None and g["exposure"] >= BAND_HIGH)
    low_jobs = sum(g["jobs"] for g in with_jobs if g["exposure"] is not None and g["exposure"] <= BAND_LOW)
    weighted_exposure = sum(g["exposure"] * g["jobs"] for g in with_jobs) / total_jobs
    confidences = [row["ai_confidence"] for row in occupations if row.get("ai_confidence") is not None]
    # The models behind the published scores, in the order the scores file lists them.
    models: list[str] = []
    for score in scores.values():
        for model in score.get("models") or [score["model"]]:
            if model not in models:
                models.append(model)
    # Derived: how far apart the models are on the same occupation.
    spreads = [score["spread"] for score in scores.values() if score.get("spread") is not None]

    snapshot = {
        "meta": {
            "jobsYear": summary["employment_reference_year"],
            "payYear": summary["salary_reference_year"],
            "sepeYear": sepe_year,
            "models": models,
            "bandHigh": BAND_HIGH,
            "bandLow": BAND_LOW,
            # Derived: mean of the 2-digit scores weighted by employment.
            "weightedMeanExposure": round(weighted_exposure, 2),
            # Derived: mean of the confidence the model reports for each score.
            "meanModelConfidence": round(sum(confidences) / len(confidences), 1),
            # Derived: share of occupations where the models are at most one point apart, and the widest gap.
            "modelsWithinOnePointPct": round(100 * sum(1 for s in spreads if s <= 1) / len(spreads)) if spreads else None,
            "maxModelSpread": max(spreads) if spreads else None,
            "groupCount": len(groups),
            "occupationCount": len(occupations),
        },
        "totals": {
            "totalJobs": total_jobs,
            "highExposureJobs": high_jobs,
            "lowExposureJobs": low_jobs,
            "totalOccupations": len(groups),
        },
        "groups": groups,
        # Search index: [code, label, exposure, contracts, example job titles].
        "occupations": [
            [
                row["cno_4d"],
                row["label"],
                row.get("ai_exposure"),
                row.get("contracts"),
                row.get("included_examples") or [],
            ]
            for row in occupations
        ],
    }

    lines = ["window.OCCUPATIONS = {"]
    lines.append(f'  "meta": {dump_compact(snapshot["meta"])},')
    lines.append(f'  "totals": {dump_compact(snapshot["totals"])},')
    lines.append('  "groups": [')
    lines.append(",\n".join(f"    {dump_compact(g)}" for g in groups))
    lines.append("  ],")
    lines.append('  "occupations": [')
    lines.append(",\n".join(f"    {dump_compact(o)}" for o in snapshot["occupations"]))
    lines.append("  ]")
    lines.append("};")
    header = (
        "/* Generated by scripts/build_site_snapshot.py from data/. Do not edit by hand. */\n"
    )
    (SITE_DIR / "occupations.js").write_text(header + "\n".join(lines) + "\n", encoding="utf-8")

    groups_dir = SITE_DIR / "grupos"
    groups_dir.mkdir(parents=True, exist_ok=True)
    by_group: dict[str, list[dict[str, Any]]] = {}
    for row in occupations:
        by_group.setdefault(row["cno_2d"], []).append(row)
    for raw in groups_raw:
        payload = {"group": raw, "occupations": by_group.get(raw["id"], [])}
        (groups_dir / f'{raw["id"]}.json').write_text(dump_compact(payload) + "\n", encoding="utf-8")

    print(
        f"Wrote site/occupations.js ({len(groups)} groups, {len(occupations)} occupations) "
        f"and {len(groups_raw)} files in site/grupos/"
    )


if __name__ == "__main__":
    main()
