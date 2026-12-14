"""Score the AI exposure of each 4-digit occupation with several models, then compare them.

One request per occupation and model. Every model gets the same instructions and the
same official description of the occupation: summary, tasks and examples. The SEPE
job-market figures (contracts, job seekers) are left out, so that the score depends on
what the work is and not on hiring numbers; --with-market-figures adds them back, as
in the prompt behind the scores published before December 2026.

The script writes one file per model and a comparison, all under
data/ai_scores_compare/. It never touches data/ai_scores_4d.json, the scores the site
publishes: adopting new scores is a separate, deliberate step.

API keys are read from the environment or from .env at the repository root:
ANTHROPIC_API_KEY, OPENAI_API_KEY and GEMINI_API_KEY. Standard library only.

    python3 scripts/score_ai_exposure_4d.py --dry-run        # sends nothing
    python3 scripts/score_ai_exposure_4d.py --check          # one small request per model
    python3 scripts/score_ai_exposure_4d.py --max-items 10   # pilot; prints measured cost
    python3 scripts/score_ai_exposure_4d.py                  # everything still pending
    python3 scripts/score_ai_exposure_4d.py --compare-only   # rebuild the comparison only
    python3 scripts/score_ai_exposure_4d.py --adopt-median   # publish the median; sends nothing
"""

from __future__ import annotations

import argparse
import csv
import io
import itertools
import json
import os
import re
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BUILD_SUMMARY_FILE = DATA_DIR / "build_summary_v1.json"
PUBLISHED_SCORES_FILE = DATA_DIR / "ai_scores_4d.json"
DEFAULT_OUTPUT_DIR = DATA_DIR / "ai_scores_compare"
DEFAULT_ENV_FILE = ROOT / ".env"

# The models to compare. "effort" is each provider's reasoning setting; all three run
# at "high". Prices are USD per million tokens (input, output) as listed on each
# provider's pricing page on 2026-12-13. They only feed the rough cost printed after a
# run, so check the provider's page before a full run.
MODELS: dict[str, dict[str, Any]] = {
    "claude": {
        "label": "Claude Opus 5.5",
        "provider": "anthropic",
        "model": "claude-opus-5-5",
        "key_env": "ANTHROPIC_API_KEY",
        "effort": "high",
        "usd_per_mtok": (4.0, 20.0),
    },
    "chatgpt": {
        "label": "GPT-6.2 Sol",
        "provider": "openai",
        "model": "gpt-6.2-sol",
        "key_env": "OPENAI_API_KEY",
        "effort": "high",
        "usd_per_mtok": (2.0, 10.0),
    },
    "gemini": {
        "label": "Gemini 4 Neon",
        "provider": "google",
        "model": "gemini-4-neon",
        "key_env": "GEMINI_API_KEY",
        "effort": "high",
        "usd_per_mtok": (3.0, 15.0),
    },
}

ANTHROPIC_VERSION = "2026-10-21"
# The revision Google's structured-output examples send for the Interactions API.
GOOGLE_API_REVISION = "2026-05-20"
# Room for the model's reasoning plus the short JSON answer.
MAX_OUTPUT_TOKENS = 16000
REQUEST_TIMEOUT_SECONDS = 300
CLIENT_NAME = "python-scoring-script/1.0"

# Occupations where the highest and the lowest model are this many points apart
# (on the 0-10 scale) are listed for a person to review.
REVIEW_SPREAD = 3

# What each prompt variant sends besides the official description and task list.
PROMPT_WITH_MARKET = "official_description_with_sepe_figures"
PROMPT_WITHOUT_MARKET = "official_description_only"

# The answer every model must return. Ranges are checked in normalize_result, because
# not every provider accepts minimum and maximum in a strict schema.
RESULT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "exposure": {"type": "integer"},
        "confidence": {"type": "integer"},
        "rationale": {"type": "string"},
    },
    "required": ["exposure", "confidence", "rationale"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """\
Eres un analista experto evaluando la exposicion de distintas ocupaciones a la IA.

Vas a recibir una ficha oficial de una ocupacion espanola CNO-11 a 4 digitos
basada en fuentes del SEPE y del INE. Debes puntuar su AI Exposure en una
escala entera de 0 a 10.

AI Exposure significa: cuanto puede reconfigurar la IA esta ocupacion en los
proximos anos, tanto por automatizacion directa de tareas como por aumentos de
productividad que reduzcan la necesidad de mano de obra por unidad de trabajo.

La senal principal es si el producto del trabajo es digital. Si la mayor parte
de la ocupacion consiste en escribir, analizar, programar, clasificar
informacion, generar contenido, disenar en software, comunicarse o coordinar
desde un ordenador, la exposicion tiende a ser alta. Si la ocupacion exige
presencia fisica, destreza manual, manipulacion de objetos, supervision en
entornos fisicos o interaccion humana presencial en tiempo real, la exposicion
tiende a ser menor.

Usa estas anclas:

- 0-1: exposicion minima. Trabajo casi totalmente fisico y presencial.
- 2-3: exposicion baja. IA ayuda en tareas perifericas, no en el nucleo.
- 4-5: exposicion media. Mezcla clara de trabajo fisico/interpersonal y trabajo informacional.
- 6-7: exposicion alta. Trabajo principalmente de conocimiento, con barreras humanas relevantes.
- 8-9: exposicion muy alta. Trabajo casi totalmente digital o informacional.
- 10: exposicion maxima. Procesamiento rutinario de informacion plenamente digital.

No puntues "si desaparece el empleo". Puntua "cuanto lo reconfigura la IA".
Una ocupacion puede tener exposicion alta y aun asi seguir creciendo.

Responde SOLO con un objeto JSON valido, sin markdown ni texto adicional, con
esta forma exacta:
{
  "exposure": <entero 0-10>,
  "confidence": <entero 0-10>,
  "rationale": "<2-4 frases claras y concretas>"
}
"""


class TransientError(Exception):
    """The provider is busy or briefly unavailable. Worth another try."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class ConfigError(Exception):
    """The provider rejected the request itself: wrong key, unknown model, bad field."""


class ModelDeclined(Exception):
    """The provider answered, but the model declined to score this occupation."""


# ---------- Inputs ----------

def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        value = value.strip().strip("\"'")
        if value:
            os.environ.setdefault(key.strip(), value)


def default_input_file() -> Path:
    year = json.loads(BUILD_SUMMARY_FILE.read_text(encoding="utf-8"))["sepe_reference_year"]
    return DATA_DIR / f"occupation_4d_details_{year}.json"


def load_occupations(path: Path) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))["occupations"]


def load_rows(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    return {row["cno_4d"]: row for row in json.loads(path.read_text(encoding="utf-8"))}


def save_rows(path: Path, rows: dict[str, dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = [rows[code] for code in sorted(rows)]
    path.write_text(json.dumps(ordered, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def scores_path(output_dir: Path, spec: dict[str, Any]) -> Path:
    return output_dir / f"{spec['model']}.json"


# ---------- Prompt ----------

def build_user_prompt(occupation: dict[str, Any], include_market: bool = False) -> str:
    """The official description of one occupation. Earlier scores are never included."""
    tasks = occupation.get("tasks") or []
    included = occupation.get("included_examples") or []
    excluded = occupation.get("excluded_examples") or []

    sections = [
        f"Ocupacion CNO-11: {occupation['cno_4d']} {occupation['label']}",
        f"Grupo 2d: {occupation['cno_2d']}",
        f"Resumen oficial: {occupation.get('description_summary') or 'Sin resumen.'}",
        "Tareas oficiales:",
        "\n".join(f"- {task}" for task in tasks) if tasks else "- Sin tareas listadas.",
        "Ejemplos incluidos:",
        "\n".join(f"- {item}" for item in included) if included else "- Sin ejemplos incluidos.",
        "Ocupaciones afines excluidas:",
        "\n".join(f"- {item}" for item in excluded) if excluded else "- Sin exclusiones listadas.",
    ]
    if include_market:
        sections += [
            f"Indicadores de mercado SEPE {occupation.get('reference_year', 2025)}:",
            f"- contratos: {occupation.get('contracts')}",
            f"- personas con contrato: {occupation.get('contract_persons')}",
            f"- demandantes: {occupation.get('demandants')}",
            f"- parados: {occupation.get('unemployed')}",
            f"- variacion interanual de contratos: {occupation.get('contracts_yoy_pct')}%",
            f"- variacion interanual de demandantes: {occupation.get('demandants_yoy_pct')}%",
        ]
    return "\n".join(sections)


# ---------- HTTP ----------

RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504, 529}


def parse_retry_after(value: str | None) -> float | None:
    try:
        return max(0.0, min(float(value), 120.0)) if value else None
    except ValueError:
        return None


def post_json(url: str, headers: dict[str, str], payload: dict[str, Any]) -> dict[str, Any]:
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={**headers, "User-Agent": CLIENT_NAME},
        method="POST",
    )
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        body = " ".join(error.read().decode("utf-8", errors="replace").split())[:500]
        message = f"HTTP {error.code}: {body}"
        if error.code in RETRYABLE_STATUS:
            raise TransientError(message, parse_retry_after(error.headers.get("retry-after"))) from None
        raise ConfigError(message) from None


# ---------- Providers ----------
# Each provider has a function that builds the request (url, headers, body) and one
# that reads the reply into {"text", "served_model", "input_tokens", "output_tokens",
# "thinking_tokens"}.

def anthropic_request(spec: dict[str, Any], key: str, user_prompt: str) -> tuple[str, dict[str, str], dict[str, Any]]:
    # Thinking is always on for this model and sampling settings are not accepted, so
    # neither is sent. Refusal fallbacks are left off on purpose: a comparison must not
    # record another model's answer under this model's name.
    return (
        "https://api.anthropic.com/v1/messages",
        {"x-api-key": key, "anthropic-version": ANTHROPIC_VERSION, "content-type": "application/json"},
        {
            "model": spec["model"],
            "max_tokens": MAX_OUTPUT_TOKENS,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": user_prompt}],
            "output_config": {
                "effort": spec["effort"],
                "format": {"type": "json_schema", "schema": RESULT_SCHEMA},
            },
        },
    )


def anthropic_reply(data: dict[str, Any]) -> dict[str, Any]:
    reason = data.get("stop_reason")
    if reason == "refusal":
        category = (data.get("stop_details") or {}).get("category") or "no category given"
        raise ModelDeclined(f"declined by the provider's safety check ({category})")
    if reason == "max_tokens":
        raise ValueError("the answer was cut off at the output limit")
    usage = data.get("usage") or {}
    return {
        "text": "".join(b.get("text", "") for b in data.get("content") or [] if b.get("type") == "text"),
        "served_model": data.get("model"),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "thinking_tokens": None,
    }


def openai_request(spec: dict[str, Any], key: str, user_prompt: str) -> tuple[str, dict[str, str], dict[str, Any]]:
    return (
        "https://api.openai.com/v1/responses",
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        {
            "model": spec["model"],
            "input": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "reasoning": {"effort": spec["effort"]},
            "max_output_tokens": MAX_OUTPUT_TOKENS,
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "ai_exposure_score",
                    "schema": RESULT_SCHEMA,
                    "strict": True,
                }
            },
        },
    )


def openai_reply(data: dict[str, Any]) -> dict[str, Any]:
    if data.get("status") == "incomplete":
        reason = (data.get("incomplete_details") or {}).get("reason") or "no reason given"
        if reason == "max_output_tokens":
            raise ValueError("the answer was cut off at the output limit")
        raise ModelDeclined(f"the answer was withheld ({reason})")
    texts: list[str] = []
    for item in data.get("output") or []:
        if item.get("type") != "message":
            continue
        for part in item.get("content") or []:
            if part.get("type") == "refusal":
                raise ModelDeclined(f"the model declined: {str(part.get('refusal'))[:200]}")
            if part.get("type") == "output_text":
                texts.append(part.get("text", ""))
    usage = data.get("usage") or {}
    return {
        "text": "".join(texts),
        "served_model": data.get("model"),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "thinking_tokens": (usage.get("output_tokens_details") or {}).get("reasoning_tokens"),
    }


def google_request(spec: dict[str, Any], key: str, user_prompt: str) -> tuple[str, dict[str, str], dict[str, Any]]:
    # The key travels in a header, never in the URL.
    return (
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        {"x-goog-api-key": key, "Content-Type": "application/json", "Api-Revision": GOOGLE_API_REVISION},
        {
            "model": spec["model"],
            "system_instruction": SYSTEM_PROMPT,
            "input": user_prompt,
            "response_format": {"type": "text", "mime_type": "application/json", "schema": RESULT_SCHEMA},
            "generation_config": {"thinking_level": spec["effort"], "max_output_tokens": MAX_OUTPUT_TOKENS},
            "store": False,
        },
    )


def google_reply(data: dict[str, Any]) -> dict[str, Any]:
    status = data.get("status")
    if status in {"failed", "cancelled"}:
        raise TransientError(f"the interaction ended with status {status}")
    if status == "incomplete":
        raise ValueError("the answer was cut off at the output limit")
    texts = [
        part.get("text", "")
        for step in data.get("steps") or []
        if step.get("type") == "model_output"
        for part in step.get("content") or []
        if part.get("type") == "text"
    ]
    if not texts:  # Earlier revisions of this API returned "outputs" instead of "steps".
        texts = [part.get("text", "") for part in data.get("outputs") or [] if part.get("type") == "text"]
    usage = data.get("usage") or {}
    return {
        "text": "".join(texts),
        "served_model": data.get("model"),
        "input_tokens": usage.get("total_input_tokens"),
        "output_tokens": usage.get("total_output_tokens"),
        "thinking_tokens": usage.get("total_thought_tokens"),
    }


PROVIDERS: dict[str, tuple[Callable[..., Any], Callable[[dict[str, Any]], dict[str, Any]], str]] = {
    "anthropic": (anthropic_request, anthropic_reply, "anthropic_api"),
    "openai": (openai_request, openai_reply, "openai_api"),
    "google": (google_request, google_reply, "google_api"),
}


# ---------- Scoring ----------

def extract_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end <= start:
        raise ValueError(f"the model did not return a JSON object: {stripped[:200]!r}")
    parsed = json.loads(stripped[start:end + 1])
    if not isinstance(parsed, dict):
        raise ValueError("the model did not return a JSON object")
    return parsed


def as_score(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or int(value) != value:
        raise ValueError(f"{name} is not a whole number: {value!r}")
    if not 0 <= value <= 10:
        raise ValueError(f"{name} is outside 0-10: {value!r}")
    return int(value)


def normalize_result(
    occupation: dict[str, Any],
    result: dict[str, Any],
    spec: dict[str, Any],
    reply: dict[str, Any],
    prompt_variant: str,
) -> dict[str, Any]:
    rationale = result.get("rationale")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("the rationale is missing or empty")
    return {
        "cno_4d": occupation["cno_4d"],
        "cno_2d": occupation["cno_2d"],
        "label": occupation["label"],
        "model": spec["model"],
        "served_model": reply.get("served_model"),
        "source_id": PROVIDERS[spec["provider"]][2],
        "quality": "llm",
        "effort": spec["effort"],
        "prompt_variant": prompt_variant,
        "exposure": as_score(result.get("exposure"), "exposure"),
        "confidence": as_score(result.get("confidence"), "confidence"),
        "rationale": rationale.strip(),
        "usage": {
            "input_tokens": reply.get("input_tokens"),
            "output_tokens": reply.get("output_tokens"),
            "thinking_tokens": reply.get("thinking_tokens"),
        },
    }


def score_one(
    spec: dict[str, Any],
    key: str,
    occupation: dict[str, Any],
    prompt_variant: str,
    retries: int,
) -> dict[str, Any]:
    build_request, read_reply, _source = PROVIDERS[spec["provider"]]
    user_prompt = build_user_prompt(occupation, include_market=prompt_variant == PROMPT_WITH_MARKET)
    last_error: Exception | None = None

    for attempt in range(retries + 1):
        try:
            url, headers, payload = build_request(spec, key, user_prompt)
            reply = read_reply(post_json(url, headers, payload))
            return normalize_result(occupation, extract_json_object(reply["text"]), spec, reply, prompt_variant)
        except (ConfigError, ModelDeclined):
            raise
        except (TransientError, URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
            last_error = error
            if attempt >= retries:
                break
            wait = getattr(error, "retry_after", None)
            time.sleep(wait if wait is not None else min(60, 3 * 2 ** attempt))

    raise RuntimeError(f"no valid answer after {retries + 1} attempts: {last_error}")


# ---------- Comparison ----------

def pair_stats(pairs: list[tuple[float, float]]) -> dict[str, Any]:
    if not pairs:
        return {"n": 0}
    diffs = [abs(a - b) for a, b in pairs]
    try:
        correlation: float | None = round(statistics.correlation([a for a, _ in pairs], [b for _, b in pairs]), 3)
    except statistics.StatisticsError:
        correlation = None
    return {
        "n": len(pairs),
        "mean_abs_diff": round(statistics.fmean(diffs), 2),
        "same_score_share": round(sum(1 for d in diffs if d == 0) / len(diffs), 3),
        "within_one_point_share": round(sum(1 for d in diffs if d <= 1) / len(diffs), 3),
        "pearson": correlation,
    }


def build_comparison(
    score_sets: dict[str, dict[str, dict[str, Any]]],
    published: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Line the models up by occupation. ``score_sets`` maps model id to its rows."""
    model_ids = list(score_sets)
    codes = sorted({code for rows in score_sets.values() for code in rows})
    occupations: list[dict[str, Any]] = []
    for code in codes:
        scores = {model: score_sets[model][code]["exposure"] for model in model_ids if code in score_sets[model]}
        values = list(scores.values())
        any_row = next(score_sets[model][code] for model in model_ids if code in score_sets[model])
        complete = len(values) == len(model_ids)
        spread = max(values) - min(values)
        occupations.append(
            {
                "cno_4d": code,
                "cno_2d": any_row["cno_2d"],
                "label": any_row["label"],
                "scores": {model: scores.get(model) for model in model_ids},
                "published": (published.get(code) or {}).get("exposure"),
                "median": statistics.median(values),
                "spread": spread,
                "complete": complete,
                "needs_review": len(values) > 1 and spread >= REVIEW_SPREAD,
            }
        )

    def pairs_between(left: dict[str, dict[str, Any]], right: dict[str, dict[str, Any]]) -> list[tuple[float, float]]:
        return [(left[c]["exposure"], right[c]["exposure"]) for c in sorted(set(left) & set(right))]

    spreads = [row["spread"] for row in occupations if row["complete"]]
    return {
        "generated": date.today().isoformat(),
        "models": model_ids,
        "published_model": sorted({row.get("model") for row in published.values() if row.get("model")}),
        "review_spread": REVIEW_SPREAD,
        "summary": {
            "per_model": {
                model: {
                    "scored": len(rows),
                    "mean_exposure": round(statistics.fmean(r["exposure"] for r in rows.values()), 2) if rows else None,
                }
                for model, rows in score_sets.items()
            },
            "between_models": {
                f"{a} vs {b}": pair_stats(pairs_between(score_sets[a], score_sets[b]))
                for a, b in itertools.combinations(model_ids, 2)
            },
            "against_published": {model: pair_stats(pairs_between(rows, published)) for model, rows in score_sets.items()},
            "scored_by_every_model": len(spreads),
            "spread_counts": {str(value): spreads.count(value) for value in sorted(set(spreads))},
            "needs_review": sum(1 for row in occupations if row["needs_review"]),
        },
        "occupations": occupations,
    }


def comparison_csv(comparison: dict[str, Any]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    models = comparison["models"]
    writer.writerow(["cno_4d", "cno_2d", "label", *models, "published", "median", "spread", "needs_review"])
    for row in comparison["occupations"]:
        writer.writerow(
            [
                row["cno_4d"],
                row["cno_2d"],
                row["label"],
                *["" if row["scores"][model] is None else row["scores"][model] for model in models],
                "" if row["published"] is None else row["published"],
                row["median"],
                row["spread"],
                "yes" if row["needs_review"] else "",
            ]
        )
    return buffer.getvalue()


def write_comparison(output_dir: Path, selected: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    score_sets = {spec["model"]: load_rows(scores_path(output_dir, spec)) for spec in selected.values()}
    score_sets = {model: rows for model, rows in score_sets.items() if rows}
    if not score_sets:
        print("No scores yet, so there is nothing to compare.")
        return None
    comparison = build_comparison(score_sets, load_rows(PUBLISHED_SCORES_FILE))
    (output_dir / "comparison.json").write_text(
        json.dumps(comparison, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output_dir / "comparison.csv").write_text(comparison_csv(comparison), encoding="utf-8")
    return comparison


def print_comparison(comparison: dict[str, Any]) -> None:
    summary = comparison["summary"]
    print("\nComparison")
    for model, stats in summary["per_model"].items():
        print(f"  {model}: {stats['scored']} occupations, mean exposure {stats['mean_exposure']}")
    for pair, stats in summary["between_models"].items():
        if stats["n"]:
            print(
                f"  {pair}: mean difference {stats['mean_abs_diff']} points, "
                f"{stats['within_one_point_share']:.0%} within one point, correlation {stats['pearson']}"
            )
    print(
        f"  Scored by every model: {summary['scored_by_every_model']}. "
        f"Spread of {comparison['review_spread']} points or more, to review by hand: {summary['needs_review']}."
    )


# ---------- Adopting scores ----------

# Words that always carry an accent in Spanish. A rationale that has one of them
# unaccented, or no accented letter at all, was written without accents (the system
# prompt has none either), so it is not shown when another model's text is available.
UNACCENTED_WORDS = re.compile(
    r"\b(ocupacion|exposicion|automatizacion|digitalizacion|informacion|produccion|interaccion|"
    r"atencion|gestion|supervision|nucleo|analisis|tambien|segun|ademas|asi|fisic[ao]s?|tecnic[ao]s?)\b",
    re.IGNORECASE,
)
ACCENTED_LETTER = re.compile("[áéíóúñÁÉÍÓÚÑ]")


def well_spelled(text: str) -> bool:
    return bool(ACCENTED_LETTER.search(text)) and not UNACCENTED_WORDS.search(text)


def median_row(rows_by_model: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """One published row from the rows the models gave for the same occupation.

    The score is the median. The rationale is one model's own text, never an edit:
    among the well-spelled ones, the model closest to the median (normally equal to
    it), then the shortest text, then the order of MODELS.
    """
    models = list(rows_by_model)
    scores = {model: rows_by_model[model]["exposure"] for model in models}
    median = int(statistics.median(scores.values()))
    candidates = [m for m in models if well_spelled(rows_by_model[m]["rationale"])] or models
    writer = min(
        candidates,
        key=lambda m: (abs(scores[m] - median), len(rows_by_model[m]["rationale"]), models.index(m)),
    )
    first = rows_by_model[models[0]]
    return {
        "cno_4d": first["cno_4d"],
        "cno_2d": first["cno_2d"],
        "label": first["label"],
        "model": f"median-of-{len(models)}",
        "models": models,
        "source_id": "llm_median",
        "quality": "llm",
        "effort": first["effort"],
        "prompt_variant": first["prompt_variant"],
        "exposure": median,
        # The median of the confidence each model declares for its own score.
        "confidence": int(statistics.median(rows_by_model[m]["confidence"] for m in models)),
        "scores_by_model": scores,
        "spread": max(scores.values()) - min(scores.values()),
        "rationale": rows_by_model[writer]["rationale"],
        "rationale_model": writer,
    }


def adopt_median(output_dir: Path, selected: dict[str, dict[str, Any]], occupations: list[dict[str, Any]]) -> None:
    """Write the median of the models to the file the site publishes. Sends nothing."""
    if len(selected) < 3 or len(selected) % 2 == 0:
        raise SystemExit("The median needs an odd number of models, three or more.")
    score_sets = {spec["model"]: load_rows(scores_path(output_dir, spec)) for spec in selected.values()}
    codes = [occupation["cno_4d"] for occupation in occupations]
    for model, rows in score_sets.items():
        missing = [code for code in codes if code not in rows]
        if missing:
            raise SystemExit(f"{model} has no score for {len(missing)} occupations ({', '.join(missing[:8])}...). Finish the run first.")
    methods = {(row["prompt_variant"], row["effort"]) for rows in score_sets.values() for row in rows.values()}
    if len(methods) != 1:
        raise SystemExit(f"The scores were made with different settings: {sorted(methods)}")

    published = {code: median_row({model: rows[code] for model, rows in score_sets.items()}) for code in codes}
    save_rows(PUBLISHED_SCORES_FILE, published)

    writers: dict[str, int] = {}
    for row in published.values():
        writers[row["rationale_model"]] = writers.get(row["rationale_model"], 0) + 1
    off_median = [c for c, row in published.items() if row["scores_by_model"][row["rationale_model"]] != row["exposure"]]
    unaccented = [c for c, row in published.items() if not well_spelled(row["rationale"])]
    print(f"Wrote {PUBLISHED_SCORES_FILE}: {len(published)} occupations, median of {', '.join(score_sets)}.")
    print(f"Rationale taken from: {writers}")
    print(f"Rationale from a model one or more points off the median: {len(off_median)} {off_median}")
    print(f"Rationale without accents (no model wrote it well): {len(unaccented)} {unaccented}")
    print("Now rerun scripts/build_spain_v1_dataset.py and scripts/build_site_snapshot.py, then check the site copy.")


# ---------- Cost ----------

def usage_totals(rows: dict[str, dict[str, Any]]) -> tuple[int, int, int]:
    """Input tokens, output tokens (reasoning included) and how many rows report usage."""
    total_in = total_out = counted = 0
    for row in rows.values():
        usage = row.get("usage") or {}
        if usage.get("input_tokens") is None or usage.get("output_tokens") is None:
            continue
        total_in += usage["input_tokens"]
        total_out += usage["output_tokens"]
        # Google reports reasoning tokens apart from the answer; the others include them.
        if row.get("source_id") == "google_api":
            total_out += usage.get("thinking_tokens") or 0
        counted += 1
    return total_in, total_out, counted


def print_cost(spec: dict[str, Any], rows: dict[str, dict[str, Any]], total_occupations: int) -> None:
    total_in, total_out, counted = usage_totals(rows)
    if not counted:
        return
    price_in, price_out = spec["usd_per_mtok"]
    spent = (total_in * price_in + total_out * price_out) / 1_000_000
    print(
        f"  {spec['label']}: {counted} scored, {total_in:,} input and {total_out:,} output tokens, "
        f"about ${spent:.2f} at list price; about ${spent / counted * total_occupations:.0f} "
        f"for all {total_occupations} at this rate."
    )


# ---------- Modes ----------

def shorten(value: Any, limit: int = 90) -> Any:
    """A copy of a request body with long strings cut, for printing."""
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit].rstrip() + f"... [{len(value)} characters]"
    if isinstance(value, list):
        return [shorten(item, limit) for item in value]
    if isinstance(value, dict):
        return {key: shorten(item, limit) for key, item in value.items()}
    return value


def dry_run(
    selected: dict[str, dict[str, Any]],
    pending: dict[str, list[dict[str, Any]]],
    subset: list[dict[str, Any]],
    prompt_variant: str,
) -> None:
    include_market = prompt_variant == PROMPT_WITH_MARKET
    prompt_chars = sum(len(SYSTEM_PROMPT) + len(build_user_prompt(o, include_market)) for o in subset)
    print("Dry run: nothing is sent and nothing is written.")
    print(f"Prompt variant: {prompt_variant}")
    print(
        f"Occupations selected: {len(subset)}. Text to send per model: {prompt_chars:,} characters "
        f"(very roughly {prompt_chars // 4:,} tokens; the answers and the reasoning are extra)."
    )
    for alias, spec in selected.items():
        state = "set" if os.environ.get(spec["key_env"]) else "MISSING"
        print(f"\n{spec['label']} ({alias}): model {spec['model']}, effort {spec['effort']}")
        print(f"  key {spec['key_env']}: {state}. Pending: {len(pending[alias])} occupations.")
        if not subset:
            continue
        build_request, _read, _source = PROVIDERS[spec["provider"]]
        url, headers, payload = build_request(spec, f"<{spec['key_env']}>", build_user_prompt(subset[0], include_market))
        print(f"  POST {url}")
        print(f"  headers: {json.dumps(headers, ensure_ascii=False)}")
        print("  body: " + json.dumps(shorten(payload), ensure_ascii=False, indent=2).replace("\n", "\n  "))


def check(selected: dict[str, dict[str, Any]], occupation: dict[str, Any], prompt_variant: str) -> int:
    """One real request per model, to confirm the key and the request format work."""
    failures = 0
    for alias, spec in selected.items():
        key = os.environ.get(spec["key_env"])
        if not key:
            print(f"{spec['label']}: SKIPPED, {spec['key_env']} is not set.")
            failures += 1
            continue
        try:
            row = score_one(spec, key, occupation, prompt_variant, retries=0)
        except Exception as error:  # noqa: BLE001 - report whatever the provider said
            print(f"{spec['label']}: FAILED. {error}")
            failures += 1
            continue
        usage = row["usage"]
        print(
            f"{spec['label']}: OK. {occupation['cno_4d']} {occupation['label']} -> exposure {row['exposure']}, "
            f"served by {row['served_model']}, {usage['input_tokens']} input and {usage['output_tokens']} output tokens."
        )
    return failures


def run(
    selected: dict[str, dict[str, Any]],
    pending: dict[str, list[dict[str, Any]]],
    existing: dict[str, dict[str, dict[str, Any]]],
    output_dir: Path,
    prompt_variant: str,
    workers: int,
    retries: int,
) -> None:
    lock = threading.Lock()
    broken: dict[str, str] = {}
    declined: dict[str, dict[str, str]] = {alias: {} for alias in selected}
    failed: dict[str, dict[str, str]] = {alias: {} for alias in selected}
    # Interleave the models so that all of them advance together.
    per_model = [[(alias, occupation) for occupation in pending[alias]] for alias in selected]
    tasks = [item for group in itertools.zip_longest(*per_model) for item in group if item is not None]
    total = len(tasks)

    def work(alias: str, occupation: dict[str, Any]) -> tuple[str, dict[str, Any] | None, str]:
        if alias in broken:
            return "skipped", None, broken[alias]
        try:
            row = score_one(selected[alias], os.environ[selected[alias]["key_env"]], occupation, prompt_variant, retries)
            return "ok", row, ""
        except ConfigError as error:
            with lock:
                broken.setdefault(alias, str(error))
            return "config", None, str(error)
        except ModelDeclined as error:
            return "declined", None, str(error)
        except Exception as error:  # noqa: BLE001 - one bad occupation must not stop the run
            return "failed", None, str(error)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
        futures = {executor.submit(work, alias, occupation): (alias, occupation) for alias, occupation in tasks}
        for index, future in enumerate(as_completed(futures), start=1):
            alias, occupation = futures[future]
            code = occupation["cno_4d"]
            outcome, row, message = future.result()
            prefix = f"[{index}/{total}] {selected[alias]['label']} · {code} {occupation['label']}"
            if outcome == "ok" and row is not None:
                with lock:
                    existing[alias][code] = row
                    save_rows(scores_path(output_dir, selected[alias]), existing[alias])
                print(f"{prefix}: exposure {row['exposure']}, confidence {row['confidence']}", flush=True)
            elif outcome == "declined":
                declined[alias][code] = message
                print(f"{prefix}: DECLINED, {message}", flush=True)
            elif outcome == "config":
                print(f"{prefix}: STOPPING this model. {message}", flush=True)
            elif outcome == "failed":
                failed[alias][code] = message
                print(f"{prefix}: ERROR, {message}", flush=True)

    summary = {
        "generated": date.today().isoformat(),
        "prompt_variant": prompt_variant,
        "models": {
            alias: {
                "model": spec["model"],
                "effort": spec["effort"],
                "scored_in_file": len(existing[alias]),
                "stopped": broken.get(alias),
                "declined": declined[alias],
                "failed": failed[alias],
            }
            for alias, spec in selected.items()
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "run_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print("\nRun finished")
    for alias, spec in selected.items():
        line = f"  {spec['label']}: {len(existing[alias])} scored in file"
        if declined[alias]:
            line += f", {len(declined[alias])} declined"
        if failed[alias]:
            line += f", {len(failed[alias])} failed (run again to retry them)"
        if alias in broken:
            line += f". Stopped early: {broken[alias]}"
        print(line)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", default=",".join(MODELS), help=f"comma-separated, from: {', '.join(MODELS)}")
    parser.add_argument("--input", default=None, help="occupation details file (default: the current build's)")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--env-file", default=str(DEFAULT_ENV_FILE))
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=None)
    parser.add_argument("--max-items", type=int, default=None)
    parser.add_argument("--workers", type=int, default=4, help="requests in flight at once, across all models")
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--force", action="store_true", help="score again even where a score exists")
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument(
        "--with-market-figures",
        action="store_true",
        help="add the SEPE contract and job-seeker figures to the prompt, as for the scores published before December 2026",
    )
    variant.add_argument(
        "--without-market-figures",
        action="store_true",
        help="the default: send the official description only (kept so that earlier commands still work)",
    )
    parser.add_argument("--dry-run", action="store_true", help="show what would be sent; send nothing")
    parser.add_argument("--check", action="store_true", help="one small real request per model; writes nothing")
    parser.add_argument("--compare-only", action="store_true", help="rebuild the comparison from saved scores")
    parser.add_argument(
        "--adopt-median",
        action="store_true",
        help="write the median of the models to data/ai_scores_4d.json, the scores the site publishes; sends nothing",
    )
    args = parser.parse_args()

    aliases = [alias.strip() for alias in args.models.split(",") if alias.strip()]
    unknown = [alias for alias in aliases if alias not in MODELS]
    if unknown or not aliases:
        raise SystemExit(f"Unknown model: {', '.join(unknown) or '(none)'}. Choose from: {', '.join(MODELS)}")
    selected = {alias: MODELS[alias] for alias in aliases}
    output_dir = Path(args.output_dir)
    prompt_variant = PROMPT_WITH_MARKET if args.with_market_figures else PROMPT_WITHOUT_MARKET

    if args.compare_only:
        comparison = write_comparison(output_dir, selected)
        if comparison:
            print_comparison(comparison)
        return

    occupations = load_occupations(Path(args.input) if args.input else default_input_file())
    if args.adopt_median:
        adopt_median(output_dir, selected, occupations)
        return

    load_env(Path(args.env_file))
    subset = occupations[args.start:args.end]
    if args.max_items is not None:
        subset = subset[:args.max_items]

    existing = {alias: load_rows(scores_path(output_dir, spec)) for alias, spec in selected.items()}
    # One file holds one method. Scores made with another prompt or another reasoning
    # setting must not end up next to these, so they go to a different folder.
    for alias, rows in existing.items():
        settings = (prompt_variant, selected[alias]["effort"])
        other = sorted({(row.get("prompt_variant"), row.get("effort")) for row in rows.values()} - {settings}, key=str)
        if other:
            raise SystemExit(
                f"{scores_path(output_dir, selected[alias])} holds scores made with other settings "
                f"({'; '.join(f'prompt {p}, effort {e}' for p, e in other)}). "
                "Choose another --output-dir for this run, or move that file away first."
            )
    pending = {
        alias: [o for o in subset if args.force or o["cno_4d"] not in existing[alias]]
        for alias in selected
    }

    if args.dry_run:
        dry_run(selected, pending, subset, prompt_variant)
        return
    if args.check:
        if not subset:
            raise SystemExit("No occupation selected to check with.")
        raise SystemExit(1 if check(selected, subset[0], prompt_variant) else 0)

    missing = [spec["key_env"] for alias, spec in selected.items() if pending[alias] and not os.environ.get(spec["key_env"])]
    if missing:
        raise SystemExit(
            f"Missing API key: {', '.join(missing)}. Add it to {args.env_file}, "
            "or leave that model out with --models."
        )

    print(f"Prompt variant: {prompt_variant}")
    for alias, spec in selected.items():
        print(f"{spec['label']}: {len(existing[alias])} already scored, {len(pending[alias])} to score now")
    started = time.time()
    if any(pending.values()):
        run(selected, pending, existing, output_dir, prompt_variant, args.workers, args.retries)
        print(f"Elapsed: {time.time() - started:.0f} s")

    print("\nCost so far (rough, from the token counts each provider reports)")
    for alias, spec in selected.items():
        print_cost(spec, existing[alias], len(occupations))
    comparison = write_comparison(output_dir, selected)
    if comparison:
        print_comparison(comparison)
        print(f"\nWrote {output_dir / 'comparison.csv'} and comparison.json")


if __name__ == "__main__":
    main()
