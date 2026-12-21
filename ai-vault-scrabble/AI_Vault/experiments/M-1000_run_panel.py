#!/usr/bin/env python3
"""M-1000 outcome-blind paired Macondo panel runner (phase 2 external screen only).

Stdlib only. One script: preflight (--validate-only), paired invoke (--invoke),
optional internal --arm-worker entry for subprocess arms.

Does not import mitsake/benchmarks modules; hashes and gates are frozen in
M-1000_phase2_source_freeze.json and the preregistration.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_PATH = Path(__file__).resolve()
REPO_ROOT = SCRIPT_PATH.parents[3]

# Prospective route docs may name the official block before reservation/invoke.
COLLISION_DOC_ALLOWLIST = frozenset(
    {
        SCRIPT_PATH.resolve(),
        (REPO_ROOT / "TASK.md").resolve(),
        (REPO_ROOT / "RESEARCH_LOG.md").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "AGENT_CURRENT.md").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "EXPERIMENT_REGISTRY.md").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-1000_depth2_inner_score_exch_macondo_preregistration.md").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-1000_phase2_source_freeze.json").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-998_profile.json").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-998_profile.md").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-998_phase2_integrity_stop.md").resolve(),
        (REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-999_phase2_integrity_stop.md").resolve(),
    }
)
EXP_DIR = SCRIPT_PATH.parent
FREEZE_PATH = EXP_DIR / "M-1000_phase2_source_freeze.json"
PREREG_PATH = EXP_DIR / "M-1000_depth2_inner_score_exch_macondo_preregistration.md"
SEED_REGISTRY = REPO_ROOT / "docs" / "plan" / "benchmark-seeds.md"

EXPERIMENT_ID = "M-1000"
REQUIRED_HEAD = "cf6cd80f7ba9545256b1a399a4bfde6c51121958"
BASE_SEED = 20301295
CLUSTER_COUNT = 100
LAST_SEED = BASE_SEED + CLUSTER_COUNT - 1
GAMES_PER_ARM = 200

RESERVED_STATUS = "RESERVED_NOT_INVOKED"
INVOKED_STATUS = "INVOKED_RETIRED"
CONSUMED_STATUS = "CONSUMED"
LIFECYCLE_MARKER = "Root AGENTS.md harness seed lifecycle"

T_CRITICAL_DF99_TWO_SIDED_975 = 1.9842169515864172
T_CRITICAL_DF99_ONE_SIDED_95 = 1.6603911560169906
DF_CLUSTERS = CLUSTER_COUNT - 1

PINNED_OPPONENT_VERSION = (
    "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT"
)
SPREAD_GATE_MEAN = 8.0

_SEED_KEYS = frozenset(
    {
        "base_seed",
        "seed",
        "games_seed",
        "game_seeds",
        "cluster_seeds",
        "seeds",
        "invoked_seeds",
    }
)
_SEED_TOKEN_RE = re.compile(r"\d{7,}")
_SEED_RANGE_RE = re.compile(r"(\d{7,})\s*[-–—]\s*(\d{7,})")
_POWERSHELL_LITERAL_NEWLINE_TRAILER = "\\n"
_PROGRESS_RE = re.compile(rb"^game (\d+)/(\d+) seed=(\d+)\b")

SEARCH_DIAG_KEYS = (
    "search_decisions",
    "depth2_cap_hits",
    "depth2_cap_hit_fraction",
    "depth2_trials_full",
    "depth2_trials_fallback_depth1",
    "depth2_bingo_extension_trials",
    "movegen_deadline_interruptions",
    "decision_deadline_overrun_ms_total",
    "decision_deadline_overrun_count",
    "decision_deadline_overrun_gt100ms_count",
    "decision_deadline_overrun_ms_max",
    "depth2_decision_budget_records",
    "root_playout_trials",
    "search_rollout_elapsed_ms",
    "mean_search_ms_per_decision",
    "root_gen_seconds_total",
    "root_gen_seconds_by_decision",
    "root_movegen_ms_by_decision",
    "native_search_call_ms_by_decision",
    "full_decision_wall_ms_by_decision",
    "root_movegen_ms_total",
    "root_movegen_ms_per_decision",
    "native_search_call_ms_total",
    "native_search_call_ms_per_decision",
    "full_decision_wall_ms_total",
    "full_decision_wall_ms_per_decision",
    "native_post_root_ms_total",
    "native_post_root_ms_per_decision",
    "python_and_outer_ms_total",
    "python_and_outer_ms_per_decision",
    "exact_endgame_solves",
    "exact_endgame_nodes",
    "exact_endgame_seconds",
    "macondo_bestplay_wall_ms_total",
    "macondo_bestplay_wall_ms_by_decision",
    "macondo_bestplay_context_errors",
    "macondo_process_cpu_seconds",
    "macondo_helper_wall_seconds_total",
    "macondo_helper_call_count",
    "macondo_helper_timed_out",
    "macondo_helper_cpu_limit_fired",
    "mitsake_process_cpu_seconds",
)

M1000_PACKAGE_FIELDS: dict[str, Any] = {
    "candidates": 12,
    "trials": 8,
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 10000.0,
    "search_candidate_pool": "equity_score_union",
    "search_reply_eval": "max_score",
    "search_rollout_utility": "legacy",
    "search_total_decision_deadline_ms": 10000.0,
    "search_exact_endgame_tile_threshold": 6,
    "search_opponent_rack_model": "uniform",
    "search_depth2_objective": "spread",
    "search_depth2_transition": "legacy",
    "search_depth2_rack_sampling": "uniform",
    "search_clock_policy": "flat",
    "search_depth2_allocator": "uniform",
    "search_reject_score_sacrifice_override": True,
    "search_parallel_rollouts": False,
    "search_cached_equity_rank_keys": True,
    "search_exact_endgame_keep_completed_action": False,
    "search_exact_endgame_root_order": 0,
    "search_native_warmup_ms": None,
    "search_cooperative_movegen_deadline": False,
    "search_decision_deadline_reserve_ms": 0.0,
    "opponent_bot": "macondo-elite",
    "macondo_bot_code": "SIMMING_BOT",
    "lexicon": "nwl23",
    "seat_swap_pairs": True,
    "preserve_agent_racks": False,
    "bench_external": True,
    "protocol": "macondo ToCGP(formatForBot); docs/plan/bench-external-protocol.md",
}

_KNOWN_BINARY_SUFFIXES = frozenset(
    {
        ".exe",
        ".dll",
        ".pyd",
        ".so",
        ".dylib",
        ".a",
        ".lib",
        ".o",
        ".obj",
        ".rlib",
        ".rmeta",
        ".zip",
        ".7z",
        ".gz",
        ".bz2",
        ".xz",
        ".tar",
        ".jar",
        ".whl",
        ".pyc",
        ".pyo",
        ".class",
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".webp",
        ".ico",
        ".bmp",
        ".tif",
        ".tiff",
        ".pdf",
        ".kwg",
        ".klv2",
        ".kg",
        ".mp3",
        ".mp4",
        ".wav",
        ".avi",
        ".mkv",
        ".mov",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".eot",
        ".bin",
        ".dat",
        ".db",
        ".sqlite",
        ".sqlite3",
        ".npy",
        ".npz",
        ".pt",
        ".pth",
        ".onnx",
        ".safetensors",
        ".wasm",
        ".node",
    }
)
_BINARY_PROBE_BYTES = 64 * 1024

ARM_DIFF_KEYS = frozenset(
    {
        "experiment_id",
        "search_depth2_inner_eval",
        "games_detail",
        "truncated_games",
        "wins",
        "losses",
        "draws",
        "score_rate",
        "score_rate_se",
        "score_rate_ci95",
        "mean_spread",
        "spread_se",
        "spread_ci95",
        "total_wall_seconds",
        "search_diagnostics",
        "search_native_warmup_ms",
        "m962_provenance",
        "git_revision",
    }
)


class PreflightError(RuntimeError):
    """Validate-only or pre-invoke refusal."""


class IntegrityError(RuntimeError):
    """Post-arm structural integrity failure (fail closed)."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def atomic_write_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def atomic_write_json(path: Path, payload: Mapping[str, Any]) -> None:
    text = json.dumps(payload, indent=2) + "\n"
    atomic_write_bytes(path, text.encode("utf-8"))


def atomic_write_text(path: Path, text: str) -> None:
    atomic_write_bytes(path, text.encode("utf-8"))


def load_freeze() -> dict[str, Any]:
    if not FREEZE_PATH.is_file():
        raise PreflightError(f"missing freeze JSON: {FREEZE_PATH}")
    payload = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise PreflightError("freeze JSON is not an object")
    return payload


def artifact_paths() -> dict[str, Path]:
    return {
        "baseline_results": EXP_DIR / "M-1000_baseline_results.json",
        "candidate_results": EXP_DIR / "M-1000_candidate_results.json",
        "baseline_trace": EXP_DIR / "M-1000_baseline_helper_trace.jsonl",
        "candidate_trace": EXP_DIR / "M-1000_candidate_helper_trace.jsonl",
        "baseline_stdout": EXP_DIR / "M-1000_baseline_panel_stdout.log",
        "baseline_stderr": EXP_DIR / "M-1000_baseline_panel_stderr.log",
        "candidate_stdout": EXP_DIR / "M-1000_candidate_panel_stdout.log",
        "candidate_stderr": EXP_DIR / "M-1000_candidate_panel_stderr.log",
        "process_status": EXP_DIR / "M-1000_process_status.json",
        "integrity_audit": EXP_DIR / "M-1000_integrity_audit.json",
        "analysis_json": EXP_DIR / "M-1000_analysis.json",
        "analysis_md": EXP_DIR / "M-1000_analysis.md",
    }


def seed_cluster_set() -> set[int]:
    return set(range(BASE_SEED, LAST_SEED + 1))


def panel_game_seeds_for_seat_swap(base_seed: int, games: int) -> list[int]:
    return [base_seed + index // 2 for index in range(games)]


def read_registry_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return raw.decode("utf-8")


def parse_lifecycle_rows(text: str) -> list[dict[str, Any]]:
    idx = text.find(LIFECYCLE_MARKER)
    if idx < 0:
        return []
    rest = text[idx:]
    nxt = re.search(r"\n## ", rest[1:])
    section = rest if nxt is None else rest[: nxt.start() + 1]
    rows: list[dict[str, Any]] = []
    for line in section.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in stripped.strip("|").split("|")]
        if len(cells) < 4 or not cells[0].isdigit() or not cells[1].isdigit() or not cells[2].isdigit():
            continue
        rows.append(
            {
                "base_seed": int(cells[0]),
                "games": int(cells[1]),
                "last_seed": int(cells[2]),
                "status": cells[3].strip().upper(),
                "notes": cells[4] if len(cells) > 4 else "",
                "line": line,
            }
        )
    return rows


def _lifecycle_section_span(text: str) -> tuple[int, int] | None:
    idx = text.find(LIFECYCLE_MARKER)
    if idx < 0:
        return None
    rest = text[idx:]
    nxt = re.search(r"\n## ", rest[1:])
    end = len(text) if nxt is None else idx + nxt.start() + 1
    return idx, end


def _exact_lifecycle_row_line(line: str) -> bool:
    body = line.rstrip("\r\n").strip()
    if not body.startswith("|"):
        return False
    cells = [cell.strip().strip("`") for cell in body.strip("|").split("|")]
    return (
        len(cells) >= 4
        and cells[0].isdigit()
        and cells[1].isdigit()
        and cells[2].isdigit()
        and int(cells[0]) == BASE_SEED
        and int(cells[1]) == CLUSTER_COUNT
        and int(cells[2]) == LAST_SEED
    )


def registry_text_outside_exact_row(text: str) -> str:
    span = _lifecycle_section_span(text)
    if span is None:
        return text
    start, end = span
    kept: list[str] = []
    for line in text[start:end].splitlines(keepends=True):
        if _exact_lifecycle_row_line(line):
            continue
        kept.append(line)
    return text[:start] + "".join(kept) + text[end:]


def mark_lifecycle_row_status(*, from_status: str, to_status: str) -> None:
    text = read_registry_text(SEED_REGISTRY)
    span = _lifecycle_section_span(text)
    if span is None:
        raise PreflightError(f"seed lifecycle table missing in {SEED_REGISTRY}")
    start, end = span
    section = text[start:end]
    replaced = False
    out_lines: list[str] = []
    for line in section.splitlines(keepends=True):
        body = line
        newline = ""
        if body.endswith("\r\n"):
            newline = "\r\n"
            body = body[:-2]
        elif body.endswith("\n"):
            newline = "\n"
            body = body[:-1]
        stripped = body.strip()
        if stripped.startswith("|"):
            cells = [cell.strip().strip("`") for cell in stripped.strip("|").split("|")]
            if (
                len(cells) >= 4
                and cells[0].isdigit()
                and cells[1].isdigit()
                and cells[2].isdigit()
                and int(cells[0]) == BASE_SEED
                and int(cells[1]) == CLUSTER_COUNT
                and int(cells[2]) == LAST_SEED
            ):
                current = cells[3].strip().upper()
                if current != from_status:
                    raise PreflightError(
                        f"seed block status {current} is not {from_status}; refusing transition to {to_status}"
                    )
                notes = cells[4] if len(cells) > 4 else ""
                out_lines.append(
                    f"| {BASE_SEED} | {CLUSTER_COUNT} | {LAST_SEED} | {to_status} | {notes} |{newline}"
                )
                replaced = True
                continue
        out_lines.append(line)
    if not replaced:
        raise PreflightError(
            f"exact lifecycle row base_seed={BASE_SEED} games={CLUSTER_COUNT} not found in {SEED_REGISTRY}"
        )
    new_text = text[:start] + "".join(out_lines) + text[end:]
    temporary = SEED_REGISTRY.with_name(SEED_REGISTRY.name + ".lifecycle.tmp")
    temporary.write_bytes(new_text.encode("utf-8"))
    os.replace(temporary, SEED_REGISTRY)


def _interval_overlaps_seeds(lo: int, hi: int, seeds: set[int]) -> bool:
    if lo > hi:
        lo, hi = hi, lo
    return any(lo <= seed <= hi for seed in seeds)


def _text_overlaps_seeds(text: str, seeds: set[int]) -> bool:
    for match in _SEED_RANGE_RE.finditer(text):
        if _interval_overlaps_seeds(int(match.group(1)), int(match.group(2)), seeds):
            return True
    return any(int(token.group(0)) in seeds for token in _SEED_TOKEN_RE.finditer(text))


def _is_seed_field(key: object) -> bool:
    name = str(key).lower()
    return name in _SEED_KEYS or "seed" in name


def _value_has_seed(value: object, seeds: set[int]) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value in seeds
    if isinstance(value, str):
        return _text_overlaps_seeds(value, seeds)
    if isinstance(value, dict):
        nested = value.get("game_seeds") or value.get("cluster_seeds") or value.get("base_seed")
        if nested is not None and _value_has_seed(nested, seeds):
            return True
        for key, inner in value.items():
            if _is_seed_field(key) and _value_has_seed(inner, seeds):
                return True
        return False
    if isinstance(value, list):
        if (
            len(value) == 2
            and all(isinstance(item, int) and not isinstance(item, bool) for item in value)
            and _interval_overlaps_seeds(value[0], value[1], seeds)
        ):
            return True
        return any(_value_has_seed(item, seeds) for item in value)
    return False


def payload_uses_seeds(payload: object, seeds: set[int]) -> bool:
    if isinstance(payload, dict):
        for key, value in payload.items():
            if _is_seed_field(key) and _value_has_seed(value, seeds):
                return True
            if payload_uses_seeds(value, seeds):
                return True
        return False
    if isinstance(payload, list):
        return any(payload_uses_seeds(item, seeds) for item in payload)
    if isinstance(payload, str):
        return _text_overlaps_seeds(payload, seeds)
    return False


def decode_experiment_json_bytes(raw: bytes) -> str:
    if raw.startswith((b"\x00\x00\xfe\xff", b"\xff\xfe\x00\x00")):
        return raw.decode("utf-32")
    if raw.startswith((b"\xfe\xff", b"\xff\xfe")):
        return raw.decode("utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8")
    return raw.decode("utf-8")


def parse_experiment_json_text(text: str) -> object:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        idx = json.decoder.WHITESPACE.match(text, 0).end()
        payload, end = json.JSONDecoder().raw_decode(text, idx)
        if text[end:] == _POWERSHELL_LITERAL_NEWLINE_TRAILER:
            return payload
        raise


_M1000_PROSPECTIVE_PLANNED_BLOCK = f"{BASE_SEED}-{LAST_SEED}"


def _strip_m1000_prospective_official_seed_block_planned(payload: object) -> object:
    """Remove only the preregistered prospective planned-block string for collision scan."""
    if not isinstance(payload, dict):
        return payload
    prospective = payload.get("prospective_external_panel")
    if not isinstance(prospective, dict):
        return payload
    if prospective.get("official_seed_block_planned") != _M1000_PROSPECTIVE_PLANNED_BLOCK:
        return payload
    stripped_prospective = dict(prospective)
    stripped_prospective.pop("official_seed_block_planned", None)
    stripped = dict(payload)
    stripped["prospective_external_panel"] = stripped_prospective
    return stripped


def _verified_m1000_phase2_freeze_json_path(
    path: Path,
    *,
    freeze: Mapping[str, Any],
    artifact_errors: Sequence[str],
    freeze_sha256: str,
) -> bool:
    if artifact_errors:
        return False
    try:
        if path.resolve() != FREEZE_PATH.resolve():
            return False
    except OSError:
        return False
    if sha256_file(path) != freeze_sha256:
        return False
    if freeze.get("experiment_id") != EXPERIMENT_ID:
        return False
    prospective = freeze.get("prospective_external_panel")
    if not isinstance(prospective, dict):
        return False
    return prospective.get("official_seed_block_planned") == _M1000_PROSPECTIVE_PLANNED_BLOCK


def scan_experiment_json_collisions(
    seeds: set[int],
    *,
    freeze: Mapping[str, Any] | None = None,
    artifact_errors: Sequence[str] | None = None,
    freeze_sha256: str | None = None,
) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "json_files_listed": 0,
        "zero_byte_skipped": 0,
        "parse_failures": [],
        "hits": [],
        "m1000_freeze_planned_field_exempt": False,
    }
    if not EXP_DIR.is_dir():
        return summary
    artifact_errs = list(artifact_errors or ())
    freeze_payload = freeze if isinstance(freeze, Mapping) else {}
    for path in sorted(EXP_DIR.rglob("*.json")):
        if not path.is_file():
            continue
        summary["json_files_listed"] += 1
        try:
            raw = path.read_bytes()
        except OSError as exc:
            summary["parse_failures"].append({"path": str(path), "error": str(exc)})
            continue
        if len(raw) == 0:
            summary["zero_byte_skipped"] += 1
            continue
        try:
            payload = parse_experiment_json_text(decode_experiment_json_bytes(raw))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            summary["parse_failures"].append({"path": str(path), "error": str(exc)})
            continue
        collision_payload = payload
        if freeze_sha256 and _verified_m1000_phase2_freeze_json_path(
            path,
            freeze=freeze_payload,
            artifact_errors=artifact_errs,
            freeze_sha256=freeze_sha256,
        ):
            summary["m1000_freeze_planned_field_exempt"] = True
            collision_payload = _strip_m1000_prospective_official_seed_block_planned(payload)
        if payload_uses_seeds(collision_payload, seeds):
            summary["hits"].append(str(path))
    return summary


_BLOCK_SEED_RE_BYTES = re.compile(
    rb"(?<!\d)(2030129[5-9]|203013[0-8]\d|2030139[0-4])(?!\d)"
)


def _file_bytes_has_block_seed(data: bytes) -> bool:
    if not data:
        return False
    return _BLOCK_SEED_RE_BYTES.search(data) is not None


def _is_probably_binary_file(path: Path) -> bool:
    suffix = path.suffix.lower()
    if suffix in _KNOWN_BINARY_SUFFIXES:
        return True
    with path.open("rb") as handle:
        probe = handle.read(_BINARY_PROBE_BYTES)
    return b"\x00" in probe


def _scan_file_for_block_seeds(path: Path, chunk_size: int = 8 * 1024 * 1024) -> bool:
    if path == SEED_REGISTRY:
        text = path.read_text(encoding="utf-8", errors="replace")
        remainder = registry_text_outside_exact_row(text)
        return _text_overlaps_seeds(remainder, seed_cluster_set())
    size = path.stat().st_size
    if size <= chunk_size:
        return _file_bytes_has_block_seed(path.read_bytes())
    with path.open("rb") as handle:
        overlap = 16
        tail = b""
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            window = tail + chunk
            if _file_bytes_has_block_seed(window):
                return True
            tail = chunk[-overlap:] if len(chunk) >= overlap else chunk
    return _file_bytes_has_block_seed(tail)


def scan_full_tree_seed_collisions(seeds: set[int]) -> dict[str, Any]:
    """Recursive exact-ID scan: all repo files except .git internals."""
    del seeds  # block regex is tied to M-1000 official block
    hits: list[dict[str, str]] = []
    files_scanned = 0
    files_skipped_binary = 0
    bytes_scanned = 0
    bytes_skipped = 0
    read_errors: list[dict[str, str]] = []
    for root, dirs, files in os.walk(REPO_ROOT, topdown=True):
        dirs[:] = [d for d in dirs if d != ".git"]
        if ".git" in Path(root).parts:
            continue
        for name in files:
            path = Path(root) / name
            if ".git" in path.parts:
                continue
            try:
                resolved = path.resolve()
            except OSError as exc:
                read_errors.append({"path": str(path), "error": str(exc)})
                continue
            if resolved in COLLISION_DOC_ALLOWLIST:
                continue
            try:
                file_size = path.stat().st_size
            except OSError as exc:
                read_errors.append({"path": str(path), "error": str(exc)})
                continue
            try:
                if _is_probably_binary_file(path):
                    files_skipped_binary += 1
                    bytes_skipped += file_size
                    continue
            except OSError as exc:
                read_errors.append({"path": str(path), "error": str(exc)})
                continue
            files_scanned += 1
            try:
                if _scan_file_for_block_seeds(path):
                    hits.append({"path": str(path), "reason": "block_seed_token"})
                bytes_scanned += file_size
            except OSError as exc:
                read_errors.append({"path": str(path), "error": str(exc)})
                continue
            if len(hits) >= 20:
                break
        if len(hits) >= 20:
            break
    return {
        "files_scanned": files_scanned,
        "files_skipped_binary": files_skipped_binary,
        "bytes_scanned": bytes_scanned,
        "bytes_skipped": bytes_skipped,
        "read_errors": read_errors,
        "hits": hits,
        "hit_count": len(hits),
    }


def verify_freeze_artifacts(freeze: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    prereg = freeze.get("preregistration")
    if isinstance(prereg, dict):
        path = Path(prereg.get("absolute_path", PREREG_PATH))
        expected = prereg.get("sha256")
        if not path.is_file():
            errors.append(f"prereg missing: {path}")
        elif expected and sha256_file(path) != expected:
            errors.append(f"prereg hash mismatch: {path}")
    elif not PREREG_PATH.is_file():
        errors.append(f"prereg missing: {PREREG_PATH}")

    for key in ("bundle",):
        blob = freeze.get(key)
        if isinstance(blob, dict):
            for sub in ("patch", "zip"):
                entry = blob.get(sub)
                if isinstance(entry, dict):
                    p = Path(entry.get("path", ""))
                    digest = entry.get("sha256")
                    if p.is_file() and digest and sha256_file(p) != digest:
                        errors.append(f"{key}.{sub} hash mismatch: {p}")
                    elif not p.is_file():
                        errors.append(f"{key}.{sub} missing: {p}")

    assets = freeze.get("opponent_and_runtime_assets")
    if isinstance(assets, dict):
        for label, entry in assets.items():
            if not isinstance(entry, dict):
                continue
            p = Path(entry.get("path", ""))
            digest = entry.get("sha256")
            if entry.get("present") and not p.is_file():
                errors.append(f"runtime asset missing ({label}): {p}")
            elif p.is_file() and digest and sha256_file(p) != digest:
                errors.append(f"runtime asset hash mismatch ({label}): {p}")

    compiled = freeze.get("compiled_native_extension_phase1")
    if isinstance(compiled, dict):
        p = Path(compiled.get("path", ""))
        digest = compiled.get("sha256")
        if not p.is_file():
            errors.append(f"isolated native .pyd missing: {p}")
        elif digest and sha256_file(p) != digest:
            errors.append(f"isolated native .pyd hash mismatch: {p}")

    shared = freeze.get("shared_venv_native_must_not_load")
    if isinstance(shared, dict):
        p = Path(shared.get("path", ""))
        digest = shared.get("sha256")
        if not p.is_file():
            errors.append(f"shared venv .pyd missing (expected for contrast): {p}")
        elif digest and sha256_file(p) != digest:
            errors.append(f"shared venv .pyd hash mismatch: {p}")
        iso = compiled.get("sha256") if isinstance(compiled, dict) else None
        if iso and digest and iso == digest:
            errors.append("isolated and shared venv .pyd hashes must differ")

    for entry in freeze.get("tracked_changed_files", []) or []:
        if not isinstance(entry, dict):
            continue
        p = Path(entry.get("absolute_path", ""))
        digest = entry.get("sha256")
        if not p.is_file():
            errors.append(f"tracked worktree file missing: {p}")
        elif digest and sha256_file(p) != digest:
            errors.append(f"tracked worktree file hash mismatch: {p}")

    for entry in freeze.get("untracked_included_in_bundle", []) or []:
        if not isinstance(entry, dict):
            continue
        rel = entry.get("path", entry.get("relative_path", ""))
        p = Path(entry.get("absolute_path", ""))
        digest = entry.get("sha256")
        if not p.is_file():
            errors.append(f"bundle untracked source missing ({rel}): {p}")
        elif digest and sha256_file(p) != digest:
            errors.append(f"bundle untracked source hash mismatch ({rel}): {p}")

    prospective = freeze.get("prospective_external_panel")
    if isinstance(prospective, dict):
        expected_wrapper_sha = prospective.get("panel_wrapper_sha256")
        wrapper_rel = prospective.get("panel_wrapper", "mitsake/scripts/m962_outcome_blind_panel.py")
        worktree = Path(freeze.get("worktree_path", ""))
        wrapper_path = worktree / str(wrapper_rel).replace("/", os.sep)
        if not wrapper_path.is_file():
            errors.append(f"panel wrapper missing: {wrapper_path}")
        elif expected_wrapper_sha and sha256_file(wrapper_path) != expected_wrapper_sha:
            errors.append(f"panel wrapper hash mismatch vs freeze: {wrapper_path}")

    phase1 = freeze.get("phase1_local_screen", {})
    if isinstance(phase1, dict):
        profile = phase1.get("profile_json")
        if isinstance(profile, dict):
            p = Path(profile.get("path", ""))
            digest = profile.get("sha256")
            if not p.is_file():
                errors.append(f"phase1 profile missing: {p}")
            elif digest and sha256_file(p) != digest:
                errors.append(f"phase1 profile hash mismatch: {p}")
            elif profile.get("gates_all_pass") is not True:
                errors.append("phase1 gates_all_pass is not true in freeze")

    return errors


def verify_worktree_git_porcelain(freeze: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    worktree = Path(freeze.get("worktree_path", ""))
    if not worktree.is_dir():
        return [f"worktree missing: {worktree}"]
    expected = freeze.get("git_porcelain")
    if not isinstance(expected, list):
        return ["git_porcelain missing or not a list in freeze"]
    proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=worktree,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return [f"cannot read worktree porcelain: {proc.stderr.strip()}"]
    actual = proc.stdout.splitlines()
    if actual != expected:
        errors.append(
            "worktree git porcelain differs from phase2 freeze "
            f"(expected {len(expected)} lines, actual {len(actual)} lines)"
        )
    return errors


def verify_worktree_head(freeze: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    worktree = Path(freeze.get("worktree_path", ""))
    if not worktree.is_dir():
        return [f"worktree missing: {worktree}"]
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=worktree,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        errors.append(f"cannot read worktree HEAD: {proc.stderr.strip()}")
        return errors
    head = proc.stdout.strip()
    if head != REQUIRED_HEAD:
        errors.append(f"worktree HEAD {head} != {REQUIRED_HEAD}")
    wrapper = worktree / "mitsake" / "scripts" / "m962_outcome_blind_panel.py"
    if not wrapper.is_file():
        errors.append(f"worktree missing m962 wrapper: {wrapper}")
    else:
        prospective = freeze.get("prospective_external_panel")
        if isinstance(prospective, dict):
            digest = prospective.get("panel_wrapper_sha256")
            if digest and sha256_file(wrapper) != digest:
                errors.append(f"worktree m962 wrapper hash != freeze panel_wrapper_sha256")
        for entry in freeze.get("untracked_included_in_bundle", []) or []:
            if not isinstance(entry, dict):
                continue
            if str(entry.get("path", "")).replace("\\", "/") != "mitsake/scripts/m962_outcome_blind_panel.py":
                continue
            expected = entry.get("sha256")
            if expected and sha256_file(wrapper) != expected:
                errors.append("worktree m962 wrapper hash != untracked_included_in_bundle entry")
    if not (worktree / "mitsake" / "lexicons").is_dir():
        errors.append("worktree missing mitsake/lexicons")
    errors.extend(verify_worktree_git_porcelain(freeze))
    return errors


def verify_runtime_env(freeze: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    pinned = freeze.get("runtime_environment_pinned")
    if not isinstance(pinned, dict):
        return ["runtime_environment_pinned missing from freeze"]
    py = Path(pinned.get("shared_python_interpreter", ""))
    if not py.is_file():
        errors.append(f"shared python interpreter missing: {py}")
    site = Path(pinned.get("MITSAKE_ISOLATED_NATIVE_SITE", ""))
    pyd = site / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    if not pyd.is_file():
        errors.append(f"isolated native site pyd missing: {pyd}")
    for key, expected in pinned.items():
        if key.startswith("_"):
            continue
        if key in {"PYTHONPATH", "MITSAKE_ISOLATED_NATIVE_SITE", "shared_python_interpreter"}:
            val = pinned[key]
            if key == "shared_python_interpreter":
                if not Path(str(val)).is_file():
                    errors.append(f"pinned interpreter not found: {val}")
            elif key == "MITSAKE_ISOLATED_NATIVE_SITE":
                if not Path(str(val)).is_dir():
                    errors.append(f"pinned isolated site not found: {val}")
            elif key == "PYTHONPATH":
                parts = [part.strip() for part in str(val).split(os.pathsep) if part.strip()]
                if len(parts) < 2:
                    errors.append(
                        "pinned PYTHONPATH must list isolated_native_site then worktree mitsake"
                    )
                for part in parts:
                    if not Path(part).is_dir():
                        errors.append(f"pinned PYTHONPATH component not found: {part}")
                isolated_site = Path(pinned.get("MITSAKE_ISOLATED_NATIVE_SITE", ""))
                if isolated_site.is_dir() and parts and Path(parts[0]).resolve() != isolated_site.resolve():
                    errors.append("pinned PYTHONPATH must start with MITSAKE_ISOLATED_NATIVE_SITE")
        elif key.startswith("MACONDO") or key.startswith("MITSAKE") or key in {
            "SCRABBLE_ENGINE",
            "GOMAXPROCS",
            "EX043_OPPONENT_VERSION",
        }:
            if expected in (None, ""):
                errors.append(f"pinned env {key} empty in freeze")
    if pinned.get("EX043_OPPONENT_VERSION") != PINNED_OPPONENT_VERSION:
        errors.append("EX043_OPPONENT_VERSION in freeze does not match runner pin")
    if pinned.get("SCRABBLE_ENGINE") != "rust":
        errors.append("SCRABBLE_ENGINE must be rust")
    if pinned.get("MITSAKE_SEARCH_PARALLEL_WORKERS") != "1":
        errors.append("MITSAKE_SEARCH_PARALLEL_WORKERS must be 1")
    return errors


def verify_seed_registry(*, require_reserved: bool) -> tuple[list[str], str | None]:
    errors: list[str] = []
    if not SEED_REGISTRY.is_file():
        return [f"seed registry missing: {SEED_REGISTRY}"], None
    text = read_registry_text(SEED_REGISTRY)
    rows = parse_lifecycle_rows(text)
    match = next(
        (row for row in rows if row["base_seed"] == BASE_SEED and row["games"] == CLUSTER_COUNT),
        None,
    )
    if match is None:
        if require_reserved:
            errors.append(
                f"no lifecycle row for base_seed={BASE_SEED} games={CLUSTER_COUNT}; "
                f"invoke requires {RESERVED_STATUS}"
            )
        elif _text_overlaps_seeds(text, seed_cluster_set()):
            errors.append(
                "planned seed block already referenced in seed registry without a dedicated lifecycle row"
            )
        return errors, "unreserved"
    if match["last_seed"] != LAST_SEED:
        errors.append(f"lifecycle last_seed {match['last_seed']} != expected {LAST_SEED}")
    status = match["status"]
    if require_reserved:
        if status != RESERVED_STATUS:
            errors.append(f"lifecycle status {status} != {RESERVED_STATUS}")
    elif status == INVOKED_STATUS or status == CONSUMED_STATUS:
        errors.append(f"lifecycle row already retired/consumed ({status}) at route open")
    remainder = registry_text_outside_exact_row(text)
    if _text_overlaps_seeds(remainder, seed_cluster_set()):
        errors.append("seed block overlaps another ledger reference outside the exact lifecycle row")
    return errors, status


def verify_outputs_absent() -> list[str]:
    errors: list[str] = []
    for label, path in artifact_paths().items():
        if path.exists():
            errors.append(f"output already exists ({label}): {path}")
    return errors


def run_validate_only(*, emit_json: bool = True, require_reserved: bool = False) -> int:
    freeze = load_freeze()
    report: dict[str, Any] = {
        "mode": "validate_only",
        "experiment_id": EXPERIMENT_ID,
        "utc": utc_now(),
        "ok": False,
        "errors": [],
        "checks": {},
    }
    seeds = seed_cluster_set()
    try:
        freeze_sha256 = sha256_file(FREEZE_PATH)
        report["checks"]["freeze_json_sha256"] = freeze_sha256
        report["checks"]["prereg_sha256"] = sha256_file(PREREG_PATH) if PREREG_PATH.is_file() else None
        artifact_errors = verify_freeze_artifacts(freeze)
        worktree_errors = verify_worktree_head(freeze)
        env_errors = verify_runtime_env(freeze)
        seed_errors, seed_status = verify_seed_registry(require_reserved=require_reserved)
        output_errors = verify_outputs_absent()
        json_collision = scan_experiment_json_collisions(
            seeds,
            freeze=freeze,
            artifact_errors=artifact_errors,
            freeze_sha256=freeze_sha256,
        )
        tree_collision = scan_full_tree_seed_collisions(seeds)

        all_errors = (
            artifact_errors
            + worktree_errors
            + env_errors
            + seed_errors
            + output_errors
        )
        if json_collision["parse_failures"]:
            all_errors.append(
                f"experiment JSON parse failures: {len(json_collision['parse_failures'])}"
            )
        if json_collision["hits"]:
            all_errors.append(f"experiment JSON seed hits: {json_collision['hits'][:5]}")
        if tree_collision.get("read_errors"):
            all_errors.append(
                f"full-tree seed scan read errors: {len(tree_collision['read_errors'])}"
            )
        if tree_collision["hit_count"]:
            all_errors.append(
                f"full-tree seed collision hits ({tree_collision['hit_count']}): "
                f"{tree_collision['hits'][:3]}"
            )

        report["checks"]["artifact_verification"] = {"errors": artifact_errors}
        report["checks"]["worktree"] = {"errors": worktree_errors}
        report["checks"]["runtime_env"] = {"errors": env_errors}
        report["checks"]["seed_registry"] = {"status": seed_status, "errors": seed_errors}
        report["checks"]["outputs_absent"] = {"errors": output_errors}
        report["checks"]["experiment_json_collision"] = json_collision
        report["checks"]["full_tree_collision"] = tree_collision
        report["errors"] = all_errors
        report["ok"] = not all_errors
    except PreflightError as exc:
        report["errors"] = [str(exc)]
        report["ok"] = False

    if emit_json:
        print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 2


def _resolved_panel_python_env(freeze: Mapping[str, Any]) -> tuple[str, str]:
    pinned = freeze["runtime_environment_pinned"]
    pythonpath = os.pathsep.join(
        (
            str(Path(pinned["MITSAKE_ISOLATED_NATIVE_SITE"]).resolve()),
            str((Path(freeze["worktree_path"]) / "mitsake").resolve()),
        )
    )
    pyo3_python = str(pinned["shared_python_interpreter"])
    return pythonpath, pyo3_python


def apply_pinned_environment(freeze: Mapping[str, Any], *, helper_trace: Path) -> dict[str, str]:
    pinned = freeze["runtime_environment_pinned"]
    env = os.environ.copy()
    for key, value in pinned.items():
        if key == "shared_python_interpreter":
            continue
        env[str(key)] = str(value)
    pythonpath, pyo3_python = _resolved_panel_python_env(freeze)
    env["PYTHONPATH"] = pythonpath
    env["PYO3_PYTHON"] = pyo3_python
    env["MITSAKE_MACONDO_HELPER_TRACE_JSONL"] = str(helper_trace.resolve())
    for unset in (
        "MACONDO_BOT_SEED",
        "MACONDO_BOT_MASTER_SEED",
        "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC",
        "MITSAKE_PANEL_ALLOW_LIVE_HEAD",
    ):
        env.pop(unset, None)
    return env


def build_panel_argv(
    *,
    arm: str,
    inner_eval: str,
    json_out: Path,
    macondo_dir: Path,
    worktree: Path,
) -> list[str]:
    exp_id = f"{EXPERIMENT_ID}-{arm}"
    return [
        "--isolated-worktree",
        str(worktree),
        "--experiment-id",
        exp_id,
        "--base-seed",
        str(BASE_SEED),
        "--games",
        str(GAMES_PER_ARM),
        "--seat-swap-pairs",
        "--macondo-opponent",
        "macondo-elite",
        "--macondo-dir",
        str(macondo_dir),
        "--lexicon",
        "lexicons/nwl23.txt",
        "--search-rollout-depth",
        "2",
        "--search-rollout-depth-ms-cap",
        "10000",
        "--search-candidates",
        "12",
        "--search-trials",
        "8",
        "--search-candidate-pool",
        "equity_score_union",
        "--search-total-decision-deadline-ms",
        "10000",
        "--search-reply-eval",
        "max_score",
        "--search-depth2-objective",
        "spread",
        "--search-depth2-allocator",
        "uniform",
        "--search-depth2-rack-sampling",
        "uniform",
        "--search-clock-policy",
        "flat",
        "--search-opponent-rack-model",
        "uniform",
        "--search-rollout-utility",
        "legacy",
        "--search-exact-endgame-tile-threshold",
        "6",
        "--search-depth2-inner-eval",
        inner_eval,
        "--json-out",
        str(json_out),
    ]


def execute_arm_inprocess(
    wrapper: Path,
    panel_argv: list[str],
    env: Mapping[str, str],
    native: Path,
    site: Path,
) -> int:
    for key in list(os.environ.keys()):
        if key not in env:
            del os.environ[key]
    os.environ.update({str(k): str(v) for k, v in env.items()})
    mitsake_root = wrapper.parent.parent
    resolved_pythonpath = os.pathsep.join(
        (str(site.resolve()), str(mitsake_root.resolve()))
    )
    os.environ["PYTHONPATH"] = resolved_pythonpath
    pyo3 = env.get("PYO3_PYTHON") or env.get("shared_python_interpreter")
    if pyo3:
        os.environ["PYO3_PYTHON"] = str(pyo3)
    if not native.is_file():
        print(f"isolated native missing: {native}", file=sys.stderr)
        return 2
    sys.path.insert(0, str(site))
    spec = importlib.util.spec_from_file_location("m962_outcome_blind_panel", wrapper)
    if spec is None or spec.loader is None:
        print(f"cannot load wrapper {wrapper}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    configure = module.configure_worktree_runtime
    resolve = module.resolve_native_extension
    attach = module.attach_and_validate_game_telemetry

    def configure_isolated(mitsake_root: Path) -> dict[str, str]:
        runtime = configure(mitsake_root)
        if not native.is_file():
            raise module.M962IntegrityError(f"isolated native extension missing: {native}")
        if str(site) not in sys.path:
            sys.path.insert(0, str(site))
        return runtime

    def resolve_isolated(_mitsake_root: Path, _interpreter: Path) -> Path:
        if not native.is_file():
            raise module.M962IntegrityError(f"isolated native extension missing: {native}")
        loaded = sys.modules.get("scrabble_native.scrabble_native")
        if loaded is not None:
            loaded_file = getattr(loaded, "__file__", None)
            if loaded_file and Path(loaded_file).resolve() != native.resolve():
                raise module.M962IntegrityError("native extension loaded outside isolated site")
        return native

    module.configure_worktree_runtime = configure_isolated
    module.resolve_native_extension = resolve_isolated
    module.attach_and_validate_game_telemetry = attach
    return int(module.main(panel_argv))


def spawn_arm_subprocess(arm: str, inner_eval: str) -> tuple[int, str, str]:
    freeze = load_freeze()
    paths = artifact_paths()
    py = freeze["runtime_environment_pinned"]["shared_python_interpreter"]
    if arm == "baseline":
        trace = paths["baseline_trace"]
        stdout_log = paths["baseline_stdout"]
        stderr_log = paths["baseline_stderr"]
    else:
        trace = paths["candidate_trace"]
        stdout_log = paths["candidate_stdout"]
        stderr_log = paths["candidate_stderr"]
    env = apply_pinned_environment(freeze, helper_trace=trace)
    cmd = [
        str(py),
        str(SCRIPT_PATH),
        "--arm-worker",
        "--arm",
        arm,
        "--inner-eval",
        inner_eval,
    ]
    utc_start = utc_now()
    with stdout_log.open("wb") as out_handle, stderr_log.open("wb") as err_handle:
        proc = subprocess.run(
            cmd,
            cwd=str(REPO_ROOT),
            env=env,
            stdout=out_handle,
            stderr=err_handle,
            check=False,
        )
    return proc.returncode, utc_start, utc_now()


def _finite(value: object, *, name: str, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise IntegrityError(f"{name} missing or not numeric")
    number = float(value)
    if not math.isfinite(number):
        raise IntegrityError(f"{name} nonfinite")
    if positive and number <= 0.0:
        raise IntegrityError(f"{name} must be positive")
    return number


def _require_strict_int(value: object, *, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise IntegrityError(f"{name} missing or not strict int")
    return value


def _outcome_from_scores(score_a: int, score_b: int) -> float:
    if score_a > score_b:
        return 1.0
    if score_a == score_b:
        return 0.5
    return 0.0


def resolve_scores_and_spread(row: Mapping[str, Any], *, game_index: int) -> tuple[int, int, float, float]:
    spread = _finite(row.get("spread_search"), name=f"game {game_index} spread_search")
    score_a = row.get("score_a")
    score_b = row.get("score_b")
    if score_a is not None or score_b is not None:
        if score_a is None or score_b is None:
            raise IntegrityError(f"game {game_index}: score_a/score_b pair incomplete")
        sa = _require_strict_int(score_a, name=f"game {game_index} score_a")
        sb = _require_strict_int(score_b, name=f"game {game_index} score_b")
    else:
        ss = row.get("score_search")
        so = row.get("score_opponent")
        if ss is None or so is None:
            raise IntegrityError(f"game {game_index}: final scores missing")
        sa = _require_strict_int(ss, name=f"game {game_index} score_search")
        sb = _require_strict_int(so, name=f"game {game_index} score_opponent")
    implied = float(sa - sb)
    if not math.isclose(implied, spread, rel_tol=0.0, abs_tol=1e-6):
        raise IntegrityError(
            f"game {game_index}: score diff {implied} != spread_search {spread}"
        )
    return sa, sb, spread, _outcome_from_scores(sa, sb)


def validate_helper_trace(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise IntegrityError(f"helper trace missing: {path}")
    records = 0
    with path.open("rb") as handle:
        for line in handle:
            if not line.strip():
                continue
            records += 1
            try:
                payload = json.loads(line)
            except json.JSONDecodeError as exc:
                raise IntegrityError("helper trace non-JSON line") from exc
            if not isinstance(payload, dict):
                raise IntegrityError("helper trace record not object")
            if payload.get("returncode") != 0:
                raise IntegrityError(f"helper trace record {records} returncode != 0")
            if payload.get("timed_out") is not False:
                raise IntegrityError(f"helper trace record {records} timed_out is not false")
            if payload.get("cpu_limit_fired") is not False:
                raise IntegrityError(f"helper trace record {records} cpu_limit_fired is not false")
    return {
        "records": records,
        "nonzero_returncode_count": 0,
        "timed_out_count": 0,
        "cpu_limit_fired_count": 0,
        "bytes": path.stat().st_size,
    }


def validate_panel_arm(
    panel: Mapping[str, Any],
    *,
    arm: str,
    inner_eval: str,
    expected_experiment_id: str,
) -> list[dict[str, Any]]:
    if panel.get("experiment_id") != expected_experiment_id:
        raise IntegrityError(f"{arm}: experiment_id mismatch")
    if panel.get("scheduled_games") != GAMES_PER_ARM or panel.get("games") != GAMES_PER_ARM:
        raise IntegrityError(f"{arm}: games count not {GAMES_PER_ARM}")
    if panel.get("truncated_games", 0) != 0:
        raise IntegrityError(f"{arm}: truncated_games is {panel.get('truncated_games')!r}")
    if panel.get("git_revision") != REQUIRED_HEAD:
        raise IntegrityError(f"{arm}: git_revision != frozen head")
    if panel.get("opponent_version") != PINNED_OPPONENT_VERSION:
        raise IntegrityError(f"{arm}: opponent_version mismatch")
    if panel.get("search_depth2_inner_eval") != inner_eval:
        raise IntegrityError(f"{arm}: search_depth2_inner_eval not {inner_eval}")
    for key, expected in M1000_PACKAGE_FIELDS.items():
        if key in {"lexicon"}:
            actual = str(panel.get(key, "")).lower()
            if actual != str(expected).lower():
                raise IntegrityError(f"{arm}: {key} expected {expected}, got {panel.get(key)}")
        elif panel.get(key) != expected:
            raise IntegrityError(f"{arm}: {key} expected {expected!r}, got {panel.get(key)!r}")
    games = panel.get("games_detail")
    if not isinstance(games, list) or len(games) != GAMES_PER_ARM:
        raise IntegrityError(f"{arm}: games_detail length not {GAMES_PER_ARM}")
    expected_seeds = panel_game_seeds_for_seat_swap(BASE_SEED, GAMES_PER_ARM)
    normalized: list[dict[str, Any]] = []
    for index, row in enumerate(games):
        if not isinstance(row, dict):
            raise IntegrityError(f"{arm}: games_detail[{index}] not object")
        if int(row.get("index", -1)) != index:
            raise IntegrityError(f"{arm}: index mismatch at {index}")
        seed = int(row.get("seed", -1))
        if seed != expected_seeds[index]:
            raise IntegrityError(f"{arm}: seed mismatch at index {index}")
        pairing_key = row.get("pairing_key")
        if pairing_key is not None and int(pairing_key) != seed:
            raise IntegrityError(f"{arm}: pairing_key mismatch at index {index}")
        expected_starts = index % 2 == 0
        agent_a_starts = row.get("agent_a_starts")
        if agent_a_starts is not expected_starts:
            raise IntegrityError(
                f"{arm}: agent_a_starts {agent_a_starts!r} != expected {expected_starts} at index {index}"
            )
        if row.get("truncated") is True:
            raise IntegrityError(f"{arm}: truncated game at index {index}")
        end_reason = row.get("end_reason")
        if end_reason not in ("playout", "external"):
            raise IntegrityError(f"{arm}: unexpected end_reason {end_reason!r}")
        sa, sb, spread, outcome = resolve_scores_and_spread(row, game_index=index)
        reported_outcome = row.get("outcome_a")
        if reported_outcome is not None:
            if not math.isclose(float(reported_outcome), outcome, rel_tol=0.0, abs_tol=1e-9):
                raise IntegrityError(
                    f"{arm}: outcome_a {reported_outcome!r} != score-derived {outcome} at index {index}"
                )
        _finite(row.get("full_decision_wall_ms_total"), name=f"{arm} game {index} Mitsake wall", positive=True)
        _finite(row.get("macondo_bestplay_wall_ms_total"), name=f"{arm} game {index} Macondo wall", positive=True)
        walls = row.get("macondo_bestplay_wall_ms_by_decision")
        errors = row.get("macondo_bestplay_context_errors")
        if not isinstance(walls, list) or not isinstance(errors, list) or len(walls) != len(errors):
            raise IntegrityError(f"{arm}: Macondo wall/context lists missing at {index}")
        helper_calls = row.get("macondo_helper_call_count")
        if helper_calls != len(walls):
            raise IntegrityError(
                f"{arm}: macondo_helper_call_count {helper_calls!r} != BestPlay decisions {len(walls)} at {index}"
            )
        if row.get("macondo_helper_timed_out") is not False:
            raise IntegrityError(f"{arm}: macondo_helper_timed_out not false at {index}")
        if row.get("macondo_helper_cpu_limit_fired") is not False:
            raise IntegrityError(f"{arm}: macondo_helper_cpu_limit_fired not false at {index}")
        for w in walls:
            _finite(w, name=f"{arm} game {index} bestplay wall", positive=True)
        for err in errors:
            if err != "":
                raise IntegrityError(f"{arm}: Macondo context_error not empty at {index}: {err!r}")
        normalized.append({**row, "spread_search": spread, "outcome_a": outcome, "score_a": sa, "score_b": sb})
    for cluster_start in range(0, GAMES_PER_ARM, 2):
        if normalized[cluster_start]["seed"] != normalized[cluster_start + 1]["seed"]:
            raise IntegrityError(f"{arm}: seat-swap pair seed mismatch at cluster starting index {cluster_start}")
    return normalized


def compare_arm_parity(baseline: Mapping[str, Any], candidate: Mapping[str, Any]) -> None:
    for key, expected in M1000_PACKAGE_FIELDS.items():
        if key in ARM_DIFF_KEYS:
            continue
        if baseline.get(key) != candidate.get(key):
            raise IntegrityError(f"arm parity: {key} differs ({baseline.get(key)!r} vs {candidate.get(key)!r})")
    provenance_keys = ("m962_provenance",)
    for key in provenance_keys:
        b = baseline.get(key)
        c = candidate.get(key)
        if not isinstance(b, dict) or not isinstance(c, dict):
            raise IntegrityError(f"{key} missing on one or both arms")
        if b.get("native_extension", {}).get("sha256") != c.get("native_extension", {}).get("sha256"):
            raise IntegrityError("native extension hash differs across arms")
        if b.get("workers") != c.get("workers"):
            raise IntegrityError("worker env capture differs across arms")


def sample_std(values: Sequence[float]) -> float:
    n = len(values)
    if n < 2:
        return float("nan")
    mean = sum(values) / n
    return math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1))


def student_t_ci(values: Sequence[float], *, two_sided: bool = True) -> dict[str, Any]:
    n = len(values)
    mean = sum(values) / n if n else float("nan")
    if n < 2:
        return {"n": n, "mean": mean, "sd": None, "se": None, "df": None, "ci_lower": None, "ci_upper": None}
    sd = sample_std(values)
    se = sd / math.sqrt(n)
    df = n - 1
    if df != DF_CLUSTERS:
        pass  # informational only; critical precomputed at df=99
    t_q = T_CRITICAL_DF99_TWO_SIDED_975 if two_sided else T_CRITICAL_DF99_ONE_SIDED_95
    if two_sided:
        return {
            "n": n,
            "mean": mean,
            "sd": sd,
            "se": se,
            "df": df,
            "interval": "two_sided_95_student_t",
            "t_quantile": t_q,
            "ci_lower": mean - t_q * se,
            "ci_upper": mean + t_q * se,
        }
    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "se": se,
        "df": df,
        "interval": "one_sided_95_upper_on_mean",
        "t_quantile": t_q,
        "ci_lower": None,
        "ci_upper": mean + t_q * se,
    }


def run_paired_integrity(
    baseline_panel: Mapping[str, Any],
    candidate_panel: Mapping[str, Any],
    *,
    baseline_trace_stats: Mapping[str, Any],
    candidate_trace_stats: Mapping[str, Any],
) -> dict[str, Any]:
    baseline_rows = validate_panel_arm(
        baseline_panel,
        arm="baseline",
        inner_eval="score",
        expected_experiment_id=f"{EXPERIMENT_ID}-baseline",
    )
    candidate_rows = validate_panel_arm(
        candidate_panel,
        arm="candidate",
        inner_eval="score_exch",
        expected_experiment_id=f"{EXPERIMENT_ID}-candidate",
    )
    compare_arm_parity(baseline_panel, candidate_panel)
    for index in range(GAMES_PER_ARM):
        if int(baseline_rows[index]["seed"]) != int(candidate_rows[index]["seed"]):
            raise IntegrityError(f"shared seed mismatch at game index {index}")
        if baseline_rows[index]["agent_a_starts"] != candidate_rows[index]["agent_a_starts"]:
            raise IntegrityError(f"seat assignment mismatch across arms at index {index}")

    macondo_context_ok = True
    helper_match_ok = True
    for _arm_label, rows in (("baseline", baseline_rows), ("candidate", candidate_rows)):
        for row in rows:
            errors = row.get("macondo_bestplay_context_errors")
            if isinstance(errors, list) and any(err != "" for err in errors):
                macondo_context_ok = False
            walls = row.get("macondo_bestplay_wall_ms_by_decision")
            if row.get("macondo_helper_call_count") != len(walls or []):
                helper_match_ok = False

    criteria: list[dict[str, Any]] = []
    def add(id_: str, ok: bool, evidence: str) -> None:
        criteria.append({"id": id_, "status": "pass" if ok else "fail", "evidence": evidence})

    add("exactly_200_games_per_arm", len(baseline_rows) == GAMES_PER_ARM and len(candidate_rows) == GAMES_PER_ARM, "games_detail length 200 each")
    add("shared_seed_pairing", True, "per-index seeds match across arms")
    add("exact_seat_swap_pairing", True, "pairing_key/seeds/agent_a_starts validated per game row")
    add("complete_game_rows", True, "no truncated games; end_reason playout/external")
    add("macondo_context_errors_empty", macondo_context_ok, "all per-decision context errors empty")
    add("helper_call_count_matches_bestplay", helper_match_ok, "macondo_helper_call_count == decision count")
    add(
        "helper_trace_present",
        baseline_trace_stats["records"] > 0 and candidate_trace_stats["records"] > 0,
        "helper trace record counts",
    )
    add(
        "helper_returncode_zero",
        baseline_trace_stats["nonzero_returncode_count"] == 0
        and candidate_trace_stats["nonzero_returncode_count"] == 0,
        "helper returncode tallies",
    )
    add(
        "helper_timed_out_false",
        baseline_trace_stats["timed_out_count"] == 0 and candidate_trace_stats["timed_out_count"] == 0,
        "helper timed_out tallies",
    )
    add(
        "helper_cpu_limit_fired_false",
        baseline_trace_stats["cpu_limit_fired_count"] == 0
        and candidate_trace_stats["cpu_limit_fired_count"] == 0,
        "helper cpu_limit_fired tallies",
    )
    add("inner_eval_isolation", True, "only search_depth2_inner_eval differs")
    overall = all(c["status"] == "pass" for c in criteria)
    return {
        "experiment_id": EXPERIMENT_ID,
        "audit_class": "INTEGRITY_ONLY",
        "outcome_blind": True,
        "strength_analysis": "permitted" if overall else "prohibited",
        "outcome_analysis_prohibited": not overall,
        "audit_verdict": "INTEGRITY_PASS" if overall else "INTEGRITY_STOP",
        "overall": "pass" if overall else "fail",
        "seed_block": f"{BASE_SEED}-{LAST_SEED}",
        "seed_lifecycle": INVOKED_STATUS,
        "counts": {
            "complete_game_rows_baseline": len(baseline_rows),
            "complete_game_rows_candidate": len(candidate_rows),
            "baseline_helper_trace_records": baseline_trace_stats["records"],
            "candidate_helper_trace_records": candidate_trace_stats["records"],
        },
        "criteria": criteria,
    }


def run_strength_analysis(
    baseline_panel: Mapping[str, Any],
    candidate_panel: Mapping[str, Any],
    *,
    integrity_audit: Mapping[str, Any],
) -> dict[str, Any]:
    if integrity_audit.get("overall") != "pass":
        raise IntegrityError("integrity gate did not pass; strength analysis prohibited")

    baseline_rows = validate_panel_arm(
        baseline_panel,
        arm="baseline",
        inner_eval="score",
        expected_experiment_id=f"{EXPERIMENT_ID}-baseline",
    )
    candidate_rows = validate_panel_arm(
        candidate_panel,
        arm="candidate",
        inner_eval="score_exch",
        expected_experiment_id=f"{EXPERIMENT_ID}-candidate",
    )

    spread_deltas: list[float] = []
    match_deltas: list[float] = []
    log_wall_ratios: list[float] = []
    clusters: list[dict[str, Any]] = []

    base_wins = base_draws = base_losses = 0
    cand_wins = cand_draws = cand_losses = 0
    base_mitsake_wall_total = 0.0
    cand_mitsake_wall_total = 0.0

    for cluster_k in range(CLUSTER_COUNT):
        seed = BASE_SEED + cluster_k
        g0b, g1b = baseline_rows[2 * cluster_k], baseline_rows[2 * cluster_k + 1]
        g0c, g1c = candidate_rows[2 * cluster_k], candidate_rows[2 * cluster_k + 1]
        for g in (g0b, g1b):
            o = g["outcome_a"]
            if o > 0.5:
                base_wins += 1
            elif o < 0.5:
                base_losses += 1
            else:
                base_draws += 1
            base_mitsake_wall_total += float(g["full_decision_wall_ms_total"])
        for g in (g0c, g1c):
            o = g["outcome_a"]
            if o > 0.5:
                cand_wins += 1
            elif o < 0.5:
                cand_losses += 1
            else:
                cand_draws += 1
            cand_mitsake_wall_total += float(g["full_decision_wall_ms_total"])

        ms_b = 0.5 * (g0b["spread_search"] + g1b["spread_search"])
        ms_c = 0.5 * (g0c["spread_search"] + g1c["spread_search"])
        delta = ms_c - ms_b
        spread_deltas.append(delta)
        mp_b = 0.5 * (g0b["outcome_a"] + g1b["outcome_a"])
        mp_c = 0.5 * (g0c["outcome_a"] + g1c["outcome_a"])
        match_deltas.append(mp_c - mp_b)
        wall_b = 0.5 * (
            float(g0b["full_decision_wall_ms_total"]) + float(g1b["full_decision_wall_ms_total"])
        )
        wall_c = 0.5 * (
            float(g0c["full_decision_wall_ms_total"]) + float(g1c["full_decision_wall_ms_total"])
        )
        log_wall_ratios.append(math.log(wall_c / wall_b))
        clusters.append(
            {
                "cluster_index": cluster_k,
                "seed": seed,
                "baseline_mean_spread_search": ms_b,
                "candidate_mean_spread_search": ms_c,
                "candidate_minus_baseline_spread": delta,
                "baseline_match_points_mean": mp_b,
                "candidate_match_points_mean": mp_c,
                "candidate_minus_baseline_match_points": mp_c - mp_b,
                "decision_wall_ratio_candidate_over_baseline": wall_c / wall_b,
            }
        )

    spread_ci = student_t_ci(spread_deltas, two_sided=True)
    match_ci = student_t_ci(match_deltas, two_sided=True)
    wall_ci = student_t_ci(log_wall_ratios, two_sided=False)
    wall_geo = math.exp(wall_ci["mean"]) if wall_ci.get("mean") is not None else None

    spread_point = float(spread_ci["mean"]) >= SPREAD_GATE_MEAN
    spread_bound = spread_ci.get("ci_lower") is not None and float(spread_ci["ci_lower"]) > 0.0
    match_point = float(match_ci["mean"]) > 0.0

    gates = {
        "mean_spread_delta_gte_8": {
            "required": f"mean >= {SPREAD_GATE_MEAN}",
            "observed_mean": spread_ci["mean"],
            "pass": spread_point,
        },
        "two_sided_95_ci_lower_gt_0": {
            "required": "ci_lower > 0",
            "observed_ci_lower": spread_ci.get("ci_lower"),
            "pass": spread_bound,
        },
        "mean_match_points_delta_gt_0": {
            "required": "mean > 0",
            "observed_mean": match_ci["mean"],
            "pass": match_point,
        },
    }
    advance_strength_finding = spread_point and spread_bound and match_point

    return {
        "experiment_id": EXPERIMENT_ID,
        "analysis_class": "M1000_PAIRED_STRENGTH_SCREEN",
        "analysis_utc": utc_now(),
        "estimator": {
            "spread_definition": "spread_search = Mitsake minus Macondo (score_search/score_a minus opponent)",
            "pair_mean_spread_delta": "d_k = mean(candidate cluster spread) - mean(baseline cluster spread)",
            "match_points": "0.5 * (outcome_a_game0 + outcome_a_game1) per cluster; outcome_a from final integer scores",
            "df": DF_CLUSTERS,
            "t_critical_two_sided_0_975": T_CRITICAL_DF99_TWO_SIDED_975,
            "wall_ratio": "exp(mean(log candidate/baseline cluster mean Mitsake full_decision_wall_ms_total))",
            "no_champion_promotion_claim": True,
        },
        "integrity_gate": {
            "overall": integrity_audit.get("overall"),
            "audit_path": str(artifact_paths()["integrity_audit"].relative_to(REPO_ROOT)).replace("\\", "/"),
        },
        "paired_spread_delta": spread_ci,
        "paired_match_points_delta": match_ci,
        "paired_decision_wall_log_ratio": wall_ci,
        "paired_decision_wall_geometric_ratio": wall_geo,
        "whole_game_mitsake_decision_wall_ms_totals": {
            "baseline_sum": base_mitsake_wall_total,
            "candidate_sum": cand_mitsake_wall_total,
        },
        "final_score_wdl": {
            "baseline": {"wins": base_wins, "draws": base_draws, "losses": base_losses},
            "candidate": {"wins": cand_wins, "draws": cand_draws, "losses": cand_losses},
        },
        "preregistered_advance_gates": gates,
        "advance_strength_finding": advance_strength_finding,
        "not_champion_promotion": True,
        "clusters": clusters,
    }


def _source_bundle_verified_hashes(freeze: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    blob = freeze.get("bundle")
    if not isinstance(blob, dict):
        return out
    for sub in ("patch", "zip"):
        entry = blob.get(sub)
        if not isinstance(entry, dict):
            continue
        path = Path(entry.get("path", ""))
        item: dict[str, Any] = {"absolute_path": str(path) if str(path) else None}
        rel = entry.get("relative_path")
        if rel:
            item["relative_path"] = rel
        if path.is_file():
            item["sha256"] = sha256_file(path)
            item["bytes"] = path.stat().st_size
        else:
            item["sha256"] = None
        out[sub] = item
    return out


def collect_invoke_orchestration_provenance(freeze: Mapping[str, Any]) -> dict[str, Any]:
    prereg_path = PREREG_PATH
    prereg_block = freeze.get("preregistration")
    if isinstance(prereg_block, dict):
        candidate = Path(prereg_block.get("absolute_path", ""))
        if candidate.is_file():
            prereg_path = candidate
    pythonpath, pyo3_python = _resolved_panel_python_env(freeze)
    return {
        "runner": {
            "absolute_path": str(SCRIPT_PATH.resolve()),
            "sha256": sha256_file(SCRIPT_PATH),
        },
        "phase2_source_freeze_json": {
            "absolute_path": str(FREEZE_PATH.resolve()),
            "sha256": sha256_file(FREEZE_PATH),
        },
        "preregistration": {
            "absolute_path": str(prereg_path.resolve()),
            "sha256": sha256_file(prereg_path) if prereg_path.is_file() else None,
        },
        "source_bundle": _source_bundle_verified_hashes(freeze),
        "effective_subprocess_environment": {
            "PYTHONPATH": pythonpath,
            "PYO3_PYTHON": pyo3_python,
        },
    }


def assert_orchestration_runner_unchanged(initial_runner_sha256: str) -> None:
    current = sha256_file(SCRIPT_PATH)
    if current != initial_runner_sha256:
        raise IntegrityError(
            "orchestration runner SHA-256 changed after both arms: "
            f"initial {initial_runner_sha256} != current {current}"
        )


def render_analysis_md(analysis: Mapping[str, Any]) -> str:
    spread = analysis["paired_spread_delta"]
    match = analysis["paired_match_points_delta"]
    gates = analysis["preregistered_advance_gates"]
    wdl_b = analysis["final_score_wdl"]["baseline"]
    wdl_c = analysis["final_score_wdl"]["candidate"]
    lines = [
        f"# {EXPERIMENT_ID} paired Macondo screen analysis",
        "",
        f"- Analysis UTC: {analysis.get('analysis_utc')}",
        f"- Seed clusters: {BASE_SEED}–{LAST_SEED} ({CLUSTER_COUNT} clusters, {GAMES_PER_ARM} games/arm)",
        f"- Opponent: macondo-elite / SIMMING_BOT, ceiling 10000 ms, one worker",
        f"- Baseline inner eval: `score`; candidate: `score_exch`",
        "",
        "## Paired spread delta (candidate − baseline)",
        f"- Mean Δ: {spread.get('mean')}",
        f"- SD: {spread.get('sd')}",
        f"- SE: {spread.get('se')}",
        f"- 95% CI: [{spread.get('ci_lower')}, {spread.get('ci_upper')}]",
        "",
        "## Match points (cluster means)",
        f"- Mean Δ: {match.get('mean')}",
        f"- 95% CI: [{match.get('ci_lower')}, {match.get('ci_upper')}]",
        "",
        "## Final-score W–D–L (per game, both seat swaps)",
        f"- Baseline: {wdl_b['wins']}-{wdl_b['draws']}-{wdl_b['losses']}",
        f"- Candidate: {wdl_c['wins']}-{wdl_c['draws']}-{wdl_c['losses']}",
        "",
        "## Mitsake whole-game decision wall totals (ms)",
        f"- Baseline sum: {analysis['whole_game_mitsake_decision_wall_ms_totals']['baseline_sum']}",
        f"- Candidate sum: {analysis['whole_game_mitsake_decision_wall_ms_totals']['candidate_sum']}",
        f"- Paired geometric wall ratio (candidate/baseline): {analysis.get('paired_decision_wall_geometric_ratio')}",
        "",
        "## Preregistered advance gates (not promotion)",
    ]
    for name, gate in gates.items():
        lines.append(f"- **{name}**: {'PASS' if gate['pass'] else 'FAIL'} ({gate['required']}; observed {gate})")
    lines.extend(
        [
            "",
            f"**Advance strength finding (prereg):** {'YES' if analysis.get('advance_strength_finding') else 'NO'}",
            "",
            "This route does not change champion defaults or claim promotion.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_integrity_stop(
    *,
    reason: str,
    panel_exit_baseline: int | None,
    panel_exit_candidate: int | None,
    orchestration_provenance: Mapping[str, Any] | None = None,
) -> None:
    payload: dict[str, Any] = {
        "experiment_id": EXPERIMENT_ID,
        "audit_class": "INTEGRITY_ONLY",
        "outcome_blind": True,
        "strength_analysis": "prohibited",
        "outcome_analysis_prohibited": True,
        "audit_verdict": "INTEGRITY_STOP",
        "overall": "fail",
        "exact_failure_reason": reason,
        "panel_exit_codes": {
            "baseline": panel_exit_baseline,
            "candidate": panel_exit_candidate,
        },
        "seed_block": f"{BASE_SEED}-{LAST_SEED}",
        "seed_lifecycle": INVOKED_STATUS,
        "counts": {},
        "criteria": [],
    }
    if orchestration_provenance is not None:
        payload["orchestration_provenance"] = dict(orchestration_provenance)
    atomic_write_json(artifact_paths()["integrity_audit"], payload)


def run_invoke() -> int:
    preflight_rc = run_validate_only(emit_json=False, require_reserved=True)
    if preflight_rc != 0:
        print("preflight failed; refusing --invoke", file=sys.stderr)
        return preflight_rc

    freeze = load_freeze()
    paths = artifact_paths()
    utc_panel_start = utc_now()
    orchestration_provenance = collect_invoke_orchestration_provenance(freeze)
    initial_runner_sha256 = orchestration_provenance["runner"]["sha256"]

    mark_lifecycle_row_status(from_status=RESERVED_STATUS, to_status=INVOKED_STATUS)

    base_rc, base_start, base_end = spawn_arm_subprocess("baseline", "score")
    if base_rc != 0:
        write_integrity_stop(
            reason=f"baseline arm exited {base_rc}; candidate arm not started",
            panel_exit_baseline=base_rc,
            panel_exit_candidate=None,
            orchestration_provenance=orchestration_provenance,
        )
        status = {
            "experiment_id": EXPERIMENT_ID,
            "utc_start": utc_panel_start,
            "utc_end": utc_now(),
            "baseline": {"panel_exit_code": base_rc, "utc_start": base_start, "utc_end": base_end},
            "candidate": None,
            "seed_lifecycle": INVOKED_STATUS,
            "orchestration_provenance": orchestration_provenance,
        }
        atomic_write_json(paths["process_status"], status)
        print(f"baseline arm failed rc={base_rc}", file=sys.stderr)
        return 1

    cand_rc, cand_start, cand_end = spawn_arm_subprocess("candidate", "score_exch")
    if cand_rc != 0:
        write_integrity_stop(
            reason=f"candidate arm exited {cand_rc} after baseline completed",
            panel_exit_baseline=base_rc,
            panel_exit_candidate=cand_rc,
            orchestration_provenance=orchestration_provenance,
        )
        status = {
            "experiment_id": EXPERIMENT_ID,
            "utc_start": utc_panel_start,
            "utc_end": utc_now(),
            "baseline": {"panel_exit_code": base_rc, "utc_start": base_start, "utc_end": base_end},
            "candidate": {"panel_exit_code": cand_rc, "utc_start": cand_start, "utc_end": cand_end},
            "seed_lifecycle": INVOKED_STATUS,
            "orchestration_provenance": orchestration_provenance,
        }
        atomic_write_json(paths["process_status"], status)
        print(f"candidate arm failed rc={cand_rc}", file=sys.stderr)
        return 1

    try:
        assert_orchestration_runner_unchanged(initial_runner_sha256)
        baseline_panel = json.loads(paths["baseline_results"].read_text(encoding="utf-8"))
        candidate_panel = json.loads(paths["candidate_results"].read_text(encoding="utf-8"))
        baseline_trace_stats = validate_helper_trace(paths["baseline_trace"])
        candidate_trace_stats = validate_helper_trace(paths["candidate_trace"])
        integrity = run_paired_integrity(
            baseline_panel,
            candidate_panel,
            baseline_trace_stats=baseline_trace_stats,
            candidate_trace_stats=candidate_trace_stats,
        )
        integrity["panel_exit_codes"] = {"baseline": base_rc, "candidate": cand_rc}
        integrity["utc_start"] = utc_panel_start
        integrity["utc_end"] = utc_now()
        integrity["orchestration_provenance"] = orchestration_provenance
        if integrity["overall"] != "pass":
            atomic_write_json(paths["integrity_audit"], integrity)
            status = {
                "experiment_id": EXPERIMENT_ID,
                "utc_start": utc_panel_start,
                "utc_end": integrity["utc_end"],
                "baseline": {"panel_exit_code": base_rc},
                "candidate": {"panel_exit_code": cand_rc},
                "integrity_overall": integrity["overall"],
                "seed_lifecycle": INVOKED_STATUS,
                "strength_analysis": "prohibited",
            }
            atomic_write_json(paths["process_status"], status)
            print("paired integrity failed; strength analysis not run", file=sys.stderr)
            return 1

        analysis = run_strength_analysis(
            baseline_panel, candidate_panel, integrity_audit=integrity
        )
        atomic_write_json(paths["integrity_audit"], integrity)
        atomic_write_json(paths["analysis_json"], analysis)
        atomic_write_text(paths["analysis_md"], render_analysis_md(analysis))

        mark_lifecycle_row_status(from_status=INVOKED_STATUS, to_status=CONSUMED_STATUS)

        status = {
            "experiment_id": EXPERIMENT_ID,
            "utc_start": utc_panel_start,
            "utc_end": utc_now(),
            "baseline": {"panel_exit_code": base_rc, "utc_start": base_start, "utc_end": base_end},
            "candidate": {"panel_exit_code": cand_rc, "utc_start": cand_start, "utc_end": cand_end},
            "integrity_overall": integrity["overall"],
            "analysis_written": True,
            "seed_lifecycle": CONSUMED_STATUS,
            "strength_analysis": "permitted",
        }
        atomic_write_json(paths["process_status"], status)
        print(
            json.dumps(
                {
                    "experiment_id": EXPERIMENT_ID,
                    "integrity": integrity["overall"],
                    "audit_verdict": integrity.get("audit_verdict"),
                    "analysis_written": True,
                    "seed_lifecycle": CONSUMED_STATUS,
                },
                indent=2,
            )
        )
        return 0
    except (IntegrityError, json.JSONDecodeError, OSError) as exc:
        write_integrity_stop(
            reason=str(exc),
            panel_exit_baseline=base_rc,
            panel_exit_candidate=cand_rc,
            orchestration_provenance=orchestration_provenance,
        )
        print(f"integrity/analysis failed: {exc}", file=sys.stderr)
        return 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"{EXPERIMENT_ID} outcome-blind paired Macondo runner")
    parser.add_argument("--validate-only", action="store_true", help="read-only preflight")
    parser.add_argument("--invoke", action="store_true", help="run paired panel (mutates seed registry)")
    parser.add_argument("--arm-worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--arm", choices=("baseline", "candidate"), default=None)
    parser.add_argument("--inner-eval", default=None)
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.arm_worker:
        if args.arm is None or args.inner_eval is None:
            print("--arm-worker requires --arm and --inner-eval", file=sys.stderr)
            return 2
        freeze = load_freeze()
        worktree = Path(freeze["worktree_path"])
        wrapper = worktree / "mitsake" / "scripts" / "m962_outcome_blind_panel.py"
        site = Path(freeze["runtime_environment_pinned"]["MITSAKE_ISOLATED_NATIVE_SITE"])
        native = site / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
        macondo_dir = Path(freeze["runtime_environment_pinned"]["MACONDO_DIR"])
        paths = artifact_paths()
        json_out = paths["baseline_results"] if args.arm == "baseline" else paths["candidate_results"]
        trace = paths["baseline_trace"] if args.arm == "baseline" else paths["candidate_trace"]
        env = apply_pinned_environment(freeze, helper_trace=trace)
        panel_argv = build_panel_argv(
            arm=args.arm,
            inner_eval=args.inner_eval,
            json_out=json_out,
            macondo_dir=macondo_dir,
            worktree=worktree,
        )
        return execute_arm_inprocess(wrapper, panel_argv, env, native, site)

    if args.validate_only and args.invoke:
        print("choose only one of --validate-only or --invoke", file=sys.stderr)
        return 2
    if args.validate_only:
        return run_validate_only()
    if args.invoke:
        return run_invoke()
    parser.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())