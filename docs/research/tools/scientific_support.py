#!/usr/bin/env python3
"""Deterministic scientific-support evidence preparation and bounded retrieval.

Builds derived research-support artifacts from authoritative repository sources
(no network, no LLM calls, no mutation of research evidence). The generated
files under docs/research/support/ are a rebuildable cache; originals remain
authoritative.

Examples
--------
python docs/research/tools/scientific_support.py build
python docs/research/tools/scientific_support.py briefing
python docs/research/tools/scientific_support.py family endgame_exact
python docs/research/tools/scientific_support.py card M1474
python docs/research/tools/scientific_support.py transfer --json
python docs/research/tools/scientific_support.py power --id M1474
python docs/research/tools/scientific_support.py contamination --id M1461
python docs/research/tools/scientific_support.py verify
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Iterable

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

try:
    import research_evidence as evidence_tool
except Exception:  # pragma: no cover - defensive for isolated imports
    evidence_tool = None

SUPPORT_REL = "docs/research/support"
DATA_REL = "docs/research/support/data"

ID_FILE_RE = re.compile(r"^(M|EX)[-_]?(\d{3,4})(?![0-9])", re.I)
ID_ANY_RE = re.compile(r"(?<![A-Za-z0-9])(M|EX)[-_]?(\d{3,4})(?![0-9])", re.I)
DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
MISSING = object()

FAMILY_DESCRIPTIONS = {
    "movegen_and_core_integrity": "Legal move generation, public-information boundaries, parity, transactions, caching and foundational correctness.",
    "endgame_exact": "Exact/bounded endgame solving, bag-empty or low-bag play, rackout, threshold changes and pre-endgame evaluation.",
    "learned_evaluator_and_spatial": "Learned, spatial, static or distilled evaluation and proposal mechanisms including feature/training work.",
    "opponent_modeling_and_inference": "Opponent rack/world inference, belief/posterior updates, reply modeling and defensive estimation.",
    "paired_sampling_and_variance": "Common random numbers, paired worlds/trials, antithetic or correlated sampling and variance-reduction mechanisms.",
    "candidate_support_and_allocation": "Root candidate support, candidate width/pool construction, trial allocation, ranking/selection and risk/CVaR policies.",
    "depth2_search": "Depth-2/two-ply or selective-two-ply search objectives and rollout mechanisms.",
    "clock_deadline_runtime": "Decision deadlines, budgets, timing, cooperative cancellation, parallelism, caching, throughput and runtime feasibility.",
    "evaluation_utility_and_risk": "Static-evaluation/leave/utility objectives, risk preferences, margin terms, score-sacrifice guards and exchange utility.",
    "selfplay_and_generation": "Self-play, data collection/generation, distillation/training pipelines and corpus construction.",
    "competitive_panel_characterization": "External-engine screens/confirmations, competitive characterization, champion/baseline comparisons and strength trajectory.",
    "diagnostic_postmortem_and_review": "Retrospective diagnosis, postmortems, forensic loss analysis, feasibility/preflight studies and audits.",
    "unspecified": "Mechanism could not be classified deterministically from the available text; inspect original evidence.",
}

FAMILY_RULES: list[tuple[str, str]] = [
    ("endgame_exact", r"endgame|bagless|bag[-_ ]empty|bag[-_ ]?0\b|rackout|threshold[-_ ]?10|threshold10|witness|pre[-_ ]endgame|empty bag|tile threshold"),
    ("diagnostic_postmortem_and_review", r"postmortem|retrospective\s+(?:diagnostic|postmortem|analysis|review)|forensic|failure.mode\s+(?:postmortem|review)|preflight|feasibility\s+(?:gate|study|diagnostic)"),
    ("depth2_search", r"depth[-_ ]?2|two[-_ ]ply|selective two|\bd2\b|peg1|pegasus|full depth|focused depth"),
    ("opponent_modeling_and_inference", r"opponent[-_ ]?(?:rack|belief|inference|model|reply|replies|style)|rack inference|range.?finder|belief|posterior|history[-_ ]aware|hidden[-_ ]rack|world inference|softmax reply|reply eval|reply model"),
    ("paired_sampling_and_variance", r"common[-_ ]rack|paired[-_ ]trial|pair_trial|paired sampling|paired sample|common random|\bcrn\b|antithetic|correlated sampling|shared[-_ ]world|common[-_ ]world|variance reduction|sampling variance|particle|determiniz"),
    ("learned_evaluator_and_spatial", r"spatial|learned|neural|convolution|predictor|teacher|distill|training data|feature model|win[-_ ]probability|winprob|calibrat.*model"),
    ("movegen_and_core_integrity", r"movegen|move generation|gaddag|tile invariant|transactional|public[-_ ]information|public state|canonical.*order|unseen order|native/py|native-python|parity|foundational|remediation|board representation|cross[-_ ]mask|trie|tile conservation"),
    ("candidate_support_and_allocation", r"root support|root action|candidate[-_ ]?pool|candidate[-_ ]?width|trial allocation|adaptive allocation|trial budget|ocba|halving|cvar|top[-_ ]?\d+.*(?:support|width|candidate)|root[-_ ]selection|ranking and selection|regret racing|budget allocation|pareto.*pool|pareto.*support"),
    ("clock_deadline_runtime", r"deadline|clock|timing|throughput|latency|timeout|time[-_ ]bank|cooperative|parallel|batch|cache|concurrency|interrupt|runtime|wall[-_ ]clock|compute[-_ ]budget"),
    ("selfplay_and_generation", r"self[-_ ]?play|reinforcement|corpus|dataset|data collection|teacher[-_ ]labelled|teacher-labelled|synthetic data|label generation|policy distillation"),
    ("evaluation_utility_and_risk", r"utility|expected value|wdl|risk[-_ ]|objective|margin|score[-_ ]sacrifice|guard|heuristic|score[-_ ]exchange|exchange selection|leave|equity|spread objective|score rate|klv2"),
    ("competitive_panel_characterization", r"macondo|quackle|raw[: ]?siu|tournament|panel|confirmation|screen vs|characterization|champion|baseline|match points|external comparator|strength trajectory"),
    ("diagnostic_postmortem_and_review", r"diagnostic|audit|loss analysis|decomposition"),
]

DIRECTION_TO_FAMILY = {
    "paired_sampling": "paired_sampling_and_variance",
    "sampling_or_variance": "paired_sampling_and_variance",
    "depth2_search": "depth2_search",
    "trial_budget": "candidate_support_and_allocation",
    "candidate_width": "candidate_support_and_allocation",
    "opponent_leave": "evaluation_utility_and_risk",
    "leave_or_utility": "evaluation_utility_and_risk",
    "canonical_order": "movegen_and_core_integrity",
    "endgame": "endgame_exact",
    "spatial_learned_proposal": "learned_evaluator_and_spatial",
}

# Known correction-item -> implementation surface for contamination triage.
# These are triage links, not claims that every experiment in a family was harmed.
FOUNDATION_SURFACE_KEYWORDS = {
    "FOUND-INFO-01": r"public|unseen|order|sampling|world|candidate|canonical",
    "FOUND-ATOM-02": r"exchange|apply|transition|state|refresh|shuffle",
    "FOUND-INV-03": r"invariant|tile|rack|snapshot|state",
    "FOUND-EXACT-04": r"endgame|exact|proof|cache|bagless|threshold",
    "FOUND-EVAL-05": r"evaluat|leave|equity|klv2|utility|margin|exposure|static",
    "FOUND-BUDGET-06": r"deadline|clock|timing|timeout|budget|interrupt|search",
    "FOUND-CONFIG-07": r"thread|global|config|isolation|depth[-_ ]?2|search",
    "FOUND-PARITY-08": r"native|python|parity|generation|transition|search",
    "FOUND-MOVEGEN-09": r"movegen|move generation|board|legal|cache|anchor",
    "FOUND-SUBSYSTEMS-10": r"governance|coverage|documentation|subsystem",
    "FOUND-INTEGRATION-11": r"prerequisite|restriction|reconcil|integration|governance",
}


def now_iso() -> str:
    return dt.datetime.now(tz=dt.timezone.utc).isoformat()


def canonical_id(value: Any) -> str | None:
    m = ID_ANY_RE.search(str(value or ""))
    if not m:
        return None
    return m.group(1).upper() + m.group(2)


def id_number(eid: str) -> int:
    m = re.search(r"(\d+)", str(eid or ""))
    return int(m.group(1)) if m else -1


def rel_path(root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except Exception:
        return str(path).replace("\\", "/")


def read_text(path: Path, limit: int | None = None) -> str | None:
    try:
        if limit:
            with path.open("r", encoding="utf-8-sig", errors="replace") as f:
                return f.read(limit)
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None


def read_json(path: Path, max_bytes: int = 2_500_000) -> tuple[Any, str | None]:
    try:
        if path.stat().st_size > max_bytes:
            return None, f"file exceeds {max_bytes} bytes"
        return json.loads(path.read_text(encoding="utf-8-sig", errors="replace")), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def finite_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        f = float(value)
        return f if math.isfinite(f) else None
    if isinstance(value, str):
        s = value.strip().replace(",", "").replace("+", "")
        try:
            f = float(s)
            return f if math.isfinite(f) else None
        except ValueError:
            return None
    return None


def ci_pair(value: Any) -> list[float] | None:
    if isinstance(value, (list, tuple)) and len(value) == 2:
        a, b = finite_number(value[0]), finite_number(value[1])
        if a is not None and b is not None:
            return sorted([a, b])
    return None


def approx_tokens(text: str) -> int:
    return int(math.ceil(len(text or "") / 4.0))


def json_dump(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def strip_md(text: str) -> str:
    return re.sub(r"[*_`]", "", str(text or ""))


def clean_space(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def excerpt(text: Any, limit: int = 700) -> str | None:
    s = clean_space(str(text or ""))
    if not s:
        return None
    return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"


# ---------------------------------------------------------------------------
# Source parsing
# ---------------------------------------------------------------------------

def classify_outcome(text: Any) -> str:
    if evidence_tool is not None:
        try:
            return evidence_tool.classify_outcome(text)
        except Exception:
            pass
    t = str(text or "").lower()
    if not t:
        return "unrecorded"
    if any(k in t for k in ("integrity stop", "infrastructure failure", "aborted", "invalid", "stopped")):
        return "invalid_or_aborted"
    if any(k in t for k in ("screen gate passed", "screen passed", "confirmation required", "advance to confirmation", "pending validation")):
        return "pending_validation"
    if any(k in t for k in ("confirmation gate failed", "screen gate failed", "gate failed", "no advance", "did not replicate", "not replicated", "regressed", "rejected", "falsified")):
        return "no_advance"
    if any(k in t for k in ("accepted", "adopted", "promoted", "validated improvement")) and not any(
        k in t for k in ("no adoption", "no default", "not accepted", "not adopted", "no advance")
    ):
        return "accepted"
    if "inconclusive" in t:
        return "inconclusive"
    if any(k in t for k in ("diagnostic", "postmortem", "retrospective", "feasibility", "preflight", "audit", "verification", "observational", "disposition", "complete")):
        return "diagnostic"
    return "recorded"


def historical_verdict(outcome_text: Any) -> str:
    t = str(outcome_text or "").lower()
    if not t.strip():
        return "unrecorded"
    if any(k in t for k in ("integrity stop", "infrastructure failure", "aborted", "clock audit failed", "invalid before", "invalid collection", "config invalid", "configuration invalid", "stopped:", "timeout")):
        return "invalid_or_infrastructure_stop"
    if any(k in t for k in ("integrity defect", "public-state determinism violated", "determinism violated")):
        return "diagnostic_integrity_defect"
    if any(k in t for k in ("did not replicate", "not replicat", "confirmation gate failed", "confirmation failed", "failed confirmation", "confirmation: no", "independent confirmation failed")):
        return "confirmation_failed"
    if any(k in t for k in ("screen gate failed", "screen failed", "screen no-go", "screen not passed", "screen gate false")):
        return "screen_failed"
    if any(k in t for k in ("screen gate passed", "screen passed", "passed its screen", "confirmation required", "advance to confirmation", "confirmation only", "pending validation")):
        return "screen_passed_pending_confirmation"
    if "inconclusive" in t:
        return "inconclusive"
    if any(k in t for k in ("accepted", "adopted", "promoted")) and not any(k in t for k in ("no adoption", "no default", "not accepted", "not adopted", "no advance", "no default change")):
        return "accepted_or_adopted_recorded"
    if any(k in t for k in ("gate failed", "gates_failed", "gates failed", "no advance", "no-go", "no go", "falsified", "not supported", "below practical gate", "rejected", "failed its", "failed gate", "closed / regressed")):
        return "gate_failed_or_no_advance"
    if any(k in t for k in ("diagnostic", "postmortem", "retrospective", "feasibility", "preflight", "audit only", "complete", "observational", "disposition")):
        return "diagnostic_or_feasibility"
    if "preregistered" in t or "pending" in t or "reserved" in t:
        return "pending_or_preregistered"
    return "recorded"


def infer_family(text: str, direction: str | None = None) -> str:
    t = str(text or "").lower()
    if not t.strip():
        return "unspecified"
    for family, pattern in FAMILY_RULES:
        if re.search(pattern, t, re.I):
            return family
    if direction and direction in DIRECTION_TO_FAMILY:
        return DIRECTION_TO_FAMILY[direction]
    return "unspecified"


def classify_failure(row: dict[str, Any]) -> tuple[str, str]:
    """Evidence-bounded retrospective classification; historical verdict is kept separately."""
    text = " ".join(str(row.get(k) or "") for k in ("historical_outcome", "outcome_excerpt", "registry_result"))
    t = text.lower()
    mp = finite_number(row.get("match_point_effect"))
    ci = ci_pair(row.get("match_point_ci95"))
    verdict = row.get("historical_verdict")
    if verdict in ("invalid_or_infrastructure_stop",):
        return "invalid_or_aborted_execution", "historical integrity/infrastructure stop or explicit invalidity"
    if verdict == "diagnostic_integrity_defect":
        return "implementation_or_integrity_defect_identified", "record explicitly demonstrates an integrity/determinism defect; not a strength result"
    if verdict in ("accepted_or_adopted_recorded",):
        return "historical_acceptance_adoption_recorded", "record says accepted/adopted; not independently revalidated here"
    if verdict == "confirmation_failed" or ("screen" in t and ("did not replicate" in t or "not replicated" in t)):
        return "proxy_transfer_failure", "positive screen followed by failed confirmation or explicit non-replication"
    if any(k in t for k in ("activation gate", "changed only", "changed actions", "action changes", "below activation", "insufficient activation")):
        if any(k in t for k in ("below", "failed", "gate failed", "not passed")):
            return "insufficient_activation", "recorded action-change/activation criterion failed"
    if any(k in t for k in ("clock gate failed", "over clock", "deadline", "exceeded", "timeout", "timing gate failed", "0/20 roots complete", "feasibility gate failed", "memory")):
        if any(k in t for k in ("failed", "exceeded", "over", "0/20", "inconclusive", "not supported")):
            return "computational_or_clock_infeasibility", "recorded timing/clock/feasibility failure"
    if mp is not None:
        if mp < 0 and ci and ci[1] < 0:
            return "demonstrated_harm_on_recorded_metric", "negative point estimate with recorded 95% interval entirely below zero"
        if mp < 0:
            return "evidence_against_or_no_practical_benefit", "negative point estimate; interval may include zero"
        if ci and ci[0] > 0 and verdict in ("gate_failed_or_no_advance", "screen_failed"):
            return "gate_failed_despite_positive_interval", "recorded gate/decision failed despite positive interval; inspect criteria"
        if ci and ci[0] <= 0 <= ci[1]:
            return "statistical_inconclusiveness", "95% interval includes zero"
    if verdict == "screen_failed":
        return "screen_gate_failed", "recorded screen gate failed"
    if verdict == "inconclusive":
        return "statistical_inconclusiveness", "recorded inconclusive outcome"
    if verdict in ("diagnostic_or_feasibility",):
        return "diagnostic_only_no_strength_verdict", "recorded diagnostic/feasibility/audit outcome"
    if verdict == "pending_or_preregistered":
        return "pending_no_outcome", "record not completed or outcome pending"
    if verdict == "unrecorded":
        return "unclassified_insufficient_evidence", "no recorded outcome text available"
    return "other_recorded_failure_or_closure", "recorded closure not mapped to a narrower deterministic class"


def parse_registry(root: Path) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    p = root / "ai-vault-scrabble" / "AI_Vault" / "EXPERIMENT_REGISTRY.md"
    text = read_text(p) or ""
    for ln, line in enumerate(text.splitlines(), 1):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        m = ID_ANY_RE.match(cells[0])
        if not m:
            continue
        eid = m.group(1).upper() + m.group(2)
        out[eid].append({
            "id": eid, "raw_id": cells[0], "hypothesis": cells[1], "sample": cells[2],
            "result": cells[3], "record": cells[4], "line_no": ln,
            "path": rel_path(root, p),
        })
    return out


def choose_registry_row(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not rows:
        return None
    def score(r: dict[str, Any]) -> tuple[int, int, int]:
        res = str(r.get("result") or "")
        low = res.lower()
        pending_penalty = -4 if ("preregistered" in low or "implementation pending" in low or "pending" in low[:80]) else 0
        definitive = sum(2 for k in ("closed", "failed", "passed", "no advance", "accepted", "adopted", "disposition", "complete", "no-go", "gate", "validated", "retain") if k in low)
        return (pending_penalty + definitive, len(res), r.get("line_no", 0))
    return max(rows, key=score)


def parse_experiments(root: Path) -> tuple[dict[str, dict[str, Any]], list[str]]:
    out: dict[str, dict[str, Any]] = {}
    issues: list[str] = []
    p = root / "docs" / "research" / "EXPERIMENTS.jsonl"
    if not p.is_file():
        return out, issues
    text = read_text(p) or ""
    if evidence_tool is not None:
        objs, raw_issues = evidence_tool.iter_json_objects(text)
        issues.extend(raw_issues)
    else:
        objs, raw_issues = [], []
        dec = json.JSONDecoder(); i = 0
        while i < len(text):
            if text[i].isspace():
                i += 1; continue
            try:
                obj, end = dec.raw_decode(text, i)
                if isinstance(obj, dict): objs.append(obj)
                i = end
            except Exception as exc:
                issues.append(str(exc)); break
    for obj in objs:
        eid = canonical_id(obj.get("experiment") or obj.get("id") or obj.get("experiment_id"))
        if eid:
            out[eid] = obj
    return out, issues


def parse_foundation(root: Path) -> dict[str, Any]:
    base = root / "docs" / "research" / "foundation"
    register, rerr = read_json(base / "REMEDIATION_REGISTER.json", 2_500_000)
    identities, ierr = read_json(base / "PRODUCTION_IDENTITIES.json", 2_500_000)
    return {
        "register": register if isinstance(register, dict) else None,
        "register_error": rerr,
        "identities": identities if isinstance(identities, dict) else None,
        "identities_error": ierr,
        "register_path": "docs/research/foundation/REMEDIATION_REGISTER.json",
        "identities_path": "docs/research/foundation/PRODUCTION_IDENTITIES.json",
    }


def artifact_roles(name: str) -> set[str]:
    low = name.lower()
    roles: set[str] = set()
    rules = [
        ("preregistration", r"preregistration|prereg"),
        ("closeout", r"closeout|integrity_stop"),
        ("results_md", r"results.*\.md$"),
        ("results_json", r"results.*\.json$"),
        ("summary", r"summary.*\.json$"),
        ("diagnostic", r"diagnostic.*\.json$"),
        ("postmortem", r"postmortem"),
        ("preflight", r"preflight"),
        ("disposition", r"disposition"),
        ("audit", r"audit.*\.json$"),
        ("freeze", r"freeze.*\.json$"),
        ("panel", r"panel.*\.json$"),
        ("progress", r"progress.*\.jsonl$"),
        ("turns", r"turns.*\.jsonl$"),
        ("script", r"\.py$"),
        ("log", r"\.log$"),
    ]
    for role, pat in rules:
        if re.search(pat, low):
            roles.add(role)
    if not roles:
        roles.add("other")
    return roles


def index_artifacts(root: Path) -> dict[str, list[dict[str, Any]]]:
    ve = root / "ai-vault-scrabble" / "AI_Vault" / "experiments"
    by: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    if not ve.is_dir():
        return by
    for p in sorted(ve.iterdir(), key=lambda x: x.name):
        m = ID_FILE_RE.match(p.name)
        if not m:
            continue
        eid = m.group(1).upper() + m.group(2)
        try:
            st = p.stat()
        except OSError:
            continue
        if p.is_file():
            by[eid].append({
                "name": p.name, "path": rel_path(root, p), "size": st.st_size,
                "mtime_ms": int(st.st_mtime * 1000),
                "roles": sorted(artifact_roles(p.name)),
                "_abs": str(p),
            })
            continue
        if not p.is_dir():
            continue
        # Experiment data directories can contain primary evidence directly
        # (e.g., M-926/{results.json,disposition.md}); index direct files and
        # record bounded recursive counts without loading large raw traces.
        direct_files = []
        nested_files = 0
        nested_bytes = 0
        try:
            for sub in sorted(p.iterdir(), key=lambda x: x.name):
                if not sub.is_file():
                    continue
                st_sub = sub.stat()
                direct_files.append({
                    "name": f"{p.name}/{sub.name}", "path": rel_path(root, sub),
                    "size": st_sub.st_size, "mtime_ms": int(st_sub.st_mtime * 1000),
                    "roles": sorted(artifact_roles(sub.name)), "_abs": str(sub),
                })
                nested_files += 1
                nested_bytes += st_sub.st_size
            for dirpath, _dirnames, filenames in os.walk(p):
                # skip __pycache__ noise
                if os.path.basename(dirpath) == "__pycache__":
                    continue
                for fn in filenames:
                    if dirpath == str(p):
                        continue
                    nested_files += 1
                    try:
                        nested_bytes += os.path.getsize(os.path.join(dirpath, fn))
                    except OSError:
                        pass
        except OSError:
            pass
        by[eid].extend(direct_files)
        by[eid].append({
            "name": p.name + "/", "path": rel_path(root, p), "size": nested_bytes,
            "mtime_ms": int(st.st_mtime * 1000), "roles": ["data_directory"],
            "nested_file_count": nested_files, "_abs": str(p),
            "note": "Directory entry; recursive counts only, no bulk file contents loaded.",
        })
    return by


def artifact_preference(a: dict[str, Any]) -> tuple[int, int, str]:
    low = a["name"].lower()
    penalty = 0
    for bad in ("smoke", "preflight", "amendment", "adendum", "addendum", "correction", "partial", "invalid", "pre_native", "old"):
        if bad in low:
            penalty += 4
    penalty += 2 if "disposition" in low and not any("closeout" in n or "results" in n for n in [low]) else 0
    return (penalty, a["size"], a["name"])


def key_artifacts(entries: list[dict[str, Any]]) -> dict[str, list[str]]:
    groups: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for a in entries:
        for role in a["roles"]:
            groups[role].append(a)
    out: dict[str, list[str]] = {}
    for role in ("closeout", "results_md", "results_json", "summary", "diagnostic", "postmortem",
                 "disposition", "preregistration", "freeze", "audit", "panel"):
        vals = groups.get(role) or []
        if not vals:
            continue
        vals = sorted(vals, key=artifact_preference)
        out[role] = [a["path"] for a in vals[:4]]
    return out


# ---------------------------------------------------------------------------
# Evidence extraction
# ---------------------------------------------------------------------------

def numeric_from_docs(docs: list[tuple[str, str, dict[str, Any]]]) -> dict[str, Any]:
    """Extract normalized fields from small structured result/summary/diagnostic docs."""
    out: dict[str, Any] = {}
    sources: dict[str, str] = {}

    def put(key: str, value: Any, source: str):
        if value is None or value == "":
            return
        if key not in out:
            out[key] = value
            sources[key] = source

    for name, path, d in docs:
        low = name.lower()
        # Direct paired-panel summary schema.
        for key, candidates in (
            ("mp", ("paired_delta_mp", "delta_mp", "mp_delta_mean", "mp_delta")),
            ("mp_ci", ("paired_delta_mp_ci95", "mp_ci95", "mp_delta_ci95")),
            ("spread", ("paired_delta_spread", "delta_spread", "spread_delta_mean", "spread_delta")),
            ("spread_ci", ("paired_delta_spread_ci95", "spread_ci95", "spread_delta_ci95")),
        ):
            for k in candidates:
                if k in d:
                    val = ci_pair(d[k]) if key.endswith("_ci") else finite_number(d[k])
                    if val is not None:
                        put(key, val, path); break
        if isinstance(d.get("metrics"), dict):
            md = d["metrics"]
            for key, candidates in (
                ("mp", ("paired_delta_mp", "delta_mp", "mp_delta_mean", "mp_delta")),
                ("mp_ci", ("paired_delta_mp_ci95", "mp_ci95", "mp_delta_ci95")),
                ("spread", ("paired_delta_spread", "delta_spread", "spread_delta_mean", "spread_delta")),
                ("spread_ci", ("paired_delta_spread_ci95", "spread_ci95", "spread_delta_ci95")),
            ):
                for k in candidates:
                    if k in md:
                        val = ci_pair(md[k]) if key.endswith("_ci") else finite_number(md[k])
                        if val is not None: put(key, val, path); break
        # W-D-L / sample descriptors.
        for key in ("control_wdl", "candidate_wdl", "games_per_arm", "games", "roots", "views",
                    "positions", "decisions", "paired_worlds", "action_changes", "field_value"):
            if key in d and d[key] is not None:
                put(key, d[key], path)
        clusters = d.get("clusters")
        if isinstance(clusters, list) and clusters:
            put("n_clusters", len(clusters), path)
            put("clusters_raw", [c for c in clusters if isinstance(c, dict)], path)
        rows = d.get("rows")
        if isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows[:10]):
            for metric_key in ("mp_delta", "delta_mp", "position_mean_delta"):
                vals = [finite_number(r.get(metric_key)) for r in rows]
                vals = [v for v in vals if v is not None]
                if vals:
                    put("row_metric", metric_key, path)
                    put("row_values", vals, path)
                    break
            s_vals = [finite_number(r.get("spread_delta")) for r in rows]
            s_vals = [v for v in s_vals if v is not None]
            if s_vals:
                put("row_spread_values", s_vals, path)
        # Gates, clock and cost.
        gate = d.get("gate")
        if isinstance(gate, dict):
            put("gate_dict", {str(k): v for k, v in list(gate.items())[:16] if isinstance(v, (bool, int, float, str))}, path)
        for key in ("advance_screen", "advance_screen_gate", "confirmation_gate_passed", "gate_passed",
                    "clock_gate_passed", "official_seeds_used", "strength_inference_permitted",
                    "adoption_authorized", "status", "classification", "stage", "disposition"):
            if key in d and isinstance(d[key], (bool, int, float, str)):
                put(key, d[key], path)
        wall = d.get("candidate_wall_ms")
        if isinstance(wall, dict):
            put("candidate_wall_ms", {k: finite_number(v) for k, v in list(wall.items())[:8] if finite_number(v) is not None}, path)
        for key in ("max_decision_wall_ms", "median_root_wall_ms", "max_root_wall_ms", "elapsed_seconds"):
            if key in d and finite_number(d[key]) is not None:
                put(key, finite_number(d[key]), path)
        diff = d.get("action_differences")
        if isinstance(diff, dict):
            put("action_differences", {k: v for k, v in list(diff.items())[:12] if isinstance(v, (int, float, bool, str))}, path)
        for key in ("integrity", "decision_clock_statistics"):
            if isinstance(d.get(key), (dict, bool)):
                put(key, d[key] if not isinstance(d[key], dict) else {str(k): v for k, v in list(d[key].items())[:15] if isinstance(v, (bool, int, float, str))}, path)
        # Values stored under a compact results object.
        if isinstance(d.get("results"), dict):
            rd = d["results"]
            for key, candidates in (
                ("mp", ("delta_mp", "paired_delta_mp", "mp_delta_mean")),
                ("mp_ci", ("mp_ci95", "paired_delta_mp_ci95", "mp_delta_ci95")),
                ("spread", ("delta_spread", "paired_delta_spread", "spread_delta_mean")),
                ("spread_ci", ("spread_ci95", "paired_delta_spread_ci95", "spread_delta_ci95")),
            ):
                for k in candidates:
                    if k in rd:
                        val = ci_pair(rd[k]) if key.endswith("_ci") else finite_number(rd[k])
                        if val is not None: put(key, val, path); break
        # Summary/status text may carry the explicit verdict.
        for key in ("outcome", "verdict", "conclusion", "summary"):
            if isinstance(d.get(key), str) and d[key].strip():
                put("structured_outcome_text", d[key].strip()[:1200], path)
                break
    out["_field_sources"] = sources
    return out


def extract_text_metrics(text: str) -> dict[str, Any]:
    clean = strip_md(text or "")
    out: dict[str, Any] = {}
    sources: list[str] = []

    def ci_after(pos: int) -> list[float] | None:
        chunk = clean[pos:pos + 320]
        m = re.search(r"\[([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)\]", chunk)
        if not m:
            m = re.search(r"\(\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)\s*\)", chunk)
        return ci_pair([m.group(1), m.group(2)]) if m else None

    m = re.search(r"(?:paired\s+)?(?:candidate-minus-control\s+)?(?:terminal[- ]proxy\s+)?(?:match[- ]points?|mp)\s+delta(?:\s+was|\s+of)?\s*:?\s*([+-]?\d+(?:\.\d+)?)", clean, re.I)
    if not m:
        m = re.search(r"(?:paired\s+)?(?:candidate-minus-control\s+)?match[- ]points?\s*:?\s*([+-]?\d+(?:\.\d+)?)\s*(?:\(|,|;|$)", clean, re.I)
    if m:
        out["mp"] = finite_number(m.group(1)); out["mp_ci"] = ci_after(m.end()); sources.append("text:match_points")
    m = re.search(r"(?:mean\s+)?(?:paired\s+)?spread\s+delta(?:\s+was)?\s*:?\s*([+-]?\d+(?:\.\d+)?)", clean, re.I)
    if m:
        out["spread"] = finite_number(m.group(1)); out["spread_ci"] = ci_after(m.end()); sources.append("text:spread_delta")
    m = re.search(r"control\s+w[-/]?d[-/]?l\s*:?\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)", clean, re.I)
    if m:
        out["control_wdl"] = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"; sources.append("text:wdl")
    m = re.search(r"candidate\s+w[-/]?d[-/]?l\s*:?\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)", clean, re.I)
    if m:
        out["candidate_wdl"] = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"; sources.append("text:wdl")
    m = re.search(r"(\d+)\s+fresh\s+(?:seat[- ]swapped\s+)?(?:[A-Za-z0-9/.-]+\s+){0,4}?(clusters?|roots?|games?|positions?|states?)\s*(?:\(|,|;|\s)*?\s*(\d+)?\s*(?:games(?:\s*/?\s*arm|\s+per\s+arm)?|paired\s+worlds?)?", clean, re.I)
    if m:
        unit = m.group(2).lower()
        out["sample_unit"] = unit
        out["sample_n"] = int(m.group(1))
        if m.group(3):
            out["games_per_arm"] = int(m.group(3))
        sources.append("text:sample")
    m = re.search(r"changed\s+(\d+)\s*/\s*(\d+)\s+(?:actions?|roots?|decisions?)", clean, re.I)
    if m:
        out["action_changes"] = int(m.group(1)); out["action_total"] = int(m.group(2)); sources.append("text:action_changes")
    if re.search(r"clock\s+(?:audit|gate)?\s*(?:fail(?:ed|s)?|error)|exceeded[^.\n]{0,25}clock|\bover clock\b|decision[^.\n]{0,30}exceed(?:ed|s)?\s+(?:the\s+)?(?:ceiling|limit|2[,.]?000|2[,.]?100)|selection[^.\n]{0,30}over clock", clean, re.I):
        out["clock_status"] = "failed"; sources.append("text:clock")
    elif re.search(r"clock\s+(?:audit|gate)?\s*pass|zero[^.\n]{0,70}>\s*2,?000|zero[^.\n]{0,50}over\s+2,?000|zero Search decisions over 2,000", clean, re.I):
        out["clock_status"] = "passed"; sources.append("text:clock")
    m = re.search(r"Mean game-total SearchAgent time[^0-9]*([\d.]+)\s*/\s*([\d.]+)\s*ms", clean, re.I)
    if m:
        out["game_total_search_ms_control"] = finite_number(m.group(1))
        out["game_total_search_ms_candidate"] = finite_number(m.group(2))
        sources.append("text:game_total_time")
    m = re.search(r"Action differences:\s*(\{[^\n]+\})", clean, re.I)
    if m:
        try:
            out["action_differences"] = json.loads(m.group(1))
            sources.append("text:action_differences")
        except Exception:
            pass
    m = re.search(r"(\d+)\s*/\s*(\d+)\s+(?:actions?|roots?|decisions?)\s+changed", clean, re.I)
    if m and "action_changes" not in out:
        out["action_changes"] = int(m.group(1)); out["action_total"] = int(m.group(2)); sources.append("text:action_changes")
    out["_text_metric_sources"] = sources
    return out


def extract_prereg_fields(text: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    clean = text or ""
    m = re.search(r"^(?:\ufeff)?#\s+(.+)", clean, re.M)
    if m:
        out["title"] = clean_space(m.group(1))[:300]
    for key, pat in (
        ("baseline", r"^\s*[-*]\s*(?:\*\*)?Control(?:\*\*)?\s*:\s*(.+)$"),
        ("candidate_configuration", r"^\s*[-*]\s*(?:\*\*)?Candidate(?:\*\*)?\s*:\s*(.+)$"),
        ("hypothesis", r"^##+\s*(?:Question|Hypothesis|Objective)[^\n]*\n+(.+?)(?=\n##|\Z)"),
    ):
        m = re.search(pat, clean, re.M | re.I | re.S)
        if m:
            out[key] = excerpt(m.group(1), 900)
    return out


def extract_opponent_rules(text: str) -> dict[str, str | None]:
    t = text or ""
    opponent = None
    m = re.search(r"(Macondo(?:\s+Zig)?\s*v?[\w.+-]*|Quackle(?:\s+[\w.]+)?)", t, re.I)
    if m:
        opponent = m.group(1)[:100]
    lexicon = None
    m = re.search(r"\b(NWL23|CSW24|CSW21|WESPA|ENABLE)\b", t, re.I)
    if m:
        lexicon = m.group(1).upper()
    return {"opponent": opponent, "rules_lexicon": lexicon}


def parse_wdl(value: Any) -> list[int] | None:
    if isinstance(value, str):
        m = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*-\s*(\d+)\s*", value)
        if m:
            return [int(m.group(i)) for i in (1, 2, 3)]
    if isinstance(value, (list, tuple)) and len(value) == 3 and all(isinstance(x, (int, float)) for x in value):
        return [int(x) for x in value]
    return None


def dominant_document(entries: list[dict[str, Any]], role_names: tuple[str, ...]) -> tuple[dict[str, Any] | None, str | None]:
    cands = [a for a in entries if any(r in a["roles"] for r in role_names)]
    if not cands:
        return None, None
    cands = sorted(cands, key=artifact_preference)
    a = cands[0]
    return a, read_text(Path(a["_abs"]), 60_000)


def build_matrix_row(
    root: Path,
    eid: str,
    entries: list[dict[str, Any]],
    registry_rows: list[dict[str, Any]],
    record: dict[str, Any] | None,
    foundation: dict[str, Any],
    power_sources: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    registry = choose_registry_row(registry_rows)
    keys = key_artifacts(entries)
    doc_primary, doc_text = dominant_document(entries, ("closeout", "results_md", "disposition"))
    prereg_entries = [a for a in entries if "preregistration" in a["roles"]]
    prereg_entry = sorted(prereg_entries, key=artifact_preference)[0] if prereg_entries else None
    prereg_text = read_text(Path(prereg_entry["_abs"]), 40_000) if prereg_entry else None
    prereg_fields = extract_prereg_fields(prereg_text or "")
    if not doc_text and prereg_text:
        doc_text = prereg_text
        doc_primary = prereg_entry
    # Structured docs (small, parsed JSON only).
    json_docs: list[tuple[str, str, dict[str, Any]]] = []
    for a in entries:
        if not set(a["roles"]) & {"summary", "diagnostic", "results_json", "postmortem"}:
            continue
        if a["size"] > 2_500_000:
            continue
        obj, err = read_json(Path(a["_abs"]), 2_500_000)
        if err is None and isinstance(obj, dict):
            json_docs.append((a["name"], a["path"], obj))
    struct = numeric_from_docs(json_docs)
    text_metrics = extract_text_metrics(doc_text or "")

    def pick(key: str, *alts, default=None):
        for k in (key, *alts):
            if k in struct and struct[k] is not None:
                return struct[k], "structured"
            if k in text_metrics and text_metrics[k] is not None:
                return text_metrics[k], "text_regex"
        return default, None

    mp_raw, mp_src_kind = pick("mp", default=None)
    mp_ci_raw, _ = pick("mp_ci", default=None)
    spread_raw, _ = pick("spread", default=None)
    spread_ci_raw, _ = pick("spread_ci", default=None)
    mp = finite_number(mp_raw)
    mp_ci = ci_pair(mp_ci_raw)
    spread = finite_number(spread_raw)
    spread_ci = ci_pair(spread_ci_raw)
    control_wdl = parse_wdl(struct.get("control_wdl") or text_metrics.get("control_wdl"))
    candidate_wdl = parse_wdl(struct.get("candidate_wdl") or text_metrics.get("candidate_wdl"))
    games_per_arm = finite_number(struct.get("games_per_arm") or text_metrics.get("games_per_arm"))
    n_clusters = finite_number(struct.get("n_clusters"))
    # Fill metrics from the structured EXPERIMENTS record when present.
    rec_metrics = record.get("metrics") if isinstance(record, dict) and isinstance(record.get("metrics"), dict) else {}
    if mp is None:
        mp = finite_number(rec_metrics.get("delta_mp"))
        if mp is None: mp = finite_number(rec_metrics.get("mp_delta_mean"))
        if mp is not None: mp_src_kind = "structured_record"
    if mp_ci is None:
        mp_ci = ci_pair(rec_metrics.get("mp_ci95")) or ci_pair(rec_metrics.get("mp_delta_ci95"))
    if spread is None:
        spread = finite_number(rec_metrics.get("delta_spread"))
        if spread is None: spread = finite_number(rec_metrics.get("spread_delta_mean"))
    if spread_ci is None:
        spread_ci = ci_pair(rec_metrics.get("spread_ci95")) or ci_pair(rec_metrics.get("spread_delta_ci95"))
    if mp_src_kind is None and (mp is not None or str(rec_metrics.get("mp_delta_mean", ""))):
        mp_src_kind = "structured_record"

    # Text fallbacks for outcome/hypothesis/config.
    rec = record or {}
    reg = registry or {}
    hypothesis = rec.get("hypothesis") or reg.get("hypothesis") or prereg_fields.get("hypothesis")
    mechanism = rec.get("mechanism") or None
    doc_title = None
    if doc_text:
        m = re.search(r"^(?:\ufeff)?#\s+(.+)", doc_text, re.M)
        if m:
            doc_title = clean_space(m.group(1))[:240]
    artifact_stem = None
    if entries:
        primary_name = (doc_primary or sorted(entries, key=artifact_preference)[0])["name"]
        artifact_stem = re.sub(r"\.(md|json|jsonl|log|py)$", "", primary_name)
    title = prereg_fields.get("title") or doc_title or (hypothesis[:180] if hypothesis else artifact_stem)
    config = rec.get("config")
    sample_raw = reg.get("sample") or config
    baseline = prereg_fields.get("baseline") or reg.get("sample")
    if baseline and len(str(baseline)) > 500:
        baseline = excerpt(baseline, 500)
    candidate_config = prereg_fields.get("candidate_configuration") or rec.get("mechanism") or reg.get("hypothesis")
    if candidate_config and len(str(candidate_config)) > 900:
        candidate_config = excerpt(candidate_config, 900)
    outcome_text = rec.get("outcome") or struct.get("structured_outcome_text") or reg.get("result")
    if not outcome_text and doc_text:
        outcome_text = excerpt(doc_text, 1800)
    outcome_excerpt = excerpt(outcome_text, 1800)
    verdict = historical_verdict(outcome_text)
    outcome_class = classify_outcome(outcome_text)
    # Action changes / units.
    action_changed = finite_number(struct.get("action_changes"))
    action_total = finite_number(struct.get("action_total"))
    ad = struct.get("action_differences")
    if isinstance(ad, dict):
        if action_changed is None and finite_number(ad.get("games_with_search_action_difference")) is not None:
            action_changed = finite_number(ad.get("games_with_search_action_difference"))
            action_total = finite_number(ad.get("total_games")) or finite_number(ad.get("games_total"))
    if action_changed is None and finite_number(text_metrics.get("action_changes")) is not None:
        action_changed = finite_number(text_metrics.get("action_changes"))
        action_total = finite_number(text_metrics.get("action_total"))
    if action_changed is None and finite_number(rec_metrics.get("action_changes")) is not None:
        action_changed = finite_number(rec_metrics.get("action_changes"))
        action_total = finite_number(rec_metrics.get("roots")) or finite_number(rec_metrics.get("paired_roots"))
    if action_total is None and action_changed is not None:
        action_total = finite_number(rec_metrics.get("roots")) or finite_number(struct.get("roots")) or finite_number(struct.get("views"))
    root_n = finite_number(rec_metrics.get("roots")) or finite_number(struct.get("roots")) or finite_number(struct.get("views")) or finite_number(struct.get("positions"))
    if action_changed is not None and action_total is None and root_n:
        action_total = root_n
    action_freq = None
    if action_changed is not None and action_total and action_total > 0:
        action_freq = {"changed": int(action_changed), "total": int(action_total), "rate": round(action_changed / action_total, 6)}
    # Independent units.
    units: dict[str, Any] = {}
    if n_clusters is not None:
        units["unit"] = "clusters"; units["n"] = int(n_clusters)
    elif root_n is not None:
        units["unit"] = "roots" if struct.get("roots") or rec_metrics.get("roots") else ("views" if struct.get("views") else "positions")
        units["n"] = int(root_n)
    elif finite_number(struct.get("games")) is not None:
        units["unit"] = "games"; units["n"] = int(finite_number(struct.get("games")))
    elif finite_number(text_metrics.get("sample_n")) is not None:
        units["unit"] = str(text_metrics.get("sample_unit") or "units"); units["n"] = int(text_metrics.get("sample_n"))
    if games_per_arm is not None:
        units["games_per_arm"] = int(games_per_arm)
    if finite_number(struct.get("paired_worlds")) is not None or finite_number(rec_metrics.get("paired_worlds")) is not None:
        units["paired_worlds"] = int(finite_number(struct.get("paired_worlds")) or finite_number(rec_metrics.get("paired_worlds")))
    if not units:
        units = {"unit": None, "n": None}
    # Computational / clock.
    cost: dict[str, Any] = {}
    for src in (rec_metrics, struct):
        for k in ("game_total_search_ms_control", "game_total_search_ms_candidate",
                  "game_total_macondo_ms_control", "game_total_macondo_ms_candidate",
                  "max_search_ms_control", "max_search_ms_candidate",
                  "candidate_wall_mean_ms", "candidate_wall_p95_ms", "candidate_wall_max_ms",
                  "max_decision_wall_ms", "median_root_wall_ms", "max_root_wall_ms", "elapsed_seconds"):
            if k in src and finite_number(src[k]) is not None and k not in cost:
                cost[k] = finite_number(src[k])
    if isinstance(struct.get("candidate_wall_ms"), dict) and "candidate_wall_ms" not in cost:
        cost["candidate_wall_ms"] = struct["candidate_wall_ms"]
    for k in ("game_total_search_ms_control", "game_total_search_ms_candidate"):
        if k not in cost and finite_number(text_metrics.get(k)) is not None:
            cost[k] = finite_number(text_metrics[k])
    clock_status = text_metrics.get("clock_status")
    clock_basis = None
    out_low = str(outcome_text or "").lower()
    if struct.get("clock_gate_passed") is True:
        clock_status = "passed"; clock_basis = "structured clock_gate_passed=true"
    elif struct.get("clock_gate_passed") is False:
        clock_status = "failed"; clock_basis = "structured clock_gate_passed=false"
    elif re.search(r"clock\s+(?:audit|gate)?\s*fail|clock[^.\n]{0,25}(?:over|exceed)[^.\n]{0,20}(?:2000|2,000|2100|2,100|ceiling)|over clock|selection[^.\n]{0,30}over clock", out_low, re.I):
        clock_status = "failed"; clock_basis = "outcome text reports clock/deadline failure"
    elif re.search(r"both (?:blind )?audits?(?:/freeze)? passed|clock (?:audit|gate)? ?passed|clock passed|clock-clean|zero\s+(?:Search\s+)?decisions?\s+over\s+2,?000|zero\s+>\s*2,?000", out_low, re.I):
        clock_status = "passed"; clock_basis = "outcome text reports clock/audit pass"
    elif clock_status:
        clock_basis = "deterministic text phrase"
    else:
        clock_basis = None
    clock = {"status": clock_status or "unknown", "basis": clock_basis}
    # Gate / screen / confirmation / adoption.
    screen_outcome = None
    confirm_outcome = None
    for src in (outcome_text, outcome_excerpt):
        low = str(src or "").lower()
        if "screen gate passed" in low or "screen passed" in low:
            screen_outcome = "passed_recorded"
        elif "screen gate failed" in low or "screen failed" in low or "screen no-go" in low:
            screen_outcome = "failed_recorded"
        if "confirmation gate failed" in low or "confirmation failed" in low or "did not replicate" in low or "not replicated" in low:
            confirm_outcome = "failed_recorded"
        elif "confirmation gate passed" in low or "confirmation passed" in low:
            confirm_outcome = "passed_recorded"
    if screen_outcome is None and struct.get("advance_screen") is True:
        screen_outcome = "passed_recorded"
    if screen_outcome is None and struct.get("advance_screen") is False:
        screen_outcome = "failed_recorded"
    if confirm_outcome is None and struct.get("confirmation_gate_passed") is True:
        confirm_outcome = "passed_recorded"
    if confirm_outcome is None and struct.get("confirmation_gate_passed") is False:
        confirm_outcome = "failed_recorded"
    adoption = None
    low_out = str(outcome_text or "").lower()
    if any(k in low_out for k in ("no adoption", "no default", "default unchanged", "no advance", "without adoption", "not adopted")):
        adoption = "no_adoption_or_default_change_recorded"
    elif any(k in low_out for k in ("accepted and adopted", "adopted", "promoted")) and "no adoption" not in low_out:
        adoption = "accepted_or_adopted_recorded"
    elif any(k in low_out for k in ("required", "pending", "reference", "confirmation")):
        adoption = "not_adopted_pending_or_analysis"
    # Verification status from artifacts and reliability records.
    reliability_files = []
    for sub in ("matrices", "records"):
        d = root / "docs" / "research" / "reliability" / sub
        if d.is_dir():
            for p in sorted(d.glob(f"{eid}*.json")):
                reliability_files.append(rel_path(root, p))
    has_audit = bool(keys.get("audit"))
    has_freeze = bool(keys.get("freeze"))
    ver_items = []
    if reliability_files: ver_items.append("reliability_record_present")
    if has_audit: ver_items.append("audit_artifact_present")
    if has_freeze: ver_items.append("source_freeze_present")
    verification_status = ",".join(ver_items) if ver_items else "not_present_in_indexed_artifacts"
    # Opponent / rules / source revision.
    opp = extract_opponent_rules(" ".join(str(x or "") for x in (config, outcome_text, reg.get("result"), doc_text[:4000] if doc_text else "")))
    source_revision = rec.get("code_revision") or None
    primary_objective = rec.get("primary_metric") or rec.get("primary_objective")
    if not primary_objective:
        m = re.search(r"(?:primary (?:metric|objective)|primary outcome)\s*[:\-]\s*([^\n.;]+)", doc_text or "", re.I)
        if m: primary_objective = clean_space(m.group(1))[:300]
    proxy_objective = None
    if any(k in str(outcome_text or "").lower() for k in ("proxy", "terminal-proxy", "development gate", "local roots", "local diagnostic")):
        proxy_objective = primary_objective or (rec.get("hypothesis") if rec else None)
    # Family from mechanism text first; outcome/result prose only as fallback.
    direction = None
    if evidence_tool is not None:
        try:
            direction = evidence_tool.infer_direction({"mechanism": rec.get("mechanism") or reg.get("hypothesis") or "", "hypothesis": rec.get("hypothesis") or "", "config": config or ""})
        except Exception:
            direction = None
    artifact_names = " ".join(a["name"] for a in sorted(entries, key=artifact_preference)[:8])
    primary_family_text = " ".join(str(x or "") for x in (
        title, rec.get("hypothesis"), rec.get("mechanism"),
    ))
    backup_family_text = " ".join(str(x or "") for x in (
        prereg_fields.get("title"), prereg_fields.get("hypothesis"), reg.get("hypothesis"), artifact_names[:500],
    ))
    secondary_family_text = " ".join(str(x or "") for x in (config, prereg_fields.get("baseline"), prereg_fields.get("candidate_configuration"), outcome_excerpt, reg.get("result"), (doc_text or "")[:2500]))
    family = infer_family(primary_family_text, None)
    if family == "unspecified":
        family = infer_family(backup_family_text, None)
    if family == "unspecified":
        family = infer_family(backup_family_text, direction)
    if family == "unspecified":
        family = infer_family(secondary_family_text, direction)
    evidence_refs: list[str] = []
    for role in ("closeout", "results_md", "results_json", "summary", "diagnostic", "postmortem",
                 "disposition", "preregistration", "freeze", "audit"):
        for path in keys.get(role, [])[:2]:
            if path not in evidence_refs:
                evidence_refs.append(path)
    if rec.get("artifact"):
        for piece in re.split(r"[;,]", str(rec["artifact"])):
            piece = piece.strip().strip("`")
            if piece and (root / piece).exists() and piece not in evidence_refs:
                evidence_refs.append(piece)
    if registry and registry.get("path") not in evidence_refs:
        evidence_refs.append(registry["path"])
    evidence_refs = evidence_refs[:12]
    # Foundation statuses (conservative; do not infer invalidation).
    reg_found = foundation.get("register") if isinstance(foundation.get("register"), dict) else {}
    known_affected: dict[str, list[str]] = collections.defaultdict(list)
    for restriction in reg_found.get("lifted_experiment_restrictions", []) or []:
        for x in restriction.get("affected_experiments", []) or []:
            cid = canonical_id(x)
            if cid:
                known_affected[cid].append(str(restriction.get("restriction") or "")[:220])
    overlap_items = foundation_overlap_items(family, " ".join(str(x or "") for x in (hypothesis, mechanism, outcome_excerpt, config)), reg_found)
    if eid in known_affected:
        fstatus = "conditionally_interpretable_known_restriction_history"
        fbasis = "explicitly named in lifted remediation restriction history; restriction lifted; original evidence preserved with caveat"
    elif verdict == "invalid_or_infrastructure_stop":
        fstatus = "own_execution_invalid_stop_not_contamination_inference"
        fbasis = "record itself reports integrity/infrastructure stop"
    elif overlap_items:
        fstatus = "unknown_causal_reachability_surface_overlap"
        fbasis = "mechanism evidence overlaps a corrected subsystem surface; no per-experiment reachability proof established"
    else:
        fstatus = "no_identified_surface_overlap"
        fbasis = "no deterministic overlap identified; not proof of universal non-contamination"
    # Retrospective classification row uses normalized values.
    provisional = {
        "historical_outcome": outcome_text,
        "outcome_excerpt": outcome_excerpt,
        "registry_result": reg.get("result"),
        "match_point_effect": mp,
        "match_point_ci95": mp_ci,
        "historical_verdict": verdict,
    }
    rclass, rbasis = classify_failure(provisional)
    closure_scoped = verdict in ("confirmation_failed", "screen_failed", "gate_failed_or_no_advance",
                                 "invalid_or_infrastructure_stop", "inconclusive")
    reconsideration = {
        "historical_closure_scope": "candidate_or_cohort_on_tested_conditions" if closure_scoped else "not_a_failure_closure",
        "mechanism_exhausted": False,
        "reconsideration_allowed_with": [
            "different representation/information state/objective",
            "different evaluator/search architecture or training distribution",
            "different activation regime or complementary mechanism combination",
            "corrected foundational/integrity defect",
            "different computational allocation/approximation/optimization",
            "genuinely new evidence/held-out conditions",
        ],
        "requires_recorded_material_difference": bool(closure_scoped),
        "requires_fresh_independent_confirmation_for_strength": True,
        "note": "Historical result remains valid for the tested configuration/cohort. Reconsideration is a new exploration/mechanism-development route with a material difference, not retrospective reclassification; see docs/research/METHODOLOGY.md.",
    }
    # Extraction confidence / missing fields.
    if struct.get("mp") is not None or mp_src_kind == "structured":
        conf = "high" if (mp is not None or struct.get("gate_dict") is not None or struct.get("action_changes") is not None) else "medium"
    elif mp_src_kind == "text_regex":
        conf = "medium"
    elif outcome_text or doc_text:
        conf = "low"
    else:
        conf = "minimal"
    row = {
        "id": eid,
        "research_family": family,
        "title": title,
        "hypothesis": excerpt(hypothesis, 1200),
        "mechanism": excerpt(mechanism, 1100),
        "baseline": baseline,
        "candidate_configuration": candidate_config,
        "source_revision": source_revision,
        "opponent": opp.get("opponent"),
        "rules_lexicon": opp.get("rules_lexicon"),
        "foundation_status": fstatus,
        "foundation_basis": fbasis,
        "foundation_surface_overlap_items": overlap_items,
        "independent_units": units,
        "sample_size": sample_raw if not isinstance(sample_raw, str) else excerpt(sample_raw, 600),
        "action_change_frequency": action_freq,
        "primary_objective": primary_objective,
        "proxy_objective": proxy_objective,
        "uncertainty_text": excerpt(rec.get("uncertainty"), 700) if rec.get("uncertainty") else None,
        "match_point_effect": mp,
        "match_point_ci95": mp_ci,
        "spread_effect": spread,
        "spread_ci95": spread_ci,
        "wdl_control": control_wdl,
        "wdl_candidate": candidate_wdl,
        "computational_cost": cost,
        "clock_compliance": clock,
        "verification_status": verification_status,
        "historical_outcome": excerpt(outcome_text, 1800),
        "historical_outcome_class": outcome_class,
        "historical_verdict": verdict,
        "screen_outcome": screen_outcome,
        "confirmation_outcome": confirm_outcome,
        "adoption_decision": adoption,
        "retrospective_classification": rclass,
        "retrospective_basis": rbasis,
        "reconsideration": reconsideration,
        "evidence_refs": evidence_refs,
        "provenance": {
            "registry_rows": len(registry_rows),
            "has_experiment_record": bool(record),
            "structured_json_sources": sorted({p for _, p, _ in json_docs}),
            "primary_document": doc_primary["path"] if doc_primary else None,
            "field_sources": struct.get("_field_sources", {}),
            "text_metric_sources": text_metrics.get("_text_metric_sources", []),
            "mp_source": mp_src_kind,
        },
        "extraction_confidence": conf,
    }
    key_fields = ["research_family", "hypothesis", "baseline", "candidate_configuration", "source_revision",
                  "opponent", "rules_lexicon", "match_point_effect", "match_point_ci95", "spread_effect",
                  "spread_ci95", "action_change_frequency", "computational_cost", "verification_status"]
    row["missing_fields"] = [k for k in key_fields if row.get(k) in (None, {}, "", []) or (k == "independent_units" and row[k].get("n") is None)]
    # Keep only normalized numeric arrays for the power file.
    if struct.get("clusters_raw"):
        vals_mp = [finite_number(x.get("delta_mp")) for x in struct["clusters_raw"]]
        vals_sp = [finite_number(x.get("delta_spread")) for x in struct["clusters_raw"]]
        if any(v is not None for v in vals_mp):
            power_sources.setdefault(eid, []).append({
                "metric": "paired_mp_delta_per_cluster", "unit": "cluster",
                "values": [v for v in vals_mp if v is not None],
                "spread_values": [v for v in vals_sp if v is not None],
                "stored_effect": mp, "stored_ci95": mp_ci,
                "source": next((p for n, p, d in json_docs if d.get("clusters")), None),
            })
    elif struct.get("row_values"):
        metric = "mp_delta_per_root" if "mp" in str(struct.get("row_metric", "")) else "position_mean_delta_per_view"
        if struct.get("row_metric") == "position_mean_delta":
            metric = "position_mean_delta_per_view"
        vals = [finite_number(v) for v in struct["row_values"]]
        s_vals = [finite_number(v) for v in (struct.get("row_spread_values") or [])]
        power_sources.setdefault(eid, []).append({
            "metric": metric, "unit": "row",
            "values": [v for v in vals if v is not None],
            "spread_values": [v for v in s_vals if v is not None],
            "stored_effect": mp, "stored_ci95": mp_ci,
            "source": next((p for n, p, d in json_docs if d.get("rows")), None),
        })
    return row


def foundation_overlap_items(family: str, text: str, register: dict[str, Any]) -> list[str]:
    items = register.get("items") if isinstance(register.get("items"), list) else []
    found = []
    low = (str(family) + " " + str(text or "")).lower()
    family_hints = {
        "endgame_exact": ("FOUND-EXACT-04", "FOUND-BUDGET-06"),
        "movegen_and_core_integrity": ("FOUND-INFO-01", "FOUND-ATOM-02", "FOUND-INV-03", "FOUND-MOVEGEN-09", "FOUND-PARITY-08"),
        "paired_sampling_and_variance": ("FOUND-INFO-01", "FOUND-EVAL-05", "FOUND-PARITY-08"),
        "opponent_modeling_and_inference": ("FOUND-INFO-01", "FOUND-EVAL-05", "FOUND-PARITY-08"),
        "learned_evaluator_and_spatial": ("FOUND-EVAL-05", "FOUND-PARITY-08"),
        "candidate_support_and_allocation": ("FOUND-INFO-01", "FOUND-EVAL-05", "FOUND-CONFIG-07", "FOUND-BUDGET-06"),
        "depth2_search": ("FOUND-EXACT-04", "FOUND-EVAL-05", "FOUND-CONFIG-07", "FOUND-BUDGET-06", "FOUND-INFO-01"),
        "clock_deadline_runtime": ("FOUND-BUDGET-06", "FOUND-CONFIG-07", "FOUND-MOVEGEN-09", "FOUND-PARITY-08"),
        "evaluation_utility_and_risk": ("FOUND-EVAL-05", "FOUND-BUDGET-06"),
        "selfplay_and_generation": ("FOUND-PARITY-08", "FOUND-MOVEGEN-09"),
        "competitive_panel_characterization": ("FOUND-INFO-01", "FOUND-ATOM-02", "FOUND-INV-03", "FOUND-EVAL-05", "FOUND-BUDGET-06", "FOUND-CONFIG-07", "FOUND-PARITY-08", "FOUND-MOVEGEN-09"),
    }
    hinted = family_hints.get(family, ())
    ids = {str(it.get("id")) for it in items if isinstance(it, dict) and it.get("id")}
    for item_id in hinted:
        if item_id in ids:
            found.append(item_id)
    if not found:
        for it in items:
            if not isinstance(it, dict):
                continue
            iid = str(it.get("id") or "")
            kw = FOUNDATION_SURFACE_KEYWORDS.get(iid)
            if kw and re.search(kw, low, re.I):
                found.append(iid)
    return sorted(set(found))


# ---------------------------------------------------------------------------
# Power and transfer analysis
# ---------------------------------------------------------------------------

Z_975 = 1.959963984540054
Z_80 = 0.8416212335729143


def summarize_values(values: list[float], stored_effect: float | None = None, stored_ci: list[float] | None = None) -> dict[str, Any]:
    vals = [float(v) for v in values if finite_number(v) is not None]
    n = len(vals)
    if n < 2:
        return {"n": n, "available": False, "reason": "fewer than 2 numeric independent-unit observations"}
    mean = statistics.fmean(vals)
    sd = statistics.stdev(vals)
    se = sd / math.sqrt(n) if n else None
    ci = [mean - Z_975 * se, mean + Z_975 * se] if se is not None else None
    mde80 = (Z_975 + Z_80) * se if se is not None else None
    req_n = {}
    if sd > 0:
        for effect in (0.02, 0.03, 0.05):
            req_n[str(effect)] = int(math.ceil(((Z_975 + Z_80) * sd / effect) ** 2))
    out = {
        "available": True, "n": n, "mean": mean, "sd": sd, "se": se,
        "ci95_normal_approx": ci, "mde80_normal_approx": mde80,
        "n_required_80pct_approx": req_n,
        "note": "Normal approximation from observed across-unit SD; assumes independent paired units and fixed design; not a retroactive gate change.",
    }
    if stored_effect is not None and finite_number(stored_effect) is not None:
        out["stored_effect"] = finite_number(stored_effect)
        out["stored_mean_abs_diff"] = abs(mean - float(stored_effect))
    if stored_ci:
        out["stored_ci95"] = stored_ci
        out["recomputed_ci_not_bootstrap"] = True
    return out


def build_power_rows(power_sources: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    rows = []
    for eid in sorted(power_sources, key=lambda x: (0 if x.startswith("M") else 1, id_number(x), x)):
        for src in power_sources[eid]:
            vals = [float(v) for v in src.get("values") or [] if finite_number(v) is not None]
            if not vals:
                continue
            stats = summarize_values(vals, src.get("stored_effect"), src.get("stored_ci95"))
            row = {"id": eid, "metric": src.get("metric"), "unit": src.get("unit"),
                   "source": src.get("source"), **stats}
            if src.get("spread_values"):
                row["spread_effect"] = summarize_values(src["spread_values"])
            rows.append(row)
    return rows


def build_transfer_pairs(matrix: dict[str, dict[str, Any]], records: dict[str, dict[str, Any]],
                         registry: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    pairs: dict[tuple[str, str], dict[str, Any]] = {}

    def add(a: str | None, b: str | None, confidence: str, basis: str, snippet: str):
        if not a or not b or a == b:
            return
        if a not in matrix or b not in matrix:
            return
        if id_number(a) >= id_number(b) and a.startswith("M") and b.startswith("M"):
            return
        key = (a, b)
        rank = {"high": 3, "medium": 2, "low": 1}
        prev = pairs.get(key)
        if prev and rank[prev["confidence"]] >= rank[confidence]:
            return
        pairs[key] = {"screen_id": a, "confirmation_id": b, "confidence": confidence,
                      "basis": basis, "snippet": excerpt(snippet, 420)}

    for b, rec in records.items():
        design_fields = " ".join(str(rec.get(k) or "") for k in ("hypothesis", "mechanism"))
        text_fields = " ".join(str(rec.get(k) or "") for k in ("hypothesis", "mechanism", "outcome", "next_action"))
        design_low = design_fields.lower()
        # Explicit non-replication sentence / advance-to-confirmation target.
        for m in re.finditer(r"(M[-_]?\d{3,4})\s+(?:screen\s+)?(?:signal\s+)?(?:did not replicate|not replicated|failed confirmation|unconfirmed)", text_fields, re.I):
            add(canonical_id(m.group(1)), b, "high", "explicit screen non-replication statement", text_fields)
        for m in re.finditer(r"advance to (?:independent\s+)?(?:fresh[- ]seed\s+)?(M[-_]?\d{3,4})", text_fields, re.I):
            add(b, canonical_id(m.group(1)), "high", "explicit advance-to-confirmation target", text_fields)
        # Design fields naming one prior experiment with confirmation/replication wording.
        design_refs = sorted({canonical_id(m.group(0)) for m in ID_ANY_RE.finditer(design_fields)
                              if canonical_id(m.group(0)) and canonical_id(m.group(0)) != b})
        earlier = [r for r in design_refs if id_number(r) < id_number(b)] if b.startswith("M") else design_refs
        if ("confirmation" in design_low or "replicat" in design_low) and len(earlier) == 1:
            conf = "high" if ("same " + earlier[0].lower().replace("m", "m") in design_low
                              or "independent confirmation" in design_low
                              or "confirmation of" in design_low
                              or "replication of" in design_low) else "medium"
            add(earlier[0], b, conf, "confirmation/replication design text names one earlier experiment", design_fields)
    for b, rows in registry.items():
        reg = choose_registry_row(rows)
        if not reg:
            continue
        text = " ".join(str(reg.get(k) or "") for k in ("hypothesis", "sample", "result"))
        low = text.lower()
        refs = sorted({canonical_id(m.group(0)) for m in ID_ANY_RE.finditer(text) if canonical_id(m.group(0)) and canonical_id(m.group(0)) != b})
        earlier = [r for r in refs if id_number(r) < id_number(b)] if b.startswith("M") else refs
        if any(k in low for k in ("confirmation", "replication", "replicate", "replicated", "replication of", "fresh-seed replication", "independent fresh")):
            for m in re.finditer(r"(?:confirmation|replication|replicate)\s+of\s+(?:frozen\s+)?(M[-_]?\d{3,4})", text, re.I):
                add(canonical_id(m.group(1)), b, "high", "registry explicit confirmation/replication of prior ID", text)
            for m in re.finditer(r"(M[-_]?\d{3,4})[^.;]{0,80}(?:signal\s+not\s+replicated|did not replicate|not replicated)", text, re.I):
                add(canonical_id(m.group(1)), b, "high", "registry non-replication of prior ID", text)
            # Accept single earlier source reference in hypothesis/sample when explicit confirmation/replication word appears.
            hyp_refs = sorted({canonical_id(x) for x in re.findall(r"M[-_]?\d{3,4}", str(reg.get("hypothesis") or "")) if canonical_id(x)})
            if len(hyp_refs) == 1 and id_number(hyp_refs[0]) < id_number(b):
                add(hyp_refs[0], b, "medium", "registry hypothesis names one earlier source and is confirmation/replication", text)
            elif len(earlier) == 1 and any(k in low for k in ("not replicated", "confirmation failed", "confirmation gate failed", "replication gate failed")):
                add(earlier[0], b, "medium", "registry result mentions confirmation/replication non-success and one earlier ID", text)
    out = []
    for (a, b), base in sorted(pairs.items(), key=lambda kv: (id_number(kv[0][0]), id_number(kv[0][1]), kv[0])):
        ma, mb = matrix.get(a, {}), matrix.get(b, {})
        smp, cmp_ = ma.get("match_point_effect"), mb.get("match_point_effect")
        s_ci, c_ci = ma.get("match_point_ci95"), mb.get("match_point_ci95")
        directional = None
        if smp is not None and cmp_ is not None and smp != 0 and cmp_ != 0:
            directional = (smp > 0) == (cmp_ > 0)
        row = {
            **base,
            "research_family": mb.get("research_family") or ma.get("research_family"),
            "screen_hypothesis": ma.get("hypothesis"),
            "confirmation_hypothesis": mb.get("hypothesis"),
            "screen_mechanism": ma.get("mechanism"),
            "confirmation_mechanism": mb.get("mechanism"),
            "screen": {"id": a, "match_point_effect": smp, "match_point_ci95": s_ci,
                       "spread_effect": ma.get("spread_effect"), "spread_ci95": ma.get("spread_ci95"),
                       "independent_units": ma.get("independent_units"), "screen_outcome": ma.get("screen_outcome"),
                       "historical_outcome": ma.get("historical_outcome"), "evidence_refs": ma.get("evidence_refs", [])},
            "confirmation": {"id": b, "match_point_effect": cmp_, "match_point_ci95": c_ci,
                             "spread_effect": mb.get("spread_effect"), "spread_ci95": mb.get("spread_ci95"),
                             "independent_units": mb.get("independent_units"), "confirmation_outcome": mb.get("confirmation_outcome"),
                             "historical_outcome": mb.get("historical_outcome"), "evidence_refs": mb.get("evidence_refs", [])},
            "directional_agreement": directional,
            "effect_change_confirm_minus_screen": round(cmp_ - smp, 8) if smp is not None and cmp_ is not None else None,
            "screen_positive_point": (smp is not None and smp > 0),
            "confirmation_ci_lower_positive": bool(c_ci and c_ci[0] > 0),
            "config_changed": (ma.get("candidate_configuration") != mb.get("candidate_configuration")),
            "foundation_status_screen": ma.get("foundation_status"),
            "foundation_status_confirmation": mb.get("foundation_status"),
            "needs_human_or_astra_review": base["confidence"] == "low" or directional is False,
        }
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# Foundational contamination, trajectory, decision cases, resources
# ---------------------------------------------------------------------------

def build_contamination(matrix: dict[str, dict[str, Any]], foundation: dict[str, Any]) -> dict[str, Any]:
    reg = foundation.get("register") if isinstance(foundation.get("register"), dict) else {}
    items = [it for it in (reg.get("items") or []) if isinstance(it, dict)]
    restrictions = reg.get("lifted_experiment_restrictions") or []
    known: dict[str, list[str]] = collections.defaultdict(list)
    for r in restrictions:
        for x in r.get("affected_experiments", []) or []:
            cid = canonical_id(x)
            if cid: known[cid].append(str(r.get("restriction") or ""))
    item_rows = []
    for it in items:
        iid = str(it.get("id") or "")
        overlapped = sorted([eid for eid, row in matrix.items() if iid in (row.get("foundation_surface_overlap_items") or [])], key=lambda x: (id_num_key(x), x))
        item_rows.append({
            "id": iid, "title": it.get("title"), "requirement": excerpt(it.get("requirement"), 500),
            "status": it.get("status"), "severity": it.get("severity"),
            "production_reachability": it.get("production_reachability"),
            "affected_subsystem": it.get("affected_subsystem"),
            "source_evidence": excerpt(it.get("source_evidence"), 600),
            "known_restriction_experiments": sorted({cid for cid, rlist in known.items() for r in rlist if iid in r or iid in str(it.get("title"))}),
            "matrix_ids_with_surface_overlap": overlapped,
            "overlap_count": len(overlapped),
            "interpretation": "Surface overlap is a review triage flag, not evidence of harm or invalidation.",
        })
    status_counts = collections.Counter(row.get("foundation_status") for row in matrix.values())
    known_rows = [{"id": eid, "reasons": reasons} for eid, reasons in sorted(known.items(), key=lambda kv: (id_num_key(kv[0]), kv[0]))]
    return {
        "schema": "mitsake-foundation-contamination-triage/v1",
        "generated_at": now_iso(),
        "register_path": foundation.get("register_path"),
        "register_status": reg.get("status_vocabulary"),
        "completion_claimed": (reg.get("reconciliation") or {}).get("completion_claimed"),
        "reconciliation_summary": (reg.get("reconciliation") or {}).get("summary"),
        "production_release_blockers": reg.get("production_release_blockers") or [],
        "active_experiment_restrictions": reg.get("active_experiment_restrictions") or [],
        "known_explicit_restriction_history": known_rows,
        "items": item_rows,
        "matrix_status_counts": dict(sorted(status_counts.items())),
        "cautions": [
            "Historical evidence is not invalidated merely because it predates remediation.",
            "Status unknown_causal_reachability_surface_overlap requires a specific reachability or causal argument before reinterpretation.",
            "Correction items are verified for current integrated code per register; this file does not re-run foundation verification.",
            "No historical outcome or original evidence was edited.",
        ],
    }


def id_num_key(eid: str) -> tuple[int, int, str]:
    return (0 if str(eid).startswith("M") else 1, id_number(eid), str(eid))


def build_trajectory(root: Path, matrix: dict[str, dict[str, Any]], foundation: dict[str, Any]) -> dict[str, Any]:
    identities = foundation.get("identities") if isinstance(foundation.get("identities"), dict) else {}
    entries = []
    for role, ident in (identities.get("identities") or {}).items():
        if not isinstance(ident, dict):
            continue
        entries.append({
            "type": "production_identity_snapshot",
            "id": ident.get("id") or role,
            "role": role,
            "status": ident.get("status"),
            "description": ident.get("description"),
            "source_revision": ident.get("source_revision"),
            "evidence": ident.get("evidence") or [],
        })
    for eid, row in matrix.items():
        verdict = row.get("historical_verdict")
        if verdict in ("accepted_or_adopted_recorded", "confirmation_failed", "invalid_or_infrastructure_stop",
                       "screen_passed_pending_confirmation") or row.get("adoption_decision") == "accepted_or_adopted_recorded":
            entries.append({
                "type": "experiment_evidence_event",
                "id": eid,
                "research_family": row.get("research_family"),
                "historical_verdict": verdict,
                "adoption_decision": row.get("adoption_decision"),
                "match_point_effect": row.get("match_point_effect"),
                "match_point_ci95": row.get("match_point_ci95"),
                "outcome_excerpt": excerpt(row.get("historical_outcome"), 450),
                "evidence_refs": row.get("evidence_refs", [])[:4],
                "strategy": row.get("candidate_configuration"),
                "opponent": row.get("opponent"),
                "source_revision": row.get("source_revision"),
            })
    reg = foundation.get("register") if isinstance(foundation.get("register"), dict) else {}
    reconciliation = reg.get("reconciliation") or {}
    if reconciliation:
        entries.append({
            "type": "foundation_reconciliation_event",
            "id": "foundation-remediation",
            "date": reconciliation.get("reconciled_on"),
            "completion_claimed": reconciliation.get("completion_claimed"),
            "summary": reconciliation.get("summary"),
            "evidence_refs": [foundation.get("register_path")],
        })
    return {
        "schema": "mitsake-strength-trajectory-evidence/v1",
        "generated_at": now_iso(),
        "cautions": [
            "This is an evidence index, not a single Elo trajectory; incompatible opponents, configs, lexicons and clocks are not pooled.",
            "Historical validated champion status comes from production identities and recorded adoption evidence; no new promotion is inferred.",
        ],
        "identities_source": foundation.get("identities_path"),
        "events": entries,
    }


def _compact_digest(obj: Any, depth: int = 2) -> Any:
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        if isinstance(obj, str) and len(obj) > 260:
            return obj[:257] + "..."
        return obj
    if depth <= 0:
        return {"_type": type(obj).__name__, "_len": len(obj) if hasattr(obj, "__len__") else None}
    if isinstance(obj, dict):
        out = {}
        for k, v in list(obj.items())[:12]:
            if k in ("rows", "clusters", "games_detail", "raw", "content"):
                out[str(k)] = {"_omitted": f"{len(v) if hasattr(v, '__len__') else '?'} items"}
            else:
                out[str(k)] = _compact_digest(v, depth - 1)
            if len(json.dumps(out, ensure_ascii=False)) > 1400:
                out["_truncated_fields"] = True
                break
        return out
    if isinstance(obj, (list, tuple)):
        return {"_type": "list", "_len": len(obj), "_sample": [_compact_digest(x, depth - 1) for x in list(obj)[:3]]}
    return str(obj)[:260]


def build_decision_cases(root: Path, artifacts: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    cases = []
    keys = ("postmortem", "decision", "loss", "failure")
    for eid, entries in artifacts.items():
        for a in entries:
            low = a["name"].lower()
            if not any(k in low for k in keys):
                continue
            if a["size"] > 3_000_000:
                continue
            if a["name"].lower().endswith((".json", ".md")):
                case = {
                    "id": eid, "path": a["path"], "name": a["name"], "size": a["size"],
                    "roles": a["roles"],
                    "type": "postmortem_or_decision_artifact",
                    "caution": "Case index only; inspect original evidence and distinguish realized outcome from decision regret.",
                }
                if a["name"].lower().endswith(".json") and a["size"] <= 1_500_000:
                    obj, err = read_json(Path(a["_abs"]), 1_500_000)
                    if isinstance(obj, dict) and err is None:
                        case["summary_digest"] = _compact_digest(obj, 2)
                    elif err:
                        case["summary_error"] = err
                cases.append(case)
    # Existing public position lab is the verified source for public-information-safe position examples.
    pos_manifest = root / "docs" / "research" / "position_lab" / "manifest.json"
    if pos_manifest.is_file():
        try:
            pm = json.loads(pos_manifest.read_text(encoding="utf-8", errors="replace"))
            cases.append({"id": "position_lab", "path": "docs/research/position_lab/manifest.json",
                          "type": "public_position_corpus", "manifest_summary": {k: pm.get(k) for k in list(pm)[:8]},
                          "caution": "Public-field allowlist verified by position_lab; split labels preserved."})
        except Exception:
            pass
    return {
        "schema": "mitsake-decision-loss-index/v1",
        "generated_at": now_iso(),
        "cases": sorted(cases, key=lambda x: (id_num_key(x.get("id") or ""), x.get("path") or "")),
        "recommended_entrypoints": [
            "research_evidence.py search \"decision diagnostic\" --kind artifact",
            "position_lab.py list --category endgame --limit 20",
            "Inspect postmortem/closeout files listed above for phase, regret, support, clock and opponent-reply evidence.",
        ],
        "cautions": [
            "Do not label a decision incorrect solely because its realized outcome was unfavorable.",
            "Privileged-information diagnostics must remain explicitly isolated from public-information analysis.",
        ],
    }


def collect_resources(root: Path) -> dict[str, Any]:
    info: dict[str, Any] = {
        "schema": "mitsake-resource-snapshot/v1",
        "generated_at": now_iso(),
        "cpu_count_logical": os.cpu_count(),
        "cpu_model": os.environ.get("PROCESSOR_IDENTIFIER") or None,
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "disk": {},
        "installed_optional_modules": {},
        "installed_optional_versions": {},
        "training_artifacts": {},
        "existing_model_artifacts": {},
        "external_engines": {},
        "teacher_generation": {"throughput_measured": False, "reason": "No benchmark was run during support build; avoid disturbing active work. Use existing telemetry/owner-authorized measurement."},
        "gpu": {"available": False, "reason": "not measured in isolated build/test context"},
        "constraints": [
            "Available resources are not authorization to purchase compute, enable paid inference, or install dependencies.",
            "No GPU/VRAM measurement is asserted unless explicitly collected with a local read-only probe.",
            "Do not run heavy benchmarks while an authorized timing-sensitive experiment is active.",
        ],
    }
    try:
        usage = shutil.disk_usage(root)
        info["disk"]["repo_drive_free_gb"] = round(usage.free / (1024 ** 3), 2)
        info["disk"]["repo_drive_total_gb"] = round(usage.total / (1024 ** 3), 2)
    except Exception:
        pass
    # RAM read-only via stdlib/ctypes (Windows) or /proc (Linux).
    try:
        if os.name == "nt":
            import ctypes
            class _MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = _MEMORYSTATUSEX(); m.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                info["ram_total_gb"] = round(m.ullTotalPhys / (1024 ** 3), 2)
                info["ram_available_gb"] = round(m.ullAvailPhys / (1024 ** 3), 2)
        elif Path("/proc/meminfo").is_file():
            txt = Path("/proc/meminfo").read_text(encoding="utf-8", errors="replace")
            mm = {k: int(v) for k, v in re.findall(r"^(MemTotal|MemAvailable):\s+(\d+) kB", txt, re.M)}
            if "MemTotal" in mm: info["ram_total_gb"] = round(mm["MemTotal"] / 1024 / 1024, 2)
            if "MemAvailable" in mm: info["ram_available_gb"] = round(mm["MemAvailable"] / 1024 / 1024, 2)
    except Exception as exc:
        info["ram_error"] = f"{type(exc).__name__}: {exc}"
    import importlib.util
    import importlib.metadata
    for mod in ("numpy", "scipy", "torch", "sklearn", "sympy", "networkx", "mpmath", "psutil", "pandas"):
        present = bool(importlib.util.find_spec(mod))
        info["installed_optional_modules"][mod] = present
        if present:
            try:
                info["installed_optional_versions"][mod] = importlib.metadata.version(mod)
            except Exception:
                pass
    train = root / "training"
    if train.is_dir():
        files = []
        for p in sorted(train.rglob("*")):
            if p.is_file():
                files.append({"path": rel_path(root, p), "size": p.stat().st_size})
        info["training_artifacts"] = {"file_count": len(files), "total_bytes": sum(x["size"] for x in files),
                                      "sample_paths": [x["path"] for x in files[:15]]}
    # Existing model/data artifacts in vault (filenames only; bounded stats).
    vault = root / "ai-vault-scrabble" / "AI_Vault"
    model_exts = {".npz", ".npy", ".pt", ".pth", ".pkl", ".onnx", ".bin", ".ckpt", ".safetensors"}
    pending = [vault]
    count = 0; total = 0; sample = []
    while pending and count < 20000:
        d = pending.pop()
        try:
            for p in d.iterdir():
                if p.is_dir():
                    if p.name not in ("__pycache__", ".git"):
                        pending.append(p)
                elif p.suffix.lower() in model_exts:
                    count += 1
                    sz = p.stat().st_size
                    total += sz
                    if len(sample) < 30:
                        sample.append({"path": rel_path(root, p), "size": sz})
        except OSError:
            continue
    info["existing_model_artifacts"] = {"file_count": count, "total_bytes": total, "sample": sample}
    tools_dir = root / ".tools"
    if tools_dir.is_dir():
        try:
            eng = []
            for p in sorted(tools_dir.iterdir()):
                if any(k in p.name.lower() for k in ("macondo", "quackle", "lexicon", "klv2")):
                    eng.append({"name": p.name, "path": rel_path(root, p), "is_dir": p.is_dir()})
            info["external_engines"]["local_tools_dirs"] = eng[:30]
        except OSError:
            pass
    info["external_engines"]["quackle_path"] = shutil.which("quackle") or "not found on PATH"
    # Bounded read-only GPU probe only if nvidia-smi exists; no install/network.
    smi = shutil.which("nvidia-smi")
    if smi:
        try:
            import subprocess
            r = subprocess.run([smi, "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader"],
                               capture_output=True, text=True, timeout=5)
            if r.returncode == 0 and r.stdout.strip():
                gpus = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
                info["gpu"] = {"available": True, "devices": gpus[:8], "source": "nvidia-smi read-only"}
            else:
                info["gpu"] = {"available": False, "reason": (r.stderr or "nvidia-smi returned no devices")[:200]}
        except Exception as exc:
            info["gpu"] = {"available": False, "reason": f"nvidia-smi probe failed: {type(exc).__name__}"}
    else:
        info["gpu"] = {"available": False, "reason": "nvidia-smi not found on PATH; GPU/VRAM unverified"}
    info["feasibility_notes"] = [
        "CPU-only evidence unless gpu.available is true with observed devices.",
        "Learned-evaluator/training feasibility requires owner authorization for data generation and training budget.",
        "Existing panel/turn artifacts and local model files are the cheapest source of decision-loss material; avoid regenerating games unless necessary.",
    ]
    return info


# ---------------------------------------------------------------------------
# Allowance / harness consumption audit
# ---------------------------------------------------------------------------

def collect_allowance_audit(root: Path, db_path: str | None = None, current_session: str | None = None,
                            context_json: dict[str, Any] | None = None) -> dict[str, Any]:
    db = Path(db_path or os.environ.get("OBSERVABILITY_DB", str(Path.home() / ".local" / "share" / "opencode" / "opencode.db")))
    current = current_session or os.environ.get("OPENCODE_SESSION_ID")
    main_id = None
    try:
        st = json.loads((root / "docs" / "research" / "persistence" / "EXECUTION_STATE.json").read_text(encoding="utf-8", errors="replace"))
        main_id = st.get("session_id")
    except Exception:
        pass
    target_ids = []
    for sid in (current, main_id):
        if sid and sid not in target_ids:
            target_ids.append(sid)
    out: dict[str, Any] = {
        "schema": "mitsake-allowance-harness-audit/v1",
        "generated_at": now_iso(),
        "database": str(db),
        "current_session": current,
        "main_session_from_execution_state": main_id,
        "provider_allowance_snapshot": None,
        "provider_unavailable": [],
        "sessions": {},
        "recent_sessions_cumulative": [],
        "measured_vs_unavailable": {
            "measured": [
                "Local session cumulative token counters in OpenCode session_v2",
                "Assistant-message tokens (input output reasoning cache.read) in session_message",
                "Local serialized session_part character volumes and tool-call counts",
                "Provider-reported aggregate allowance percentages and resets from local API when available",
                "Local context utilization, cache counters and compaction count from context API when available",
            ],
            "estimated": [
                "Approximate tool-result tokens = serialized session_part characters / 4 (not exact tokenizer counts)",
            ],
            "unavailable": [
                "Per-request/provider allowance charge in tokens or currency",
                "Provider prompt-cache billing/TTL/routing internals",
                "Per-session or per-task share of the shared subscription allowance",
                "Exact attribution of subscription percent depletion to specific activities/calls",
            ],
        },
    }
    # Optional live local context snapshot via existing read-only dashboard helper.
    ctx = context_json
    if ctx is None and current:
        try:
            r = subprocess.run([sys.executable, str(root / "docs" / "research" / "context_dashboard.py"),
                                "--session", current, "--json"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=25)
            if r.returncode == 0 and r.stdout.strip():
                ctx = json.loads(r.stdout)
            else:
                out["context_probe_error"] = (r.stderr or r.stdout or f"exit {r.returncode}")[:300]
        except Exception as exc:
            out["context_probe_error"] = f"{type(exc).__name__}: {exc}"
    if isinstance(ctx, dict):
        raw_allowance = ctx.get("allowance") if isinstance(ctx.get("allowance"), dict) else {}
        out["provider_allowance_snapshot"] = {
            "timestamp": ctx.get("timestamp"),
            "session_id": ctx.get("session_id"),
            "context": {k: ctx.get("context", {}).get(k) for k in ("measured", "estimated_total", "limit", "compaction_trigger", "reserve", "compacted", "compaction_count", "last_output", "last_reasoning")},
            "cache": ctx.get("cache"),
            "tokens_all_local_sessions": (ctx.get("tokens") or {}).get("all_local_sessions"),
            "tokens_current_session": (ctx.get("tokens") or {}).get("session"),
            "allowance": {"go": raw_allowance.get("go")} if raw_allowance.get("go") is not None else {},
            "allowance_projection": ctx.get("allowance_projection"),
            "recommended_action_from_context_tool": ctx.get("recommended_action"),
        }
        out["provider_unavailable"] = ctx.get("unavailable") or []
    if not db.is_file():
        out["database_error"] = "OpenCode SQLite database not found"
        return out
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=5)
        con.row_factory = sqlite3.Row
    except Exception as exc:
        out["database_error"] = f"{type(exc).__name__}: {exc}"
        return out
    try:
        now = time.time() * 1000
        for sid in target_ids:
            srow = con.execute(
                "select id,title,model,tokens_input,tokens_output,tokens_reasoning,tokens_cache_read,tokens_cache_write,time_created,time_updated from session_v2 where id=?",
                (sid,)).fetchone()
            if not srow:
                out["sessions"][sid] = {"available": False, "reason": "session row not found"}
                continue
            raw_model = srow["model"]
            try:
                model = json.loads(raw_model) if isinstance(raw_model, str) else raw_model
            except Exception:
                model = raw_model
            msg_rows = con.execute(
                "select time_created,data from session_message where session_id=? and type='assistant'", (sid,)).fetchall()
            token_rollups = {}
            for label, cutoff in (("all", 0), ("24h", now - 86_400_000), ("5h", now - 5 * 3_600_000)):
                n = 0; inp = out_tok = rea = cache = 0
                for r in msg_rows:
                    if r["time_created"] < cutoff:
                        continue
                    try:
                        d = json.loads(r["data"])
                    except Exception:
                        continue
                    t = d.get("tokens") or {}
                    if not isinstance(t, dict) or not t:
                        continue
                    n += 1
                    inp += int(t.get("input") or 0)
                    out_tok += int(t.get("output") or 0)
                    rea += int(t.get("reasoning") or 0)
                    cache += int((t.get("cache") or {}).get("read") or 0)
                token_rollups[label] = {"assistant_messages": n, "uncached_input_tokens": inp,
                                        "cache_read_tokens": cache, "output_tokens": out_tok,
                                        "reasoning_tokens": rea}
            part_rows = con.execute(
                "select p.type,p.data from session_part p join session_message m on p.message_id=m.id where p.session_id=?",
                (sid,)).fetchall()
            part_counts = collections.Counter(); part_chars = collections.Counter()
            tool_counts = collections.Counter(); tool_chars = collections.Counter()
            for pr in part_rows:
                typ = pr["type"]; raw = pr["data"] or ""
                part_counts[typ] += 1; part_chars[typ] += len(raw)
                if typ in ("tool", "tool-result", "tool_result"):
                    try:
                        d = json.loads(raw)
                    except Exception:
                        d = {}
                    name = d.get("tool") or d.get("name") or d.get("toolName") or "unknown"
                    tool_counts[str(name)] += 1
                    tool_chars[str(name)] += len(raw)
            compactions = con.execute("select count(*) n from session_message where session_id=? and type='compaction'", (sid,)).fetchone()["n"]
            out["sessions"][sid] = {
                "label": "current_session" if sid == current else ("main_session_from_execution_state" if sid == main_id else "other"),
                "title": srow["title"], "model": model, "time_created_ms": srow["time_created"], "time_updated_ms": srow["time_updated"],
                "session_v2_cumulative": {
                    "input_tokens": srow["tokens_input"], "output_tokens": srow["tokens_output"],
                    "reasoning_tokens": srow["tokens_reasoning"], "cache_read_tokens": srow["tokens_cache_read"],
                    "cache_write_tokens": srow["tokens_cache_write"],
                },
                "assistant_token_rollups": token_rollups,
                "compaction_events_count": compactions,
                "part_counts": dict(part_counts),
                "part_serialized_chars": dict(part_chars),
                "approximate_tool_tokens_chars_div4": int(sum(part_chars[t] for t in ("tool", "tool-result", "tool_result")) / 4),
                "tool_call_counts": dict(tool_counts.most_common()),
                "tool_serialized_chars": dict(tool_chars.most_common()),
            }
        recent = con.execute(
            "select id,title,model,tokens_input,tokens_output,tokens_reasoning,tokens_cache_read,tokens_cache_write,time_updated from session_v2 order by time_updated desc limit 12"
        ).fetchall()
        for r in recent:
            out["recent_sessions_cumulative"].append({
                "id": r["id"], "title": r["title"], "model": r["model"],
                "input": r["tokens_input"], "cache_read": r["tokens_cache_read"],
                "output": r["tokens_output"], "reasoning": r["tokens_reasoning"],
                "time_updated_ms": r["time_updated"],
            })
    except Exception as exc:
        out["database_error"] = f"{type(exc).__name__}: {exc}"
    finally:
        try:
            con.close()
        except Exception:
            pass
    out["actionable_recommendations"] = [
        "Use bounded deterministic retrieval CLIs (research_evidence.py / scientific_support.py) instead of full-log/shell dumps; serialized tool-part volume is measurable and large relative to output tokens.",
        "Route large raw outputs to files and read targeted excerpts; avoid repeated whole-file reads and repeated shell reconnaissance.",
        "Batch targeted edits and verify once after the final material edit rather than iterative rereads; keep generated specifications/evidence external and pass references.",
        "Preserve stable instruction prefixes when supported, but do not optimize cache-hit percentage as an end in itself: cache reads are large in absolute terms and provider cache pricing/TTL is not locally observable.",
        "Keep durable evidence/checkpoints in files at safe boundaries to reduce compaction churn; main session has experienced repeated compactions.",
        "Treat remaining allowance and all sessions as sharing one provider account; no per-session allowance isolation is exposed locally. Avoid using main research session for deterministic extraction or formatting work.",
    ]
    return out


def write_allowance_report(root: Path, support_dir: Path, audit: dict[str, Any]) -> tuple[Path, Path]:
    data_dir = support_dir / "data"; data_dir.mkdir(parents=True, exist_ok=True)
    jp = data_dir / "allowance_audit.json"
    write_json(jp, audit)
    lines: list[str] = []
    lines.append("# Allowance and harness consumption audit\n")
    lines.append(f"_Generated {audit.get('generated_at')} from local OpenCode read-only telemetry. Provider meters are aggregate rolling/weekly/monthly observations; no billing formula is inferred._\n")
    lines.append("## Measured provider aggregate (local API snapshot)\n")
    snap = audit.get("provider_allowance_snapshot") or {}
    if snap:
        if snap.get("timestamp"):
            lines.append(f"- Snapshot time: {snap['timestamp']}; session: `{snap.get('session_id')}`.\n")
        al = snap.get("allowance") or {}
        meters = (al.get("go") or {}) if isinstance(al, dict) else {}
        for name in ("rolling", "weekly", "monthly"):
            m = meters.get(name) or {}
            if m:
                lines.append(f"- **{name}**: reported {m.get('percent')}% (limited={m.get('limited')}), resets {m.get('resets_at')} ({m.get('resets_in_hours')} h).\n")
        proj = snap.get("allowance_projection") or {}
        if proj:
            lines.append("- Local snapshot rate estimates (not provider formulas): " + "; ".join(
                f"{k} {v.get('rate_pct_per_hour')} %/h over {v.get('window_hours')} h" for k, v in proj.items() if isinstance(v, dict)) + ".\n")
        ctx = snap.get("context") or {}
        if ctx:
            lines.append(f"- Current support-session context: measured={ctx.get('measured')} / limit={ctx.get('limit')} (compactions={ctx.get('compaction_count')}, compacted={ctx.get('compacted')}).\n")
        cache = snap.get("cache") or {}
        if isinstance(cache, dict) and cache.get("session"):
            cs = cache["session"]
            lines.append(f"- Current session weighted cache hit: {cs.get('hit_weighted_pct')}% (uncached input={cs.get('input')}, cache read={cs.get('cache_read')}, cache write={cs.get('cache_write')}).\n")
    else:
        lines.append("- Provider aggregate snapshot unavailable in this run.\n")
    lines.append("\n## Measured local consumption by session\n")
    for sid, s in (audit.get("sessions") or {}).items():
        if not isinstance(s, dict) or not s.get("available", True) or "session_v2_cumulative" not in s:
            continue
        lines.append(f"### {s.get('label')} — {s.get('title') or sid}\n")
        cum = s["session_v2_cumulative"]; r24 = (s.get("assistant_token_rollups") or {}).get("24h") or {}
        lines.append(f"- Cumulative counters: uncached input **{cum.get('input_tokens')}**, cache read **{cum.get('cache_read_tokens')}**, output **{cum.get('output_tokens')}**, reasoning **{cum.get('reasoning_tokens')}**; cache write {cum.get('cache_write_tokens')}.\n")
        lines.append(f"- Last 24h assistant messages: {r24.get('assistant_messages')} (uncached input {r24.get('uncached_input_tokens')}, cache read {r24.get('cache_read_tokens')}, output {r24.get('output_tokens')}, reasoning {r24.get('reasoning_tokens')}).\n")
        lines.append(f"- Compaction events recorded: **{s.get('compaction_events_count')}**.\n")
        tc = s.get("tool_call_counts") or {}
        lines.append("- Tool calls: " + (", ".join(f"{k}={v}" for k, v in list(tc.items())[:10]) or "none recorded") + ".\n")
        pchars = s.get("part_serialized_chars") or {}
        tool_chars = sum(v for k, v in pchars.items() if k in ("tool", "tool-result", "tool_result"))
        lines.append(f"- Serialized part characters: tool={tool_chars} (~{s.get('approximate_tool_tokens_chars_div4')} tokens at chars/4 estimate), reasoning={pchars.get('reasoning')}, text={pchars.get('text')}.\n")
        if tc:
            top_chars = s.get("tool_serialized_chars") or {}
            lines.append("- Tool serialized-char leaders: " + ", ".join(f"{k}={v}" for k, v in list(top_chars.items())[:6]) + ".\n")
    lines.append("\n## Measured facts, estimates, unavailable information\n")
    mvu = audit.get("measured_vs_unavailable") or {}
    lines.append("- **Measured:** " + "; ".join(mvu.get("measured") or []) + ".\n")
    lines.append("- **Estimates (not measurements):** " + "; ".join(mvu.get("estimated") or []) + ".\n")
    lines.append("- **Unavailable / not fabricated:** " + "; ".join(mvu.get("unavailable") or []) + ".\n")
    if audit.get("provider_unavailable"):
        lines.append("- Local telemetry tool caveats: " + "; ".join(str(x) for x in audit["provider_unavailable"]) + ".\n")
    lines.append("\n## Diagnosis and actionable recommendations\n")
    # Measured-derived diagnostic hints (keep conditional; no exact billing claims).
    sess = audit.get("sessions") or {}
    main = next((s for s in sess.values() if isinstance(s, dict) and s.get("label") == "main_session_from_execution_state"), None)
    cur = next((s for s in sess.values() if isinstance(s, dict) and s.get("label") == "current_session"), None)
    if main:
        cum = main.get("session_v2_cumulative") or {}
        lines.append(f"- Main research session has very large cumulative token counts and tool volume (output={cum.get('output_tokens')}, reasoning={cum.get('reasoning_tokens')}, tool calls={sum((main.get('tool_call_counts') or {}).values())}). Output/reasoning and repeated tool interaction are plausible major allowance drivers, but local telemetry cannot assign provider-specific charges.\n")
    if cur:
        cum = cur.get("session_v2_cumulative") or {}
        lines.append(f"- Support session itself is also a material consumer (output={cum.get('output_tokens')}, reasoning={cum.get('reasoning_tokens')}, tool calls={sum((cur.get('tool_call_counts') or {}).values())}); keep routine work deterministic and avoid long support-session trajectories.\n")
    for rec in audit.get("actionable_recommendations") or []:
        lines.append(f"- {rec}\n")
    lines.append("\n## Scope / integrity\n- Read-only local telemetry only; no credential, token secret, or paid inference is stored here.\n- Token counters do not define subscription-allowance billing; provider-reported aggregate percentages are the only observed allowance depletion measure.\n")
    mp = support_dir / "ALLOWANCE_AND_HARNESS_AUDIT.md"
    mp.write_text("".join(lines), encoding="utf-8", newline="\n")
    return mp, jp


# ---------------------------------------------------------------------------
# Briefing / cards / families generation
# ---------------------------------------------------------------------------

def select_pivotal(matrix: dict[str, dict[str, Any]], pairs: list[dict[str, Any]], foundation: dict[str, Any]) -> list[str]:
    selected: list[str] = []

    def add(eid: str | None):
        if eid and eid in matrix and eid not in selected:
            selected.append(eid)

    # Production identity evidence first: champion and declared comparator only.
    ids = foundation.get("identities") if isinstance(foundation.get("identities"), dict) else {}
    idents = ids.get("identities") or {}
    for role in ("historical_validated_champion", "m1425_external_match_comparator"):
        ident = idents.get(role) if isinstance(idents, dict) else None
        if not isinstance(ident, dict):
            continue
        for text_bits in (ident.get("description") or "", *(ident.get("evidence") or [])):
            cid = canonical_id(text_bits)
            if cid in matrix:
                add(cid)
                break
    # Recent high-confidence transfer pairs; keep both sides for direct comparison.
    recent_high = [p for p in pairs if p.get("confidence") == "high"
                   and max(id_number(p["screen_id"]), id_number(p["confirmation_id"])) >= 1400]
    for pair in sorted(recent_high, key=lambda p: (id_number(p["screen_id"]), id_number(p["confirmation_id"]))):
        add(pair["screen_id"]); add(pair["confirmation_id"])
        if len(selected) >= 12:
            break
    # Explicit foundational restriction-history IDs.
    reg = foundation.get("register") or {}
    for r in reg.get("lifted_experiment_restrictions", []) or []:
        for x in r.get("affected_experiments", []) or []:
            cid = canonical_id(x)
            if cid:
                add(cid)
    # Recent high-information diagnostics, numeric failures, integrity stops and postmortems.
    def info_score(eid: str, row: dict[str, Any]) -> tuple[float, str]:
        score = 0.0
        if row.get("foundation_status") == "conditionally_interpretable_known_restriction_history":
            score += 10
        if row.get("historical_verdict") == "diagnostic_integrity_defect":
            score += 9
        if row.get("historical_verdict") == "invalid_or_infrastructure_stop":
            score += 5
        if row.get("research_family") == "diagnostic_postmortem_and_review":
            score += 7
        if row.get("match_point_effect") is not None:
            score += 4
            if abs(float(row["match_point_effect"])) >= 0.03:
                score += 3
        if row.get("action_change_frequency"):
            score += 2
        if row.get("clock_compliance", {}).get("status") in ("failed", "passed"):
            score += 1
        if any(k in str(row.get("historical_outcome") or "").lower() for k in ("postmortem", "feasibility gate failed", "integrity stop", "inconclusive", "did not replicate", "proxy")):
            score += 2
        if eid.startswith("M") and id_number(eid) >= 1400:
            score += 2.0 + min(2.0, (id_number(eid) - 1400) / 40.0)
        return (score, eid)
    def recent_candidates():
        return [(eid, r) for eid, r in matrix.items() if eid.startswith("M") and id_number(eid) >= 1400 and eid not in selected]
    # Reserve one high-information representative for each major family.
    for fam in ("diagnostic_postmortem_and_review", "endgame_exact", "depth2_search",
                "clock_deadline_runtime", "learned_evaluator_and_spatial",
                "opponent_modeling_and_inference", "evaluation_utility_and_risk"):
        cands = [(eid, r) for eid, r in recent_candidates() if r.get("research_family") == fam]
        if cands:
            add(max(cands, key=lambda kv: info_score(*kv))[0])
        if len(selected) >= 19:
            break
    # One latest recorded acceptance/adoption example if room.
    accepted = sorted([eid for eid, r in matrix.items() if r.get("historical_verdict") == "accepted_or_adopted_recorded"],
                      key=id_num_key, reverse=True)
    for eid in accepted:
        add(eid)
        if len(selected) >= 20:
            break
    # Fill remaining slots with highest-information recent rows.
    for eid, row in sorted(recent_candidates(), key=lambda kv: info_score(*kv), reverse=True):
        add(eid)
        if len(selected) >= 20:
            break
    return selected[:20]


def build_card(eid: str, row: dict[str, Any], matrix: dict[str, dict[str, Any]],
               pairs: list[dict[str, Any]]) -> dict[str, Any]:
    tags = []
    if row.get("historical_verdict") == "accepted_or_adopted_recorded": tags.append("historical_acceptance_recorded")
    if row.get("historical_verdict") == "confirmation_failed": tags.append("confirmation_failure")
    if row.get("historical_verdict") == "invalid_or_infrastructure_stop": tags.append("integrity_or_infrastructure_stop")
    if row.get("retrospective_classification") in ("proxy_transfer_failure", "demonstrated_harm_on_recorded_metric", "gate_failed_despite_positive_interval"):
        tags.append(row["retrospective_classification"])
    if row.get("foundation_status") == "conditionally_interpretable_known_restriction_history":
        tags.append("foundation_restriction_history")
    if row.get("research_family") in ("diagnostic_postmortem_and_review",):
        tags.append("diagnostic_or_postmortem")
    related = []
    for p in pairs:
        if p["screen_id"] == eid:
            related.append({"id": p["confirmation_id"], "relation": "confirmation_followup", "effect": matrix.get(p["confirmation_id"], {}).get("match_point_effect")})
        elif p["confirmation_id"] == eid:
            related.append({"id": p["screen_id"], "relation": "screen_predecessor", "effect": matrix.get(p["screen_id"], {}).get("match_point_effect")})
    for other, orow in matrix.items():
        if other != eid and orow.get("research_family") == row.get("research_family") and len(related) < 5:
            if orow.get("match_point_effect") is not None:
                related.append({"id": other, "relation": "same_family_numeric_record", "effect": orow.get("match_point_effect")})
    related = related[:6]
    family = row.get("research_family")
    impl = []
    for ref in row.get("evidence_refs", []) or []:
        if ref.endswith(".py"):
            impl.append(ref)
    impl.extend([f"mitsake/scripts/{eid.lower()}_*.py (if present; see implementation lookup)"][:1])
    competing = []
    if row.get("retrospective_classification") == "proxy_transfer_failure" or row.get("historical_verdict") == "confirmation_failed":
        competing = [
            "The screen contrast may be noise/selection or a non-transferable proxy effect.",
            "A real but practically small mechanism effect remains compatible with the data; non-confirmation is not proof of zero effect.",
            "Config, opponent, seed or measurement changes between screen and confirmation could explain divergence.",
        ]
    elif row.get("match_point_effect") is not None and row.get("match_point_effect") < 0:
        competing = [
            "Recorded negative effect may reflect noise, selection, or mechanism mismatch rather than a general law.",
            "Implementation/clock/context differences could interact with the mechanism; inspect audits and configs.",
        ]
    elif row.get("historical_verdict") == "invalid_or_infrastructure_stop":
        competing = ["Execution/integrity failure invalidates outcome inference; this is not evidence that the mechanism itself fails."]
    elif row.get("historical_verdict") == "accepted_or_adopted_recorded":
        competing = ["Historical acceptance may rely on older baselines/conditions; verify identity, comparator and contemporary replication before reuse."]
    else:
        competing = ["Diagnostic/feasibility evidence is not a strength verdict; alternate mechanisms and confounding explanations remain open."]
    return {
        "id": eid,
        "research_family": family,
        "tags": sorted(set(tags)),
        "scientific_question": row.get("hypothesis") or row.get("title"),
        "mechanism": row.get("mechanism") or row.get("candidate_configuration"),
        "design": {
            "baseline": row.get("baseline"),
            "candidate": row.get("candidate_configuration"),
            "source_revision": row.get("source_revision"),
            "opponent": row.get("opponent"),
            "rules_lexicon": row.get("rules_lexicon"),
            "independent_units": row.get("independent_units"),
            "sample_size": row.get("sample_size"),
            "foundation_status": row.get("foundation_status"),
        },
        "principal_results": {
            "match_point_effect": row.get("match_point_effect"),
            "match_point_ci95": row.get("match_point_ci95"),
            "spread_effect": row.get("spread_effect"),
            "spread_ci95": row.get("spread_ci95"),
            "wdl_control": row.get("wdl_control"),
            "wdl_candidate": row.get("wdl_candidate"),
            "action_change_frequency": row.get("action_change_frequency"),
            "computational_cost": row.get("computational_cost"),
            "clock_compliance": row.get("clock_compliance"),
            "historical_verdict": row.get("historical_verdict"),
            "retrospective_classification": row.get("retrospective_classification"),
        },
        "uncertainty": {
            "uncertainty_text": row.get("uncertainty_text"),
            "verification_status": row.get("verification_status"),
            "extraction_confidence": row.get("extraction_confidence"),
            "missing_fields": row.get("missing_fields", []),
        },
        "limitations": [
            "Deterministic extraction from historical artifacts; inspect original evidence for consequential decisions.",
            "No strength inference is added by this card; historical verdict and retrospective classification are separate.",
            "Historical closure is candidate/cohort-scoped on tested conditions; it is not automatic proof the underlying mechanism is exhausted. Materially different reconsideration is allowed under docs/research/METHODOLOGY.md; fresh independent evidence is required for confirmation/promotion.",
        ] + ([f"Foundational triage: {row.get('foundation_basis')}"] if row.get("foundation_basis") else []),
        "competing_interpretations": competing,
        "related_experiments": related,
        "evidence_refs": row.get("evidence_refs", []),
        "implementation_surfaces": impl[:4],
        "provenance": row.get("provenance"),
    }


def format_card(card: dict[str, Any], max_chars: int = 3800) -> str:
    def line(label: str, value: Any) -> str:
        if value is None or value == "" or value == {} or value == []:
            return ""
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False, sort_keys=True)
        return f"- **{label}:** {value}\n"
    pr = card.get("principal_results") or {}
    text = f"## {card['id']} — {card.get('research_family')}\n"
    text += line("Tags", ", ".join(card.get("tags") or []) or None)
    text += line("Question", card.get("scientific_question"))
    text += line("Mechanism", card.get("mechanism"))
    d = card.get("design") or {}
    text += line("Units/sample", f"{d.get('independent_units')}; {d.get('sample_size')}")
    text += line("Effects", f"MP={pr.get('match_point_effect')} CI={pr.get('match_point_ci95')}; spread={pr.get('spread_effect')} CI={pr.get('spread_ci95')}")
    text += line("Verdict / classification", f"{pr.get('historical_verdict')} / {pr.get('retrospective_classification')}")
    text += line("Clock / verification", f"{pr.get('clock_compliance')}; {card.get('uncertainty', {}).get('verification_status')}")
    text += line("Evidence", ", ".join(card.get("evidence_refs") or []))
    text += line("Competing interpretations", " | ".join(card.get("competing_interpretations") or []))
    if len(text) > max_chars:
        text = text[: max_chars - 20].rstrip() + "\n…[truncated]\n"
    return text


def build_families(matrix: dict[str, dict[str, Any]], pairs: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for row in matrix.values():
        groups[row.get("research_family") or "unspecified"].append(row)
    families = []
    for fam in sorted(groups):
        rows = sorted(groups[fam], key=lambda r: id_num_key(r["id"]))
        outcomes = collections.Counter(r.get("historical_outcome_class") for r in rows)
        verdicts = collections.Counter(r.get("historical_verdict") for r in rows)
        rclasses = collections.Counter(r.get("retrospective_classification") for r in rows)
        numeric = [r for r in rows if r.get("match_point_effect") is not None]
        contradictions = [r["id"] for r in rows if r.get("retrospective_classification") in ("proxy_transfer_failure", "demonstrated_harm_on_recorded_metric", "gate_failed_despite_positive_interval")]
        accepted = [r["id"] for r in rows if r.get("historical_verdict") == "accepted_or_adopted_recorded"]
        reps = sorted(rows, key=lambda r: (0 if r["id"] in accepted or r["id"] in contradictions else 1, -id_num_key(r["id"])[1] if r["id"].startswith("M") else -id_number(r["id"]), r["id"]))[:8]
        families.append({
            "family": fam,
            "description": FAMILY_DESCRIPTIONS.get(fam, ""),
            "n_ids": len(rows),
            "with_numeric_mp_effect": len(numeric),
            "outcome_class_counts": dict(sorted(outcomes.items())),
            "historical_verdict_counts": dict(sorted(verdicts.items())),
            "retrospective_classification_counts": dict(sorted(rclasses.items())),
            "accepted_recorded_ids": accepted[:15],
            "contradiction_or_failure_ids": contradictions[:20],
            "representative_ids": [r["id"] for r in reps],
            "related_transfer_pairs": [f"{p['screen_id']}->{p['confirmation_id']}" for p in pairs if p.get("research_family") == fam][:15],
            "coverage": {
                "has_hypothesis": sum(bool(r.get("hypothesis")) for r in rows),
                "has_match_point_effect": len(numeric),
                "has_ci": sum(bool(r.get("match_point_ci95")) for r in rows),
                "has_units": sum(bool((r.get("independent_units") or {}).get("n")) for r in rows),
            },
            "caution": "Family grouping is deterministic text triage, not a causal taxonomy; effects are not pooled across incompatible configs/objectives.",
        })
    return {"schema": "mitsake-research-families/v1", "generated_at": now_iso(),
            "count_families": len(families),
            "families": families}


def build_briefing(root: Path, matrix: dict[str, dict[str, Any]], families: dict[str, Any],
                   pairs: list[dict[str, Any]], contamination: dict[str, Any],
                   power_rows: list[dict[str, Any]], foundation: dict[str, Any],
                   resources: dict[str, Any], census_rows: list[dict[str, Any]]) -> str:
    ids = foundation.get("identities") if isinstance(foundation.get("identities"), dict) else {}
    ident = (ids.get("identities") or {}).get("historical_validated_champion") or {}
    reg = foundation.get("register") if isinstance(foundation.get("register"), dict) else {}
    lines: list[str] = []
    lines.append("# Astra scientific support briefing (derived, rebuildable)\n")
    lines.append(f"_Built {now_iso()} from authoritative repository artifacts. Originals are authoritative; this is a compact evidence map, not new research findings or instructions to Astra._\n")
    lines.append("## 1. Current verified production / foundation state\n")
    lines.append(f"- Historical validated champion: **{ident.get('id') or 'unknown'}** — status `{ident.get('status') or 'unknown'}`; {ident.get('description')}\n")
    lines.append(f"- Foundation register: `{foundation.get('register_path')}`; completion_claimed=`{(reg.get('reconciliation') or {}).get('completion_claimed')}`; release blockers={len(reg.get('production_release_blockers') or [])}; active restrictions={len(reg.get('active_experiment_restrictions') or [])}. This is correctness closure, not a strength claim.\n")
    lines.append(f"- Corpus census: **{len(census_rows)} IDs** indexed from registry/structured records/vault filenames; structured register records={sum(1 for r in census_rows if r.get('has_experiment_record'))}, registry-present={sum(1 for r in census_rows if r.get('has_registry_record'))}, IDs with closeout={sum(1 for r in census_rows if r.get('has_closeout'))}.\n")
    lines.append("## 2. Strongest evidence of competitive stall / failure to transfer\n")
    recent_verdicts: dict[str, list[str]] = collections.defaultdict(list)
    for eid, row in sorted(matrix.items(), key=lambda kv: id_num_key(kv[0]), reverse=True):
        if id_number(eid) >= 1400:
            recent_verdicts[row.get("historical_verdict")].append(eid)
    lines.append("- Recent M1400+ verdict counts: " + ", ".join(f"{k}={len(v)}" for k, v in sorted(recent_verdicts.items())) + ".\n")
    lines.append("- Transfer candidates (screen -> confirmation):\n")
    shown = 0
    for p in sorted(pairs, key=lambda x: (0 if x.get("confidence") == "high" else 1, id_num_key(x["screen_id"]))):
        if p.get("confidence") not in ("high", "medium"):
            continue
        s = p.get("screen") or {}; c = p.get("confirmation") or {}
        if s.get("match_point_effect") is None and c.get("match_point_effect") is None:
            continue
        lines.append(f"  - {p['screen_id']} -> {p['confirmation_id']} (`{p['confidence']}`): screen MP {s.get('match_point_effect')} CI {s.get('match_point_ci95')} → confirmation MP {c.get('match_point_effect')} CI {c.get('match_point_ci95')}.\n")
        shown += 1
        if shown >= 8: break
    if not shown:
        lines.append("  - No linked numeric screen/confirmation pair found by deterministic extraction; see proxy-transfer data.\n")
    lines.append("## 3. Repeatedly failing research families (descriptive counts; no effect pooling)\n")
    fams = sorted(families.get("families") or [], key=lambda f: (-f.get("n_ids", 0), f.get("family")))
    for f in fams[:7]:
        v = f.get("historical_verdict_counts") or {}
        lines.append(f"- **{f['family']}**: {f.get('n_ids')} IDs; numeric MP effects={f.get('with_numeric_mp_effect')}; verdicts={v}.\n")
    lines.append("## 4. Historical mechanisms with recorded acceptance/adoption\n")
    accepted = [eid for eid, r in matrix.items() if r.get("historical_verdict") == "accepted_or_adopted_recorded"]
    lines.append(f"- Accepted/adopted-recorded IDs ({len(accepted)}): {', '.join(sorted(accepted, key=id_num_key)[:30]) or 'none detected'}. Production identity and evidence references should be verified before reuse; no new promotion is inferred.\n")
    lines.append("## 5. Proxy-transfer evidence\n")
    high = [p for p in pairs if p.get("confidence") == "high"]
    numeric_pairs = [p for p in pairs if p["screen"].get("match_point_effect") is not None and p["confirmation"].get("match_point_effect") is not None]
    agree = [p for p in numeric_pairs if p.get("directional_agreement") is True]
    disagree = [p for p in numeric_pairs if p.get("directional_agreement") is False]
    lines.append(f"- Indexed pairs: {len(pairs)} total, {len(high)} high-confidence, {len(numeric_pairs)} with both numeric MP estimates; sign agreement {len(agree)}/{len(numeric_pairs)}, sign disagreement {len(disagree)}/{len(numeric_pairs)}. This historical linked subset is selected/conditioned and cannot estimate a false-negative rate.\n")
    lines.append("## 6. Computation / cost signals\n")
    neg_compute = []
    for eid, r in matrix.items():
        fam = r.get("research_family")
        if fam in ("depth2_search", "candidate_support_and_allocation", "endgame_exact") and isinstance(r.get("match_point_effect"), (int, float)) and r["match_point_effect"] < 0:
            neg_compute.append(f"{eid} ({fam}, MP {r['match_point_effect']:.4g}, CI {r.get('match_point_ci95')})")
    lines.append("- Recorded negative point estimates in compute/search-heavy families: " + ("; ".join(neg_compute[:10]) if neg_compute else "none extracted") + ". Do not infer causality from point estimates alone.\n")
    lines.append("## 7. Strategic opportunity / decision-loss evidence\n")
    diag = [eid for eid, r in matrix.items() if r.get("research_family") == "diagnostic_postmortem_and_review" or "postmortem" in str(r.get("historical_outcome") or "").lower() or "opportunity" in str(r.get("hypothesis") or "").lower()]
    lines.append("- Diagnostic/postmortem/opportunity-related IDs: " + (", ".join(sorted(diag, key=id_num_key)[-15:]) or "none extracted") + ". See `decisions` command and original postmortem artifacts; realized losses are not automatically decision errors.\n")
    lines.append("## 8. Uncertainty and missing-data caveats\n")
    high_conf = sum(1 for r in matrix.values() if r.get("extraction_confidence") == "high")
    med_conf = sum(1 for r in matrix.values() if r.get("extraction_confidence") == "medium")
    lines.append(f"- Extraction confidence: high={high_conf}, medium={med_conf}, low/minimal={len(matrix)-high_conf-med_conf}. Missing fields are preserved as null; historical prose is not inventively converted into metrics.\n- Statistical power recalculations are available for {len(power_rows)} structured unit-level datasets; recomputed normal intervals are not substitutes for original bootstrap intervals.\n")
    lines.append("## 9. Foundational remediation relationship\n")
    lines.append(f"- Triage file maps {len(contamination.get('items') or [])} correction items to surface-overlap experiment IDs. Explicit lifted-restriction IDs: {', '.join(x['id'] for x in contamination.get('known_explicit_restriction_history') or []) or 'none'}. No historical experiment is automatically invalidated; unknown reachability is labeled.\n")
    lines.append("## 10. Highest-information unresolved questions for Astra\n")
    lines.append("- Why do positive local/screen effects fail to survive fresh confirmation (selection, proxy validity, clock/config interaction, or effect-size/power)?\n- Which decision-quality failures are causal for competitive losses versus correlated with realized outcomes?\n- Which mechanisms with recorded positive screens were evaluated under enough independent units, and which remain genuinely underpowered rather than disproven?\n- Which historical findings have a defensible reachability path to corrected foundational code?\n- Which closed directions have a materially different reformulation (representation/objective/evaluator/activation/foundation fix/complement) that merits new exploration? Historical closures are candidate/cohort-scoped; use `reconsider <ID>` and `docs/research/METHODOLOGY.md`.\n")
    lines.append("## 11. Local resource / feasibility constraints\n")
    lines.append(f"- CPU logical cores: {resources.get('cpu_count_logical')}; RAM: {resources.get('ram_total_gb', 'unmeasured')} GB total / {resources.get('ram_available_gb', '?')} GB available; disk free: {resources.get('disk', {}).get('repo_drive_free_gb')} GB; GPU: {resources.get('gpu', {}).get('reason') or resources.get('gpu')}; optional modules present: {[k for k, v in (resources.get('installed_optional_modules') or {}).items() if v]}.\n- Resource availability is not authorization; no paid inference or unauthorized installs. Local allowance/harness consumption audit: `docs/research/support/ALLOWANCE_AND_HARNESS_AUDIT.md` (measured token/tool/context facts vs unavailable provider billing internals).\n")
    lines.append("## 12. Bounded retrieval\n")
    lines.append("- `python docs/research/tools/scientific_support.py family <family>` — Level 1 summary.\n- `... card <ID>` — Level 2 compact evidence card (fallback built from matrix).\n- `... artifact <ID> --role results --excerpt 2500` — Level 3 bounded original artifact view.\n- `... transfer` / `... power --id <ID>` / `... contamination --id <ID>` / `... contradictions` / `... decisions`.\n- `python docs/research/tools/research_evidence.py related <ID>` / `search` / `closed` for the existing FTS index.\n- Support usage, disclosure levels, provenance and handoff protocol: `docs/research/support/README.md`; request queue under `docs/research/support/handoff/` is owner-mediated unless an authorized channel is explicitly provided.\n")
    lines.append("\n_Astra should verify consequential original artifacts; this briefing preserves competing explanations and does not prescribe a research decision._\n")
    return "".join(lines)


def build_resources_for_root(root: Path) -> dict[str, Any]:
    # Avoid launching subprocess during tests/fixtures unless explicitly requested.
    return collect_resources(root)


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def build_support(root: Path, support_dir: Path | None = None, include_resources: bool = True) -> dict[str, Any]:
    support_dir = support_dir or (root / SUPPORT_REL)
    data_dir = support_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    artifacts = index_artifacts(root)
    registry = parse_registry(root)
    records, rec_issues = parse_experiments(root)
    foundation = parse_foundation(root)
    ids = set(artifacts) | set(registry) | set(records)
    # Census rows.
    census_rows = []
    for eid in sorted(ids, key=id_num_key):
        entries = artifacts.get(eid, [])
        roles = collections.Counter(role for a in entries for role in a["roles"])
        keys = key_artifacts(entries)
        reg = choose_registry_row(registry.get(eid, []))
        rec = records.get(eid)
        text_for_type = " ".join(str(x or "") for x in (rec.get("hypothesis") if rec else "", rec.get("config") if rec else "", rec.get("outcome") if rec else "", reg.get("result") if reg else ""))
        low = text_for_type.lower()
        if rec or reg:
            if any(k in low for k in ("development gate", "local diagnostic", "local roots", "feasibility", "preflight", "postmortem", "retrospective", "diagnostic")):
                etype = "development_diagnostic_or_feasibility"
            elif any(k in low for k in ("integrity stop", "infrastructure failure", "aborted", "incoherent")):
                etype = "invalid_or_integrity_stop"
            elif "confirmation" in low and not "required" in low:
                etype = "confirmation_panel_or_record"
            elif "screen" in low or "panel" in low or "macondo" in low or "quackle" in low:
                etype = "screen_or_official_panel"
            else:
                etype = "experiment_or_investigation"
        elif entries:
            etype = "artifact_only_or_incomplete"
        else:
            etype = "registry_only"
        usable = bool(rec or reg or keys.get("closeout") or keys.get("results_md") or keys.get("results_json") or keys.get("summary") or keys.get("diagnostic"))
        has_primary_document = bool(keys.get("closeout") or keys.get("results_md") or keys.get("disposition"))
        census_rows.append({
            "id": eid,
            "kind": "M" if eid.startswith("M") else "EX",
            "experiment_type": etype,
            "artifact_count": len(entries),
            "role_counts": dict(sorted(roles.items())),
            "key_artifacts": keys,
            "has_registry_record": eid in registry,
            "registry_rows": len(registry.get(eid, [])),
            "has_experiment_record": eid in records,
            "has_primary_document": has_primary_document,
            "has_closeout": bool(keys.get("closeout")),
            "has_results": bool(keys.get("results_md") or keys.get("results_json")),
            "has_summary": bool(keys.get("summary")),
            "has_diagnostic": bool(keys.get("diagnostic") or keys.get("postmortem")),
            "has_audit": bool(keys.get("audit")),
            "has_freeze": bool(keys.get("freeze")),
            "has_panel_progress_turns": bool(keys.get("panel") or roles.get("progress") or roles.get("turns")),
            "usable_evidence": usable,
            "missing_primary_document": not has_primary_document,
            "source_lanes": [x for x, ok in (("artifacts", bool(entries)), ("registry", eid in registry), ("experiments_jsonl", eid in records)) if ok],
            "latest_artifact_mtime_ms": max((a["mtime_ms"] for a in entries), default=None),
        })
    write_jsonl(data_dir / "census.jsonl", census_rows)
    # Matrix and power.
    power_sources: dict[str, list[dict[str, Any]]] = {}
    matrix: dict[str, dict[str, Any]] = {}
    for eid in sorted(ids, key=id_num_key):
        row = build_matrix_row(root, eid, artifacts.get(eid, []), registry.get(eid, []), records.get(eid), foundation, power_sources)
        matrix[eid] = row
    write_jsonl(data_dir / "evidence_matrix.jsonl", [matrix[k] for k in sorted(matrix, key=id_num_key)])
    power_rows = build_power_rows(power_sources)
    write_jsonl(data_dir / "statistical_power.jsonl", power_rows)
    pairs = build_transfer_pairs(matrix, records, registry)
    write_jsonl(data_dir / "proxy_transfer.jsonl", pairs)
    # Transfer summary.
    numeric_pairs = [p for p in pairs if p["screen"].get("match_point_effect") is not None and p["confirmation"].get("match_point_effect") is not None]
    agree = sum(1 for p in numeric_pairs if p.get("directional_agreement") is True)
    transfer_summary = {
        "schema": "mitsake-proxy-transfer-summary/v1", "generated_at": now_iso(),
        "n_pairs": len(pairs),
        "confidence_counts": dict(collections.Counter(p.get("confidence") for p in pairs)),
        "numeric_both_pairs": len(numeric_pairs),
        "directional_agreement_n": agree,
        "directional_disagreement_n": len(numeric_pairs) - agree,
        "directional_agreement_fraction_observed_linked_numeric": round(agree / len(numeric_pairs), 6) if numeric_pairs else None,
        "cautions": [
            "Pairs are discovered from explicit historical texts and metadata, not a randomized sample.",
            "No false-negative rate can be estimated because unconfirmed candidates are not a comparable denominator.",
            "Relationships may reuse seeds/cohorts and are not guaranteed independent.",
            "Descriptive association only; no causal conclusion about proxy validity is asserted.",
        ],
    }
    write_json(data_dir / "proxy_transfer_summary.json", transfer_summary)
    families = build_families(matrix, pairs)
    write_json(data_dir / "families.json", families)
    contamination = build_contamination(matrix, foundation)
    write_json(data_dir / "foundation_contamination.json", contamination)
    trajectory = build_trajectory(root, matrix, foundation)
    write_json(data_dir / "trajectory.json", trajectory)
    decision_cases = build_decision_cases(root, artifacts)
    write_json(data_dir / "decision_loss_cases.json", decision_cases)
    resources = build_resources_for_root(root) if include_resources else {"schema": "mitsake-resource-snapshot/v1", "generated_at": now_iso(), "gpu": {"available": False, "reason": "not collected in this build"}, "constraints": ["not collected"]}
    write_json(data_dir / "resources.json", resources)
    pivotal_ids = select_pivotal(matrix, pairs, foundation)
    cards = [build_card(eid, matrix[eid], matrix, pairs) for eid in pivotal_ids if eid in matrix]
    write_jsonl(data_dir / "pivotal_cards.jsonl", cards)
    # Matrix size is capped for the priority cohort but include all sparse records; mark priority.
    priority_ids = {eid for eid in matrix if (eid.startswith("M") and id_number(eid) >= 1100) or eid in {x["screen_id"] for x in pairs} | {x["confirmation_id"] for x in pairs} | set(pivotal_ids)}
    for row in matrix.values():
        row["priority_cohort"] = row["id"] in priority_ids
    write_jsonl(data_dir / "evidence_matrix.jsonl", [matrix[k] for k in sorted(matrix, key=id_num_key)])
    # Briefing.
    briefing = build_briefing(root, matrix, families, pairs, contamination, power_rows, foundation, resources, census_rows)
    (support_dir / "CURRENT_BRIEFING.md").write_text(briefing, encoding="utf-8", newline="\n")
    census_summary = {
        "schema": "mitsake-census-summary/v1", "generated_at": now_iso(),
        "total_ids": len(census_rows),
        "m_ids": sum(1 for r in census_rows if r["kind"] == "M"),
        "ex_ids": sum(1 for r in census_rows if r["kind"] == "EX"),
        "with_registry_record": sum(1 for r in census_rows if r["has_registry_record"]),
        "with_experiment_record": sum(1 for r in census_rows if r["has_experiment_record"]),
        "with_closeout": sum(1 for r in census_rows if r["has_closeout"]),
        "with_results": sum(1 for r in census_rows if r["has_results"]),
        "with_summary_or_diagnostic": sum(1 for r in census_rows if r["has_summary"] or r["has_diagnostic"]),
        "usable_evidence": sum(1 for r in census_rows if r["usable_evidence"]),
        "missing_primary_document": sum(1 for r in census_rows if r["missing_primary_document"]),
        "experiment_type_counts": dict(sorted(collections.Counter(r["experiment_type"] for r in census_rows).items())),
        "source_lane_counts": dict(sorted(collections.Counter(lane for r in census_rows for lane in r["source_lanes"]).items())),
        "cautions": [
            "IDs are distinct canonical experiment identifiers, not necessarily independent scientific experiments.",
            "Missing artifacts mean not found by filename ID in indexed locations, not a scientific negative.",
            "M/EX identifiers can represent milestones, diagnostics, duplicates or follow-ups.",
        ],
    }
    write_json(data_dir / "census_summary.json", census_summary)
    meta = {
        "schema": "mitsake-scientific-support-build/v1",
        "generated_at": now_iso(),
        "root": str(root),
        "ids": len(ids),
        "matrix_rows": len(matrix),
        "priority_cohort_rows": len(priority_ids),
        "power_rows": len(power_rows),
        "transfer_pairs": len(pairs),
        "families": len(families["families"]),
        "pivotal_cards": len(cards),
        "census_summary": census_summary,
        "experiments_jsonl_parse_issues": rec_issues,
        "foundation_register_loaded": bool(foundation.get("register")),
        "foundation_identities_loaded": bool(foundation.get("identities")),
        "data_dir": rel_path(root, data_dir),
        "briefing_path": rel_path(root, support_dir / "CURRENT_BRIEFING.md"),
        "notes": ["Derived rebuildable cache; authoritative originals were not modified."],
    }
    write_json(data_dir / "build_meta.json", meta)
    return meta


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def verify_support(root: Path, support_dir: Path | None = None) -> dict[str, Any]:
    support_dir = support_dir or (root / SUPPORT_REL)
    data_dir = support_dir / "data"

    def load_jsonl(path: Path) -> list[dict[str, Any]]:
        out = []
        if not path.is_file():
            return out
        for ln, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    out.append(obj)
            except Exception as exc:
                findings.append({"severity": "error", "check": "jsonl_parse", "path": str(path), "line": ln, "detail": str(exc)})
        return out

    findings: list[dict[str, Any]] = []
    census = load_jsonl(data_dir / "census.jsonl")
    matrix = load_jsonl(data_dir / "evidence_matrix.jsonl")
    power = load_jsonl(data_dir / "statistical_power.jsonl")
    pairs = load_jsonl(data_dir / "proxy_transfer.jsonl")
    cards = load_jsonl(data_dir / "pivotal_cards.jsonl")
    ids_census = [r.get("id") for r in census]
    ids_matrix = [r.get("id") for r in matrix]
    if len(ids_census) != len(set(ids_census)):
        findings.append({"severity": "error", "check": "duplicate_census_id", "detail": "duplicate IDs in census"})
    if len(ids_matrix) != len(set(ids_matrix)):
        findings.append({"severity": "error", "check": "duplicate_matrix_id", "detail": "duplicate IDs in matrix"})
    missing_from_census = sorted(set(ids_matrix) - set(ids_census), key=id_num_key)
    if missing_from_census:
        findings.append({"severity": "error", "check": "matrix_id_not_in_census", "ids": missing_from_census})
    by_id = {r["id"]: r for r in matrix if r.get("id")}
    # Evidence references must exist.
    for row in matrix:
        for ref in row.get("evidence_refs") or []:
            if ref and not (root / ref).exists():
                findings.append({"severity": "error", "check": "missing_evidence_ref", "id": row.get("id"), "path": ref})
        for key in ("match_point_ci95", "spread_ci95"):
            ci = row.get(key)
            if ci is not None and not (isinstance(ci, list) and len(ci) == 2 and finite_number(ci[0]) is not None and finite_number(ci[1]) is not None and ci[0] <= ci[1]):
                findings.append({"severity": "error", "check": "invalid_ci_order_or_shape", "id": row.get("id"), "field": key, "value": ci})
        units = row.get("independent_units") or {}
        n = units.get("n")
        if n is not None and (not isinstance(n, (int, float)) or n <= 0):
            findings.append({"severity": "error", "check": "invalid_independent_unit_count", "id": row.get("id"), "value": n})
        mp = row.get("match_point_effect")
        if mp is not None and abs(mp) > 1.5:
            findings.append({"severity": "warn", "check": "unusual_mp_effect_magnitude_check_units", "id": row.get("id"), "value": mp})
        if row.get("provenance", {}).get("primary_document") and not (root / row["provenance"]["primary_document"]).exists():
            findings.append({"severity": "error", "check": "missing_primary_document_ref", "id": row.get("id"), "path": row["provenance"]["primary_document"]})
    # Power recomputation checks.
    for prow in power:
        if not prow.get("available"):
            continue
        if prow.get("stored_effect") is not None and finite_number(prow.get("stored_effect")) is not None:
            diff = abs(float(prow["mean"]) - float(prow["stored_effect"]))
            if diff > 1e-3:
                findings.append({"severity": "error", "check": "power_mean_mismatch", "id": prow.get("id"), "detail": f"recomputed {prow['mean']} vs stored {prow['stored_effect']} diff={diff}"})
        ci = prow.get("ci95_normal_approx")
        if ci and not (ci[0] <= ci[1]):
            findings.append({"severity": "error", "check": "power_ci_order", "id": prow.get("id")})
    # Cross-check structured EXPERIMENTS.jsonl metrics vs summary for same ID.
    recs, _ = parse_experiments(root)
    for eid, rec in recs.items():
        if eid not in by_id:
            continue
        rm = rec.get("metrics") if isinstance(rec.get("metrics"), dict) else {}
        a = finite_number(rm.get("delta_mp"))
        b = finite_number(by_id[eid].get("match_point_effect"))
        if a is not None and b is not None and abs(a - b) > 5e-4:
            findings.append({"severity": "error", "check": "record_vs_matrix_effect_mismatch", "id": eid, "record": a, "matrix": b})
        ci = ci_pair(rm.get("mp_ci95")); mci = ci_pair(by_id[eid].get("match_point_ci95"))
        if ci and mci and (abs(ci[0] - mci[0]) > 5e-4 or abs(ci[1] - mci[1]) > 5e-4):
            findings.append({"severity": "warn", "check": "record_vs_matrix_ci_mismatch", "id": eid, "record": ci, "matrix": mci})
    # Duplicate transfer pair keys, card IDs, card consistency.
    pair_keys = [(p.get("screen_id"), p.get("confirmation_id")) for p in pairs]
    if len(pair_keys) != len(set(pair_keys)):
        findings.append({"severity": "error", "check": "duplicate_transfer_pair"})
    for p in pairs:
        for side in ("screen_id", "confirmation_id"):
            if p.get(side) not in by_id:
                findings.append({"severity": "error", "check": "transfer_pair_unknown_id", "id": p.get(side)})
    card_ids = [c.get("id") for c in cards]
    if len(card_ids) != len(set(card_ids)):
        findings.append({"severity": "error", "check": "duplicate_card_id"})
    # Production identity freshness presence (does not claim verification).
    foundation = parse_foundation(root)
    if foundation.get("identities_error"):
        findings.append({"severity": "warn", "check": "production_identity_unreadable", "detail": foundation["identities_error"]})
    if foundation.get("register_error"):
        findings.append({"severity": "warn", "check": "remediation_register_unreadable", "detail": foundation["register_error"]})
    report = {
        "schema": "mitsake-support-verification/v1",
        "generated_at": now_iso(),
        "counts": {"census": len(census), "matrix": len(matrix), "power": len(power), "transfer_pairs": len(pairs), "cards": len(cards)},
        "findings": findings,
        "errors": sum(1 for f in findings if f["severity"] == "error"),
        "warnings": sum(1 for f in findings if f["severity"] == "warn"),
        "ok": not any(f["severity"] == "error" for f in findings),
        "checks": [
            "unique ids", "evidence refs exist", "CI ordering/shape", "unit counts positive",
            "power mean vs stored effect", "structured record vs matrix effect/CI",
            "transfer pair IDs and uniqueness", "card uniqueness", "source file readability",
        ],
        "limitations": [
            "Checks are deterministic structural/consistency checks; they do not independently re-run historical statistical analyses or prove source truth.",
            "Bootstrap CIs are preserved and not replaced by recomputed normal intervals.",
        ],
    }
    write_json(data_dir / "verification_report.json", report)
    return report


# ---------------------------------------------------------------------------
# Retrieval helpers
# ---------------------------------------------------------------------------

def load_data(root: Path, support_dir: Path | None = None) -> tuple[dict[str, Any], dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    support_dir = support_dir or (root / SUPPORT_REL)
    data = support_dir / "data"
    def read_jsonl(name: str) -> list[dict[str, Any]]:
        p = data / name
        if not p.is_file(): return []
        out = []
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip():
                try:
                    obj = json.loads(line)
                    if isinstance(obj, dict): out.append(obj)
                except Exception:
                    pass
        return out
    meta_obj, _ = read_json(data / "build_meta.json") if (data / "build_meta.json").is_file() else (None, "missing")
    meta = meta_obj if isinstance(meta_obj, dict) else {}
    census = read_jsonl("census.jsonl")
    matrix = read_jsonl("evidence_matrix.jsonl")
    return meta if isinstance(meta, dict) else {}, census, {r["id"]: r for r in matrix if r.get("id")}


def bounded_print(text: str, max_chars: int) -> None:
    if len(text) > max_chars:
        text = text[: max_chars - 30].rstrip() + "\n…[output truncated by --max-chars]"
    sys.stdout.write(text if text.endswith("\n") else text + "\n")


# ---------------------------------------------------------------------------
# Handoff protocol
# ---------------------------------------------------------------------------

def handoff_dir(root: Path) -> Path:
    return root / SUPPORT_REL / "handoff" / "requests"


def create_request(root: Path, spec: dict[str, Any]) -> dict[str, Any]:
    req_dir = handoff_dir(root); req_dir.mkdir(parents=True, exist_ok=True)
    required = ("request_id", "scientific_question", "required_operation", "scope", "acceptance_criteria", "priority")
    missing = [k for k in required if not str(spec.get(k) or "").strip()]
    if missing:
        raise ValueError("missing required request fields: " + ", ".join(missing))
    rid = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(spec["request_id"])).strip("-")
    if not rid:
        raise ValueError("invalid request_id")
    path = req_dir / f"{rid}.json"
    if path.is_file():
        existing = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return {"created": False, "idempotent_existing": True, "request": existing, "path": rel_path(root, path)}
    now = now_iso()
    req = {
        "request_id": rid, "status": "pending", "created_at": now, "updated_at": now,
        "scientific_question": spec.get("scientific_question"),
        "required_operation": spec.get("required_operation"),
        "scope": spec.get("scope"),
        "acceptance_criteria": spec.get("acceptance_criteria"),
        "priority": spec.get("priority"),
        "resource_restrictions": spec.get("resource_restrictions") or "local deterministic tools only; no paid inference/plugins; preserve originals",
        "expected_output": spec.get("expected_output") or "concise evidence response with provenance",
        "response": None,
    }
    write_json(path, req)
    return {"created": True, "idempotent_existing": False, "request": req, "path": rel_path(root, path)}


def update_request(root: Path, request_id: str, update: dict[str, Any]) -> dict[str, Any]:
    path = handoff_dir(root) / f"{re.sub(r'[^A-Za-z0-9_.-]+', '-', request_id)}.json"
    if not path.is_file():
        raise FileNotFoundError(f"request not found: {request_id}")
    req = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    allowed_status = {"pending", "running", "completed", "blocked", "failed"}
    if update.get("status") and update["status"] not in allowed_status:
        raise ValueError("invalid status")
    for k in ("status", "result_summary", "uncertainty", "verification_status", "evidence_references", "artifact_location"):
        if k in update and update[k] is not None:
            req[k] = update[k]
    req["updated_at"] = now_iso()
    if update.get("status") in ("completed", "blocked", "failed"):
        req["response"] = {k: req.get(k) for k in ("status", "result_summary", "uncertainty", "verification_status", "evidence_references", "artifact_location") if req.get(k) is not None}
    write_json(path, req)
    return req


def next_request(root: Path, priority: str | None = None, claim: bool = False) -> dict[str, Any] | None:
    """Select the next pending request by priority then age; optionally claim it."""
    req_dir = handoff_dir(root)
    rows = []
    if req_dir.is_dir():
        for p in sorted(req_dir.glob("*.json")):
            try:
                obj = json.loads(p.read_text(encoding="utf-8", errors="replace"))
                if isinstance(obj, dict) and obj.get("status") == "pending":
                    rows.append(obj)
            except Exception:
                pass
    if priority:
        rows = [r for r in rows if str(r.get("priority", "")).lower() == priority.lower()]
    rank = {"high": 0, "normal": 1, "low": 2}
    rows.sort(key=lambda r: (rank.get(str(r.get("priority", "")).lower(), 3), str(r.get("created_at", "")), str(r.get("request_id", ""))))
    if not rows:
        return None
    chosen = rows[0]
    if claim:
        chosen = update_request(root, chosen["request_id"], {"status": "running"})
    return chosen


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def add_root(p: argparse.ArgumentParser):
    p.add_argument("--root", default=os.environ.get("MITSAKE_ROOT", str(DEFAULT_ROOT)))
    p.add_argument("--support-dir", default=None)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build", help="build/refresh support evidence artifacts")
    add_root(p)
    p.add_argument("--skip-resources", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("verify", help="run deterministic consistency checks on generated artifacts")
    add_root(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("allowance-audit", help="read-only local allowance/harness consumption audit")
    add_root(p)
    p.add_argument("--db", default=None)
    p.add_argument("--session", default=None)
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("briefing", help="print compact campaign briefing")
    add_root(p)
    p = sub.add_parser("census", help="query census rows")
    add_root(p)
    p.add_argument("--id")
    p.add_argument("--type")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("family", help="list families or show one family's rows")
    add_root(p)
    p.add_argument("family", nargs="?")
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("card", help="show compact pivotal evidence card (or synthesize from matrix)")
    add_root(p)
    p.add_argument("id")
    p.add_argument("--max-chars", type=int, default=3800)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("reconsider", help="stage-aware reconsideration brief for a historical candidate/effect")
    add_root(p)
    p.add_argument("id")
    p.add_argument("--max-chars", type=int, default=2600)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("artifact", help="list or print bounded excerpt of original artifact")
    add_root(p)
    p.add_argument("id")
    p.add_argument("--role")
    p.add_argument("--list", action="store_true")
    p.add_argument("--excerpt", type=int, default=2500)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("transfer", help="proxy-transfer screen/confirmation evidence")
    add_root(p)
    p.add_argument("--id")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("power", help="statistical power recalculations from unit-level artifacts")
    add_root(p)
    p.add_argument("--id")
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("contamination", help="foundational-contamination triage")
    add_root(p)
    p.add_argument("--id")
    p.add_argument("--family")
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("decisions", help="decision-loss case index")
    add_root(p)
    p.add_argument("--id")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("contradictions", help="contradiction / transfer-failure evidence")
    add_root(p)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("trajectory", help="chronological strength/evidence trajectory index")
    add_root(p)
    p.add_argument("--limit", type=int, default=30)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("resources", help="resource feasibility snapshot")
    add_root(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("implementations", help="find relevant implementation surfaces by ID or keyword")
    add_root(p)
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("capabilities", help="list existing support capabilities/tools")
    add_root(p)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("request-create", help="idempotently create a file-based scientific handoff request")
    add_root(p)
    p.add_argument("--request-id", required=True)
    p.add_argument("--question", required=True)
    p.add_argument("--operation", required=True)
    p.add_argument("--scope", required=True)
    p.add_argument("--acceptance", required=True)
    p.add_argument("--priority", default="normal")
    p.add_argument("--restrictions", default=None)
    p.add_argument("--expected-output", default=None)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("requests", help="list handoff requests")
    add_root(p)
    p.add_argument("--status")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("request-show", help="show a handoff request")
    add_root(p)
    p.add_argument("request_id")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("request-next", help="show/claim the next pending handoff request")
    add_root(p)
    p.add_argument("--priority", default=None)
    p.add_argument("--claim", action="store_true", help="mark the selected request running")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("request-update", help="record response/status for a handoff request")
    add_root(p)
    p.add_argument("request_id")
    p.add_argument("--status", choices=["pending", "running", "completed", "blocked", "failed"])
    p.add_argument("--result", default=None)
    p.add_argument("--uncertainty", default=None)
    p.add_argument("--verification", default=None)
    p.add_argument("--artifact", default=None)
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    support_dir = Path(args.support_dir).resolve() if getattr(args, "support_dir", None) else root / SUPPORT_REL

    if args.cmd == "build":
        meta = build_support(root, support_dir, include_resources=not args.skip_resources)
        print(json.dumps(meta, ensure_ascii=False, indent=2) if args.json else
              f"built support bundle: ids={meta['ids']} matrix={meta['matrix_rows']} power={meta['power_rows']} pairs={meta['transfer_pairs']} cards={meta['pivotal_cards']} data={meta['data_dir']}")
        return 0
    if args.cmd == "verify":
        rep = verify_support(root, support_dir)
        print(json.dumps(rep, ensure_ascii=False, indent=2) if args.json else
              f"verification {'OK' if rep['ok'] else 'FAILED'} errors={rep['errors']} warnings={rep['warnings']} checks={len(rep['checks'])}")
        return 0 if rep["ok"] else 1
    if args.cmd == "allowance-audit":
        audit = collect_allowance_audit(root, db_path=args.db, current_session=args.session)
        if args.write:
            mp, jp = write_allowance_report(root, support_dir, audit)
            if not args.json:
                print(f"wrote {rel_path(root, mp)} and {rel_path(root, jp)}")
        if args.json:
            print(json.dumps(audit, ensure_ascii=False, indent=2))
        elif not args.write:
            mp = None
            for sid, s in (audit.get("sessions") or {}).items():
                if isinstance(s, dict) and "session_v2_cumulative" in s:
                    c = s["session_v2_cumulative"]
                    print(f"{s.get('label')}: {s.get('title')} input={c['input_tokens']} cache={c['cache_read_tokens']} output={c['output_tokens']} reasoning={c['reasoning_tokens']} compactions={s.get('compaction_events_count')}")
            snap = audit.get("provider_allowance_snapshot") or {}
            if snap.get("allowance"):
                print("allowance:", json.dumps(snap["allowance"], ensure_ascii=False))
        return 0
    if args.cmd == "briefing":
        pth = support_dir / "CURRENT_BRIEFING.md"
        if not pth.is_file():
            print("briefing not built; run build", file=sys.stderr); return 2
        sys.stdout.write(pth.read_text(encoding="utf-8"))
        return 0
    meta, census, matrix = load_data(root, support_dir)
    if not meta and args.cmd not in ("request-create", "requests", "request-show", "request-update", "capabilities"):
        # Allow commands that do not require data? all others should request build.
        pass
    data_dir = support_dir / "data"
    if args.cmd == "census":
        rows = census
        if args.id:
            cid = canonical_id(args.id) or args.id
            rows = [r for r in rows if r.get("id") == cid]
        if args.type:
            rows = [r for r in rows if r.get("experiment_type") == args.type]
        rows = rows[: max(1, args.limit)]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2)); return 0
        for r in rows:
            print(f"{r['id']} {r.get('experiment_type')} artifacts={r.get('artifact_count')} usable={r.get('usable_evidence')} lanes={','.join(r.get('source_lanes') or [])}")
        return 0
    if args.cmd == "family":
        fam_doc = read_json(data_dir / "families.json")[0] or {}
        if not args.family:
            if args.json:
                print(json.dumps(fam_doc, ensure_ascii=False, indent=2)); return 0
            for f in fam_doc.get("families") or []:
                print(f"{f['family']}: n={f['n_ids']} numeric_mp={f['with_numeric_mp_effect']} outcomes={f.get('outcome_class_counts')}")
            return 0
        fam = next((f for f in fam_doc.get("families") or [] if f.get("family") == args.family), None)
        if not fam:
            print(json.dumps({"error": "family_not_found", "family": args.family}), file=sys.stderr); return 2
        rows = [matrix[k] for k in sorted(matrix, key=id_num_key) if matrix[k].get("research_family") == args.family]
        if args.json:
            print(json.dumps({"family": fam, "rows": rows[: max(1, args.limit)]}, ensure_ascii=False, indent=2)); return 0
        out = [f"## {fam['family']}\n{fam.get('description')}\n"]
        out.append(f"n={fam['n_ids']} numeric_mp={fam['with_numeric_mp_effect']} verdicts={fam.get('historical_verdict_counts')}\n")
        out.append("Representative IDs: " + ", ".join(fam.get("representative_ids") or []) + "\n")
        out.append("Caution: " + fam.get("caution", "") + "\n")
        for r in rows[: max(1, args.limit)]:
            out.append(f"- {r['id']} MP={r.get('match_point_effect')} CI={r.get('match_point_ci95')} verdict={r.get('historical_verdict')} class={r.get('retrospective_classification')} | {excerpt(r.get('hypothesis'), 180)}\n")
        bounded_print("".join(out), 12000)
        return 0
    if args.cmd == "card":
        cid = canonical_id(args.id) or args.id
        cards = []
        for line in (data_dir / "pivotal_cards.jsonl").read_text(encoding="utf-8", errors="replace").splitlines() if (data_dir / "pivotal_cards.jsonl").is_file() else []:
            if line.strip():
                try: cards.append(json.loads(line))
                except Exception: pass
        card = next((c for c in cards if c.get("id") == cid), None)
        if card is None and cid in matrix:
            pairs = []
            if (data_dir / "proxy_transfer.jsonl").is_file():
                for line in (data_dir / "proxy_transfer.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
                    if line.strip():
                        try: pairs.append(json.loads(line))
                        except Exception: pass
            card = build_card(cid, matrix[cid], matrix, pairs)
        if not card:
            print(json.dumps({"error": "card_not_found", "id": args.id}), file=sys.stderr); return 2
        if args.json:
            print(json.dumps(card, ensure_ascii=False, indent=2)); return 0
        bounded_print(format_card(card, args.max_chars), args.max_chars)
        return 0
    if args.cmd == "reconsider":
        cid = canonical_id(args.id) or args.id
        row = matrix.get(cid)
        if not row:
            print(json.dumps({"error": "id_not_in_matrix", "id": args.id}), file=sys.stderr); return 2
        pair_rows = []
        pth = data_dir / "proxy_transfer.jsonl"
        if pth.is_file():
            for line in pth.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip():
                    try:
                        pr = json.loads(line)
                        if pr.get("screen_id") == cid or pr.get("confirmation_id") == cid:
                            pair_rows.append({"screen_id": pr.get("screen_id"), "confirmation_id": pr.get("confirmation_id"),
                                              "confidence": pr.get("confidence"), "directional_agreement": pr.get("directional_agreement"),
                                              "screen_effect": (pr.get("screen") or {}).get("match_point_effect"),
                                              "confirmation_effect": (pr.get("confirmation") or {}).get("match_point_effect")})
                    except Exception:
                        pass
        default_recon = {
            "historical_closure_scope": "candidate_or_cohort_on_tested_conditions"
            if row.get("historical_verdict") in ("confirmation_failed", "screen_failed", "gate_failed_or_no_advance",
                                                 "invalid_or_infrastructure_stop", "inconclusive")
            else "not_a_failure_closure",
            "mechanism_exhausted": False,
            "requires_recorded_material_difference": True,
            "requires_fresh_independent_confirmation_for_strength": True,
            "reconsideration_allowed_with": [
                "different representation/information state/objective",
                "different evaluator/search architecture or training distribution",
                "different activation regime or complementary mechanism combination",
                "corrected foundational/integrity defect",
                "different computational allocation/approximation/optimization",
                "genuinely new evidence/held-out conditions",
            ],
            "note": "Historical result remains valid for the tested configuration/cohort; not automatic mechanism exhaustion. See docs/research/METHODOLOGY.md.",
        }
        recon_req = row.get("reconsideration") or default_recon
        reconsider = {
            "id": cid,
            "research_family": row.get("research_family"),
            "historical_verdict": row.get("historical_verdict"),
            "historical_outcome": row.get("historical_outcome"),
            "retrospective_classification": row.get("retrospective_classification"),
            "historical_closure_scope": recon_req.get("historical_closure_scope"),
            "mechanism_exhausted": False,
            "tested_configuration": {"baseline": row.get("baseline"), "candidate_configuration": row.get("candidate_configuration"),
                                     "config": row.get("sample_size"), "source_revision": row.get("source_revision"),
                                     "opponent": row.get("opponent"), "rules_lexicon": row.get("rules_lexicon")},
            "observed_effect": {"match_point_effect": row.get("match_point_effect"), "match_point_ci95": row.get("match_point_ci95"),
                                "spread_effect": row.get("spread_effect"), "spread_ci95": row.get("spread_ci95")},
            "reconsideration_requirements": recon_req,
            "related_transfer_pairs": pair_rows,
            "evidence_refs": row.get("evidence_refs", [])[:10],
            "next_steps": [
                "Preserve this historical result as valid evidence for the tested configuration/cohort.",
                "Record a material difference (representation/objective/evaluator/activation/foundation fix/complement/cost approximation) before new work; do not merely retune the same configuration on the same cohort.",
                "Use exploration/mechanism-development lightweight records for new probes; if promising, prospectively preregister a new confirmation with fresh independent seeds and full safeguards.",
                "Retrieve stage-aware guidance: docs/research/METHODOLOGY.md.",
            ],
        }
        if args.json:
            print(json.dumps(reconsider, ensure_ascii=False, indent=2)); return 0
        lines = [f"## Reconsideration brief: {cid} ({row.get('research_family')})\n",
                 f"- Historical verdict: **{row.get('historical_verdict')}**; retrospective: `{row.get('retrospective_classification')}`\n",
                 f"- Scope: `{reconsider['historical_closure_scope']}` — not mechanism exhaustion.\n",
                 f"- Recorded outcome: {row.get('historical_outcome')}\n",
                 f"- Tested configuration: candidate={excerpt(row.get('candidate_configuration'), 300)}; revision={row.get('source_revision')}\n",
                 f"- Observed effect: MP={row.get('match_point_effect')} CI={row.get('match_point_ci95')}; spread={row.get('spread_effect')} CI={row.get('spread_ci95')}\n",
                 "- Material-difference options for new exploration/development:\n"]
        for opt in reconsider["reconsideration_requirements"].get("reconsideration_allowed_with", []):
            lines.append(f"  - {opt}\n")
        if pair_rows:
            lines.append("- Related transfer comparisons: " + "; ".join(f"{p['screen_id']}->{p['confirmation_id']} ({p['confidence']})" for p in pair_rows) + "\n")
        lines.append("- Guardrails: preserve historical evidence; no strength/promotion claim from exploratory or development data; fresh independent confirmation required; see `docs/research/METHODOLOGY.md`.\n")
        lines.append("- Evidence refs: " + ", ".join(reconsider["evidence_refs"][:6]) + "\n")
        bounded_print("".join(lines), args.max_chars)
        return 0
    if args.cmd == "artifact":
        cid = canonical_id(args.id) or args.id
        crow = next((r for r in census if r.get("id") == cid), None)
        if not crow:
            print(json.dumps({"error": "id_not_in_census", "id": args.id}), file=sys.stderr); return 2
        paths: list[str] = []
        for role, plist in (crow.get("key_artifacts") or {}).items():
            if args.role and role != args.role:
                continue
            paths.extend(plist)
        # Include non-key files if role requested and not in key list? census key_artifacts covers primary/audit/panel.
        if args.list or not paths:
            print(json.dumps({"id": cid, "artifacts": paths, "note": "bounded key artifact index; full originals remain in vault"}, ensure_ascii=False, indent=2))
            return 0
        path = paths[0]
        fp = root / path
        if not fp.is_file():
            print(json.dumps({"error": "artifact_missing", "path": path}), file=sys.stderr); return 2
        text = read_text(fp, max(2500, args.excerpt * 4)) or ""
        excerpt_text = text[: args.excerpt]
        out = {"id": cid, "path": path, "size_bytes": fp.stat().st_size, "truncated": len(text) > len(excerpt_text),
               "content": excerpt_text}
        if args.json:
            print(json.dumps(out, ensure_ascii=False, indent=2)); return 0
        print(f"# {path} ({out['size_bytes']} bytes{' truncated' if out['truncated'] else ''})\n")
        sys.stdout.write(excerpt_text); sys.stdout.write("\n")
        return 0
    if args.cmd == "transfer":
        pages = data_dir / "proxy_transfer.jsonl"
        rows = []
        if pages.is_file():
            for line in pages.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip():
                    try: rows.append(json.loads(line))
                    except Exception: pass
        if args.id:
            cid = canonical_id(args.id) or args.id
            rows = [r for r in rows if r.get("screen_id") == cid or r.get("confirmation_id") == cid]
        rows = rows[: max(1, args.limit)]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2)); return 0
        summary = read_json(data_dir / "proxy_transfer_summary.json")[0] or {}
        print(f"Proxy-transfer pairs (showing {len(rows)}; summary n={summary.get('n_pairs')} numeric={summary.get('numeric_both_pairs')} sign_agree={summary.get('directional_agreement_n')}/{summary.get('numeric_both_pairs')})")
        for r in rows:
            s, c = r.get("screen") or {}, r.get("confirmation") or {}
            print(f"- {r['screen_id']} -> {r['confirmation_id']} [{r.get('confidence')}] screen MP={s.get('match_point_effect')} CI={s.get('match_point_ci95')} | confirmation MP={c.get('match_point_effect')} CI={c.get('match_point_ci95')} | agree={r.get('directional_agreement')} | {r.get('basis')}")
        print("Caution: " + " ".join(summary.get("cautions") or []))
        return 0
    if args.cmd == "power":
        rows = []
        pth = data_dir / "statistical_power.jsonl"
        if pth.is_file():
            for line in pth.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip():
                    try: rows.append(json.loads(line))
                    except Exception: pass
        if args.id:
            cid = canonical_id(args.id) or args.id
            rows = [r for r in rows if r.get("id") == cid]
        rows = rows[: max(1, args.limit)]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2)); return 0
        for r in rows:
            if not r.get("available"):
                print(f"- {r['id']} {r.get('metric')}: unavailable ({r.get('reason')})")
                continue
            print(f"- {r['id']} {r.get('metric')} n={r['n']} mean={r.get('mean'):.6g} SD={r.get('sd'):.6g} SE={r.get('se'):.6g} MDE80≈{r.get('mde80_normal_approx'):.6g} CI(normal)={r.get('ci95_normal_approx')} source={r.get('source')}")
            print(f"  required n (approx, observed SD) for effects 0.02/0.03/0.05: {r.get('n_required_80pct_approx')}")
        return 0
    if args.cmd == "contamination":
        doc = read_json(data_dir / "foundation_contamination.json")[0] or {}
        if args.id:
            cid = canonical_id(args.id) or args.id
            row = matrix.get(cid) or {}
            out = {"id": cid, "foundation_status": row.get("foundation_status"), "basis": row.get("foundation_basis"),
                   "overlap_items": row.get("foundation_surface_overlap_items"),
                   "known_explicit_restriction_history": next((x for x in doc.get("known_explicit_restriction_history") or [] if x.get("id") == cid), None),
                   "cautions": doc.get("cautions")}
            print(json.dumps(out, ensure_ascii=False, indent=2) if args.json else
                  f"{cid}: {out['foundation_status']} — {out['basis']}; overlap={out['overlap_items']}\n" + " ".join(doc.get("cautions") or []))
            return 0
        if args.family:
            fam_ids = [r["id"] for r in matrix.values() if r.get("research_family") == args.family]
            out = {"family": args.family, "ids": sorted(fam_ids, key=id_num_key)[: max(1, args.limit)], "items": doc.get("items"), "cautions": doc.get("cautions")}
            print(json.dumps(out, ensure_ascii=False, indent=2) if args.json else
                  f"{args.family}: ids={out['ids']}\n" + " ".join(doc.get("cautions") or []))
            return 0
        if args.json:
            print(json.dumps(doc, ensure_ascii=False, indent=2)); return 0
        print(f"Foundation contamination triage: items={len(doc.get('items') or [])}; matrix_status={doc.get('matrix_status_counts')}")
        print("Known explicit restriction-history IDs: " + ", ".join(x['id'] for x in doc.get('known_explicit_restriction_history') or []))
        for c in doc.get("cautions") or []: print("- " + c)
        return 0
    if args.cmd == "decisions":
        doc = read_json(data_dir / "decision_loss_cases.json")[0] or {}
        rows = doc.get("cases") or []
        if args.id:
            cid = canonical_id(args.id) or args.id
            rows = [r for r in rows if r.get("id") == cid or cid in str(r.get("id"))]
        rows = rows[: max(1, args.limit)]
        if args.json:
            print(json.dumps({"cases": rows, "cautions": doc.get("cautions"), "recommended_entrypoints": doc.get("recommended_entrypoints")}, ensure_ascii=False, indent=2)); return 0
        print(f"Decision-loss / postmortem case index (showing {len(rows)}/{len(doc.get('cases') or [])})")
        for r in rows:
            dig = r.get("summary_digest") or {}
            extra = ""
            for k in ("games", "turns_total", "wdl", "spread_a_mean", "status"):
                if k in dig:
                    extra += f" {k}={json.dumps(dig[k], ensure_ascii=False)}"
            print(f"- {r.get('id')} {r.get('path')} ({r.get('type')}){extra}")
        for c in doc.get("cautions") or []: print("- " + c)
        return 0
    if args.cmd == "contradictions":
        rows = []
        pth = data_dir / "proxy_transfer.jsonl"
        if pth.is_file():
            for line in pth.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip():
                    try: r = json.loads(line)
                    except Exception: continue
                    if r.get("directional_agreement") is False or r.get("confirmation", {}).get("confirmation_outcome") == "failed_recorded":
                        rows.append(r)
        rows = rows[: max(1, args.limit)]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2)); return 0
        print(f"Contradictory / non-replicating transfer cases (showing {len(rows)})")
        for r in rows:
            s, c = r.get("screen") or {}, r.get("confirmation") or {}
            print(f"- {r['screen_id']} -> {r['confirmation_id']} [{r.get('confidence')}] screen={s.get('match_point_effect')} confirm={c.get('match_point_effect')} family={r.get('research_family')} refs={c.get('evidence_refs', [])[:2]}")
        return 0
    if args.cmd == "trajectory":
        doc = read_json(data_dir / "trajectory.json")[0] or {}
        events = (doc.get("events") or [])[: max(1, args.limit)]
        if args.json:
            print(json.dumps({"events": events, "cautions": doc.get("cautions")}, ensure_ascii=False, indent=2)); return 0
        for c in doc.get("cautions") or []: print("- " + c)
        for e in events:
            if e.get("type") == "production_identity_snapshot":
                print(f"- {e.get('type')}: {e.get('id')} [{e.get('role')}] status={e.get('status')} {excerpt(e.get('description'), 160)}")
            else:
                print(f"- {e.get('type')}: {e.get('id')} {e.get('historical_verdict') or e.get('completion_claimed')} MP={e.get('match_point_effect')} {excerpt(e.get('outcome_excerpt') or e.get('summary'), 160)}")
        return 0
    if args.cmd == "resources":
        doc = read_json(data_dir / "resources.json")[0] or {}
        if args.json:
            print(json.dumps(doc, ensure_ascii=False, indent=2)); return 0
        print(f"Resources snapshot ({doc.get('generated_at')}):")
        for k in ("cpu_count_logical", "python", "platform", "disk", "gpu", "installed_optional_modules", "training_artifacts", "constraints", "feasibility_notes"):
            if k in doc: print(f"- {k}: {json.dumps(doc[k], ensure_ascii=False)}")
        return 0
    if args.cmd == "implementations":
        q = args.query
        cid = canonical_id(q)
        hits = []
        # Search source filenames and key artifact refs; return paths only.
        for base in (root / "mitsake" / "scripts", root / "mitsake" / "scrabble_engine", root / "docs" / "research" / "tools"):
            if not base.is_dir(): continue
            for p in sorted(base.glob("*.py")):
                if (cid and (cid.lower() in p.name.lower() or cid.lower().replace("m", "m") in p.name.lower())) or (q.lower() in p.name.lower()):
                    hits.append(rel_path(root, p))
        for eid, r in matrix.items():
            if (cid and eid == cid) or q.lower() in (str(r.get("mechanism") or "") + " " + str(r.get("hypothesis") or "") + " " + str(r.get("research_family") or "")).lower():
                for ref in r.get("evidence_refs") or []:
                    if ref.endswith(".py") and ref not in hits:
                        hits.append(ref)
        hits = hits[: max(1, args.limit)]
        if args.json:
            print(json.dumps({"query": q, "matches": hits}, ensure_ascii=False, indent=2)); return 0
        for h in hits: print(h)
        if not hits: print("no matching script/implementation path found in indexed filenames/references")
        return 0
    if args.cmd == "capabilities":
        caps = {
            "existing_tools": [
                "docs/research/SUPPORT_MANIFEST.md (intent -> validated support invocation; verify with harness_support.py verify)",
                "docs/research/METHODOLOGY.md (stage-aware research methodology and anti-bypass contract)",
                "docs/research/tools/harness_support.py (brief/capabilities/snapshot/capture/seed lifecycle/changes/artifacts/agent-usage)",
                "docs/research/tools/code_nav.py (branch/rev-aware symbol index, refs, context, changed-symbol map)",
                "docs/research/tools/orchestrate.py (Astra->DeepSeek orchestration; incremental events/wait)",
                "docs/research/tools/research_evidence.py (FTS search/related/closed/ledger/status; stage-aware reconsideration fields)",
                "docs/research/tools/position_lab.py (hidden-info-safe public position corpus)",
                "docs/research/tools/scientific_support.py (this evidence-support bundle and retrieval)",
                "docs/research/tools/humanities_reasoning.py (ACH/case-precedent/argument validation)",
                "docs/research/discovery/tools/discovery_tools.py (triggers, transfer-search, exact Bayes/EV/CVaR/EVSI)",
                "docs/research/context_dashboard.py (local token/cache/allowance telemetry; read-only without --record)",
                "observability/server.py (read-only localhost dashboard)",
                "docs/research/foundation/remediation_gate.py (foundation consistency gate)",
                "docs/research/foundation/foundation_guard.py (identity/admission/restrictions checks)",
                "docs/research/reliability/reliability_gate.py (stage-aware verification record/matrix checks)",
            ],
            "generated_support_data": sorted(rel_path(root, p) for p in (data_dir.glob("*")) if p.is_file()),
            "handoff_dir": rel_path(root, handoff_dir(root)),
            "disclosure_levels": {
                "0": "briefing — CURRENT_BRIEFING.md (~1.5-3k tokens target)",
                "1": "family <name> — concise family summary + bounded rows",
                "2": "card <ID> — compact evidence card (~200-500 tokens; --json for structured)",
                "3": "artifact <ID> --role ... --excerpt N — bounded original evidence excerpt",
                "4": "original full file under ai-vault-scrabble/AI_Vault/experiments or docs/research",
            },
            "no_network_or_llm": True,
        }
        print(json.dumps(caps, ensure_ascii=False, indent=2) if args.json else
              "Support capabilities:\n- " + "\n- ".join(caps["existing_tools"]) + "\nHandoff dir: " + caps["handoff_dir"])
        return 0
    if args.cmd == "request-create":
        spec = {
            "request_id": args.request_id, "scientific_question": args.question,
            "required_operation": args.operation, "scope": args.scope,
            "acceptance_criteria": args.acceptance, "priority": args.priority,
            "resource_restrictions": args.restrictions, "expected_output": args.expected_output,
        }
        try:
            res = create_request(root, spec)
        except ValueError as exc:
            print(json.dumps({"error": str(exc)}), file=sys.stderr); return 2
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else
              f"{'created' if res['created'] else 'existing'} {res['request']['request_id']} status={res['request']['status']} path={res['path']}")
        return 0
    if args.cmd == "requests":
        req_dir = handoff_dir(root)
        rows = []
        if req_dir.is_dir():
            for p in sorted(req_dir.glob("*.json")):
                try:
                    obj = json.loads(p.read_text(encoding="utf-8", errors="replace"))
                    if isinstance(obj, dict): rows.append(obj)
                except Exception: pass
        if args.status: rows = [r for r in rows if r.get("status") == args.status]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2)); return 0
        for r in rows:
            print(f"{r.get('request_id')} [{r.get('status')}] priority={r.get('priority')} {excerpt(r.get('scientific_question'), 140)}")
        if not rows: print("no handoff requests")
        return 0
    if args.cmd == "request-next":
        req_dir = handoff_dir(root)
        obj = next_request(root, priority=args.priority, claim=args.claim)
        if obj is None:
            print(json.dumps({"ok": True, "request": None}) if args.json else "no pending handoff requests")
            return 0
        if args.json:
            print(json.dumps(obj, ensure_ascii=False, indent=2))
        else:
            print(f"{obj.get('request_id')} [{obj.get('status')}] priority={obj.get('priority')}\n{obj.get('scientific_question')}\noperation={obj.get('required_operation')}\nscope={obj.get('scope')}\nacceptance={obj.get('acceptance_criteria')}")
        return 0
    if args.cmd == "request-show":
        pth = handoff_dir(root) / f"{re.sub(r'[^A-Za-z0-9_.-]+', '-', args.request_id)}.json"
        if not pth.is_file():
            print(json.dumps({"error": "request_not_found"}), file=sys.stderr); return 2
        obj = json.loads(pth.read_text(encoding="utf-8", errors="replace"))
        print(json.dumps(obj, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "request-update":
        upd = {"status": args.status, "result_summary": args.result, "uncertainty": args.uncertainty,
               "verification_status": args.verification, "artifact_location": args.artifact}
        try:
            obj = update_request(root, args.request_id, upd)
        except Exception as exc:
            print(json.dumps({"error": str(exc)}), file=sys.stderr); return 2
        print(json.dumps(obj, ensure_ascii=False, indent=2) if args.json else f"updated {obj['request_id']} status={obj.get('status')} updated_at={obj.get('updated_at')}")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
