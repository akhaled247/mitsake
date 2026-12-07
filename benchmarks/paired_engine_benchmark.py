#!/usr/bin/env python3
"""Paired baseline-vs-candidate heuristic pre-screen (same seeds, isolated bundles).

Internal frozen-heuristic comparison only. Not Macondo, not promotion, not a
champion-default change. The 20298311 four-game root result is preliminary.
The documented freeze zip is a current tested correctness-gate snapshot;
baseline match identity is unproven and must be recorded as such.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import math
import os
import statistics
import subprocess
import sys
import sysconfig
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ENGINE_ROOT = REPO_ROOT / "mitsake"
AI_VAULT = REPO_ROOT / "ai-vault-scrabble" / "AI_Vault"
SEED_REGISTRY = REPO_ROOT / "docs" / "plan" / "benchmark-seeds.md"
EXPERIMENTS_DIR = AI_VAULT / "experiments"
OPENING_PATH = AI_VAULT / "experiments" / "sample_opening.json"
LEXICON_NWL23 = ENGINE_ROOT / "lexicons" / "nwl23.txt"

MIN_PAIRED_GAMES = 40
CHAMPION_CANDIDATES = 6
CHAMPION_TRIALS = 4
DEFAULT_SEARCH_ROLLOUT_DEPTH = 1
SEARCH_ENGINE = "rust"
WARMUP_REPS = 3
TIMED_REPS = 20
MOVEGEN_BATCHES = 20

SCREEN_KIND = "internal_heuristic_pre_screen"
CI_METHOD = (
    "Student-t two-sided 95% interval on paired per-game differences "
    "(candidate minus baseline); wall-time ratio uses the same interval on "
    "log ratios then exponentiates (geometric mean)"
)
MOVEGEN_CI_METHOD = (
    "Student-t two-sided 95% interval on paired per-batch candidate/baseline "
    "log-ratios then exponentiated (geometric mean); arithmetic delta is "
    "Student-t two-sided 95% on candidate minus baseline legal_plays_per_sec"
)
BASELINE_BUNDLE_IDENTITY = (
    "current tested correctness-gate snapshot; baseline match identity unproven "
    "(not claimed as the exact four-game 20298311-20298314 arm)"
)
MACONDO_SKIP_REASON = (
    "skipped: this is an internal frozen-heuristic pre-screen; Macondo was not "
    "invoked; do not treat any field as Win Rate vs Macondo"
)
DOCUMENTED_BASELINE_ZIP_NAME = "BENCH-root-harness-20298311-engine-snapshot.zip"
CONSUMED_PRELIMINARY_SEEDS = frozenset(range(20298311, 20298315))
NATIVE_ONLY_COMPARISON_CONSTRAINT = (
    "paired heuristic pre-screen evaluates Rust/native changes only; ZIP members "
    "and SHA256 hashes must be identical except the single declared native "
    "extension (.pyd/.so). Python engine files (including game.py, agents.py, "
    "match_eval.py) and scrabble_native/__init__.py must not differ."
)

MOVEGEN_WORKER = r"""
import json, os, sys, time
from pathlib import Path

extract = Path(os.environ["PAIRED_EXTRACT_ROOT"]).resolve()
sys.path.insert(0, str(extract))
os.environ["SCRABBLE_NATIVE"] = "1"
os.environ["SCRABBLE_ENGINE"] = "rust"

import scrabble_engine
import scrabble_native
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import generate_plays_max_score
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

def _under(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root)
        return True
    except ValueError:
        return False

eng = Path(scrabble_engine.__file__).resolve()
nat = Path(scrabble_native.__file__).resolve()
if not _under(eng, extract) or not _under(nat, extract):
    raise SystemExit(
        f"bundle isolation failed: engine={eng} native={nat} extract={extract}"
    )

lexicon_path = Path(os.environ["PAIRED_LEXICON"])
opening_path = Path(os.environ["PAIRED_OPENING"])
warmup = int(os.environ.get("PAIRED_WARMUP", "3"))
timed_reps = int(os.environ.get("PAIRED_TIMED", "20"))
batch_index = int(os.environ.get("PAIRED_BATCH", "-1"))
lexicon = load_wordlist(str(lexicon_path))
game = build_after_one_greedy_opening(opening_path, lexicon)
view = game.public_view()
board, rack = view.board, view.rack
for _ in range(warmup):
    summary = generate_plays_max_score(board, rack, lexicon)
    if summary.count <= 0:
        raise SystemExit("warmup generate_plays_max_score returned no legal plays")
started = time.perf_counter()
last_count = 0
for _ in range(timed_reps):
    summary = generate_plays_max_score(board, rack, lexicon)
    last_count = int(summary.count)
timed_wall = time.perf_counter() - started
if timed_wall <= 0 or last_count <= 0 or timed_reps <= 0:
    raise SystemExit("timed legal-play generation produced no usable count/wall")
print(json.dumps({
    "legal_plays_per_sec": (last_count * timed_reps) / timed_wall,
    "generation_calls_per_sec": timed_reps / timed_wall,
    "timed_wall_seconds": timed_wall,
    "warmup_reps": warmup,
    "timed_reps": timed_reps,
    "batch_index": batch_index,
    "timed_excludes_warmup_and_startup": True,
    "legal_play_count": last_count,
    "generator": "generate_plays_max_score",
    "native_movegen": True,
    "engine_mode": "rust",
    "lexicon": lexicon.name,
    "lexicon_size": len(lexicon),
    "loaded_scrabble_engine": str(eng),
    "loaded_scrabble_native": str(nat),
}))
"""

MATCH_WORKER = r"""
import hashlib, json, os, sys
from pathlib import Path

extract = Path(os.environ["PAIRED_EXTRACT_ROOT"]).resolve()
sys.path.insert(0, str(extract))
os.environ["SCRABBLE_NATIVE"] = "1"
os.environ["SCRABBLE_ENGINE"] = "rust"

def _under(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root)
        return True
    except ValueError:
        return False

import scrabble_engine
import scrabble_native.scrabble_native as _native_ext

eng = Path(scrabble_engine.__file__).resolve()
nat = Path(_native_ext.__file__).resolve()
if not _under(eng, extract) or not _under(nat, extract):
    raise SystemExit(
        f"bundle isolation failed: engine={eng} native={nat} extract={extract}"
    )

digest = hashlib.sha256()
with nat.open("rb") as handle:
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
loaded_native_sha256 = digest.hexdigest()
expected = os.environ.get("PAIRED_NATIVE_SHA256") or ""
if not expected or loaded_native_sha256 != expected:
    raise SystemExit(
        f"loaded native sha256 mismatch: expected {expected} got {loaded_native_sha256} path={nat}"
    )

isolation = {
    "loaded_scrabble_engine": str(eng),
    "loaded_scrabble_native": str(nat),
    "loaded_native_sha256": loaded_native_sha256,
    "extract_root": str(extract),
}
iso_path = os.environ.get("PAIRED_ISOLATION_JSON")
if not iso_path:
    raise SystemExit("PAIRED_ISOLATION_JSON missing")
Path(iso_path).write_text(json.dumps(isolation), encoding="utf-8")

from scrabble_engine.match_eval import main as match_main
raise SystemExit(match_main(sys.argv[1:]))
"""

EXPECTED_PANEL_METADATA = {
    "agent_a": "search",
    "agent_b": "heuristic",
    "search_backend": "rust",
    "movegen_backend": "native",
    "lexicon": "nwl23",
    "endgame_mode": "wespa_double",
    "search_reply_eval": "max_score",
    "search_rollout_utility": "legacy",
}


def _load_root():
    path = Path(__file__).resolve().parent / "benchmark.py"
    spec = importlib.util.spec_from_file_location("root_benchmark_harness", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"unable to load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


root = _load_root()


def venv_python() -> Path:
    return root.venv_python()


def running_under_mitsake_venv() -> bool:
    return root.running_under_mitsake_venv()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sidecar_path(bundle_zip: Path) -> Path:
    return bundle_zip.with_suffix(".manifest.json")


def paired_artifact_paths(experiments_dir: Path, base_seed: int, games: int) -> dict[str, Path]:
    return {
        "summary": experiments_dir / f"BENCH-paired-prescreen-{base_seed}.json",
        "baseline_panel": experiments_dir / f"BENCH-paired-prescreen-{base_seed}_{games}games_baseline.json",
        "candidate_panel": experiments_dir / f"BENCH-paired-prescreen-{base_seed}_{games}games_candidate.json",
    }


def student_t_ppf(p: float, df: int) -> float:
    from statistics import NormalDist

    if df < 1 or not 0.0 < p < 1.0:
        raise SystemExit("student-t ppf requires df>=1 and p in (0,1)")
    if p == 0.5:
        return 0.0
    sign = 1.0 if p > 0.5 else -1.0
    tail = p if p > 0.5 else 1.0 - p
    z = NormalDist().inv_cdf(tail)
    z2 = z * z
    z4 = z2 * z2
    g = (z2 + 1.0) / (4.0 * df)
    h = (5.0 * z4 + 16.0 * z2 + 3.0) / (96.0 * df * df)
    k = (3.0 * z2 * z4 + 19.0 * z4 + 17.0 * z2 - 15.0) / (384.0 * df**3)
    return sign * z * (1.0 + g + h + k)


def mean_ci95(values: list[float]) -> dict:
    n = len(values)
    if n < 2:
        raise SystemExit("95% CI requires at least 2 paired game rows")
    mean = float(math.fsum(values) / n)
    tcrit = student_t_ppf(0.975, n - 1)
    if all(abs(v - values[0]) < 1e-15 for v in values):
        return {
            "mean": mean,
            "se": 0.0,
            "ci95": [mean, mean],
            "n": n,
            "t_critical": tcrit,
        }
    se = float(statistics.stdev(values) / math.sqrt(n))
    return {
        "mean": mean,
        "se": se,
        "ci95": [mean - tcrit * se, mean + tcrit * se],
        "n": n,
        "t_critical": tcrit,
    }


def _posix_arcname(name: str) -> str:
    return str(name).replace("\\", "/")


def is_native_extension_arcname(name: str) -> bool:
    lowered = _posix_arcname(name).lower()
    return lowered.endswith(".pyd") or lowered.endswith(".so")


def parse_extension_abi(arcname: str) -> str:
    name = Path(_posix_arcname(arcname)).name.lower()
    if name.endswith(".pyd"):
        body = name[: -len(".pyd")]
    elif name.endswith(".so"):
        body = name[: -len(".so")]
    else:
        raise SystemExit(f"not a native extension: {arcname}")
    if "." not in body:
        raise SystemExit(f"native extension missing ABI/platform tag: {arcname}")
    return body.split(".", 1)[1]


def native_metadata_fields(manifest: dict) -> dict[str, str]:
    native = manifest.get("native") if isinstance(manifest, dict) else {}
    if not isinstance(native, dict):
        native = {}
    fields: dict[str, str] = {}
    for key in ("abi", "platform", "soabi"):
        value = native.get(key)
        if value not in (None, ""):
            fields[key] = str(value).lower()
    return fields


def _is_unsafe_arcname(name: str) -> bool:
    if not name or name.startswith("/") or name.startswith("\\"):
        return True
    normalized = name.replace("\\", "/")
    if normalized.startswith("../") or "/../" in normalized or normalized.endswith("/.."):
        return True
    parts = Path(normalized).parts
    if any(part == ".." for part in parts):
        return True
    if os.name == "nt" and len(parts) > 0 and ":" in parts[0]:
        return True
    return Path(normalized).is_absolute()


def _load_manifest(bundle_zip: Path) -> dict:
    path = sidecar_path(bundle_zip)
    if not bundle_zip.is_file():
        raise SystemExit(f"engine bundle zip missing: {bundle_zip}")
    if not path.is_file():
        raise SystemExit(f"engine bundle manifest missing: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"engine bundle manifest unreadable: {path}: {exc}") from exc


def validate_engine_bundle(bundle_zip: Path) -> dict:
    bundle_zip = bundle_zip.resolve()
    manifest = _load_manifest(bundle_zip)
    actual = file_sha256(bundle_zip)
    expected = str(manifest.get("bundle_zip_sha256") or "")
    if not expected or actual != expected:
        raise SystemExit(
            f"bundle zip sha256 mismatch for {bundle_zip}: expected {expected or 'missing'}, got {actual}"
        )
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        raise SystemExit(f"manifest files map missing in {sidecar_path(bundle_zip)}")
    member_sha256: dict[str, str] = {}
    native_members: list[str] = []
    with zipfile.ZipFile(bundle_zip) as zf:
        names = zf.namelist()
        if "scrabble_engine/__init__.py" not in names:
            raise SystemExit(f"bundle missing scrabble_engine package: {bundle_zip}")
        if "scrabble_native/__init__.py" not in names:
            raise SystemExit(f"bundle missing scrabble_native package: {bundle_zip}")
        for name in names:
            if name.endswith("/"):
                continue
            if _is_unsafe_arcname(name):
                raise SystemExit(f"unsafe zip entry {name!r} in {bundle_zip}")
            payload = zf.read(name)
            digest = sha256_bytes(payload)
            meta = files.get(name)
            if not isinstance(meta, dict) or meta.get("sha256") != digest:
                raise SystemExit(f"file sha256 mismatch for {name} in {bundle_zip}")
            posix = _posix_arcname(name)
            member_sha256[posix] = digest
            if is_native_extension_arcname(posix):
                native_members.append(posix)
    if len(native_members) != 1:
        raise SystemExit(
            f"bundle must contain exactly one native extension (.pyd/.so); "
            f"found {native_members} in {bundle_zip}"
        )
    declared = str((manifest.get("native") or {}).get("extension_arcname") or "")
    native_name = native_members[0]
    if declared:
        declared_posix = _posix_arcname(declared)
        if declared_posix != native_name:
            raise SystemExit(
                f"declared native extension {declared!r} does not match the only "
                f".pyd/.so {native_name!r} in {bundle_zip}"
            )
    native_sha = member_sha256[native_name]
    declared_sha = (manifest.get("native") or {}).get("sha256")
    if declared_sha and str(declared_sha) != native_sha:
        raise SystemExit(f"native extension sha256 mismatch for {bundle_zip}")
    identity = str(manifest.get("identity_confidence") or BASELINE_BUNDLE_IDENTITY)
    unproven = bundle_zip.name == DOCUMENTED_BASELINE_ZIP_NAME or not bool(
        manifest.get("exact_four_game_arm_claimed")
    )
    source_meta = parse_native_source_provenance(manifest)
    return {
        "path": str(bundle_zip),
        "bundle_zip_sha256": actual,
        "native_sha256": native_sha,
        "native_arcname": native_name,
        "native_abi": parse_extension_abi(native_name),
        "member_sha256": member_sha256,
        "identity_confidence": identity,
        "identity_unproven_vs_four_game_arm": bool(unproven),
        "exact_four_game_arm_claimed": bool(manifest.get("exact_four_game_arm_claimed")),
        "manifest": manifest,
        "source_attribution": source_meta["source_attribution"],
        "native_source_inputs": source_meta["native_source_inputs"],
        "native_source_tree_digest": source_meta["native_source_tree_digest"],
    }


def require_native_only_bundle_delta(baseline_info: dict, candidate_info: dict) -> dict:
    base_members = baseline_info.get("member_sha256")
    cand_members = candidate_info.get("member_sha256")
    if not isinstance(base_members, dict) or not isinstance(cand_members, dict):
        raise SystemExit("bundle comparison failed: member hashes missing after validation")
    base_native = str(baseline_info.get("native_arcname") or "")
    cand_native = str(candidate_info.get("native_arcname") or "")
    if not base_native or not cand_native:
        raise SystemExit("bundle comparison failed: declared native extension missing")
    if base_native not in base_members or cand_native not in cand_members:
        raise SystemExit("bundle comparison failed: native extension not in zip members")

    base_non = {name: digest for name, digest in base_members.items() if name != base_native}
    cand_non = {name: digest for name, digest in cand_members.items() if name != cand_native}
    extra = sorted(set(cand_non) - set(base_non))
    missing = sorted(set(base_non) - set(cand_non))
    if extra or missing:
        raise SystemExit(
            "bundle file set mismatch (Python/non-native members must match; "
            f"native extension exempt): extra={extra}; missing={missing}"
        )
    changed = sorted(name for name, digest in base_non.items() if cand_non[name] != digest)
    if changed:
        raise SystemExit(
            "non-native files differ; Python engine changes are forbidden "
            "(including scrabble_engine/game.py, agents.py, match_eval.py and "
            f"scrabble_native/__init__.py): {changed}"
        )

    base_abi = parse_extension_abi(base_native)
    cand_abi = parse_extension_abi(cand_native)
    if base_abi != cand_abi:
        raise SystemExit(
            f"native ABI/platform mismatch: baseline {base_native} ({base_abi}) vs "
            f"candidate {cand_native} ({cand_abi})"
        )
    base_meta = native_metadata_fields(baseline_info.get("manifest") or {})
    cand_meta = native_metadata_fields(candidate_info.get("manifest") or {})
    shared_meta_keys = sorted(set(base_meta) & set(cand_meta))
    mismatched_meta = {
        key: {"baseline": base_meta[key], "candidate": cand_meta[key]}
        for key in shared_meta_keys
        if base_meta[key] != cand_meta[key]
    }
    if mismatched_meta:
        raise SystemExit(
            f"native ABI/platform metadata mismatch: {mismatched_meta}"
        )
    base_src = _source_input_sha_by_path(baseline_info.get("native_source_inputs"))
    cand_src = _source_input_sha_by_path(candidate_info.get("native_source_inputs"))
    if base_src is None or cand_src is None:
        source_attribution = "unproven"
        changed_source_inputs: list[str] | None = None
    else:
        source_attribution = "recorded"
        changed_source_inputs = sorted(
            set(base_src) | set(cand_src),
            key=str,
        )
        changed_source_inputs = [
            path
            for path in changed_source_inputs
            if base_src.get(path) != cand_src.get(path)
        ]
    return {
        "constraint": NATIVE_ONLY_COMPARISON_CONSTRAINT,
        "non_native_files_identical": True,
        "compared_non_native_file_count": len(base_non),
        "exactly_one_native_extension_per_bundle": True,
        "native_extension_filenames_may_differ": base_native != cand_native,
        "baseline_native_arcname": base_native,
        "candidate_native_arcname": cand_native,
        "baseline_native_sha256": base_members[base_native],
        "candidate_native_sha256": cand_members[cand_native],
        "native_bytes_differ": base_members[base_native] != cand_members[cand_native],
        "abi_identical": True,
        "baseline_abi": base_abi,
        "candidate_abi": cand_abi,
        "baseline_native_metadata": base_meta,
        "candidate_native_metadata": cand_meta,
        "source_attribution": source_attribution,
        "changed_source_inputs": changed_source_inputs,
        "baseline_native_source_tree_digest": baseline_info.get("native_source_tree_digest"),
        "candidate_native_source_tree_digest": candidate_info.get("native_source_tree_digest"),
    }


def safe_extract_bundle(bundle_zip: Path, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(bundle_zip) as zf:
        for info in zf.infolist():
            name = info.filename
            if name.endswith("/"):
                continue
            if _is_unsafe_arcname(name):
                raise SystemExit(f"unsafe zip entry {name!r} (zip slip) in {bundle_zip}")
            target = (dest / name).resolve()
            if dest.resolve() not in target.parents and target != dest.resolve():
                raise SystemExit(f"unsafe zip entry {name!r} (zip slip) in {bundle_zip}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(name))
    engine = dest / "scrabble_engine" / "__init__.py"
    native = dest / "scrabble_native" / "__init__.py"
    if not engine.is_file() or not native.is_file():
        raise SystemExit(f"extracted bundle missing engine packages under {dest}")
    return dest


def path_is_under(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False


def require_match_isolation(
    isolation: dict,
    *,
    extract_root: Path,
    expected_native_sha256: str,
) -> dict:
    if not isinstance(isolation, dict):
        raise SystemExit("match isolation failed: metadata missing")
    engine_raw = isolation.get("loaded_scrabble_engine")
    native_raw = isolation.get("loaded_scrabble_native")
    digest = str(isolation.get("loaded_native_sha256") or "")
    if not engine_raw or not native_raw:
        raise SystemExit("match isolation failed: loaded module paths missing")
    engine_path = Path(str(engine_raw))
    native_path = Path(str(native_raw))
    if not path_is_under(engine_path, extract_root):
        raise SystemExit(
            f"match isolation failed: loaded scrabble_engine is not under extract: {engine_path}"
        )
    if not path_is_under(native_path, extract_root):
        raise SystemExit(
            f"match isolation failed: loaded native extension is not under extract: {native_path}"
        )
    expected = str(expected_native_sha256 or "")
    if not expected or digest != expected:
        raise SystemExit(
            f"match isolation failed: loaded native sha256 {digest or 'missing'} "
            f"!= bundle native sha256 {expected or 'missing'}"
        )
    return {
        "loaded_scrabble_engine": str(engine_path.resolve()),
        "loaded_scrabble_native": str(native_path.resolve()),
        "loaded_native_sha256": digest,
        "extract_root": str(extract_root.resolve()),
    }


def match_isolation_from_panel(panel: dict, extract_root: Path | None = None) -> dict:
    payload = {
        "loaded_scrabble_engine": panel.get("loaded_scrabble_engine"),
        "loaded_scrabble_native": panel.get("loaded_scrabble_native"),
        "loaded_native_sha256": panel.get("loaded_native_sha256"),
    }
    if extract_root is not None:
        payload["extract_root"] = str(Path(extract_root).resolve())
    elif panel.get("extract_root"):
        payload["extract_root"] = panel.get("extract_root")
    return payload


def opponent_label(search_rollout_depth: int = DEFAULT_SEARCH_ROLLOUT_DEPTH) -> str:
    return (
        "frozen heuristic (search vs heuristic; champion 6x4; max_score; "
        f"legacy; depth {int(search_rollout_depth)}; WESPA)"
    )


def validate_panel_metadata(
    panel: dict,
    *,
    games: int,
    search_rollout_depth: int = DEFAULT_SEARCH_ROLLOUT_DEPTH,
) -> None:
    if not isinstance(panel, dict):
        raise SystemExit("match leg failed: panel metadata missing")
    for key, expected in EXPECTED_PANEL_METADATA.items():
        actual = panel.get(key)
        if actual != expected:
            raise SystemExit(
                f"match leg failed: {key} {actual!r} != {expected!r}"
            )
    if int(panel.get("candidates") if panel.get("candidates") is not None else -1) != CHAMPION_CANDIDATES:
        raise SystemExit(
            f"match leg failed: candidates {panel.get('candidates')!r} != {CHAMPION_CANDIDATES}"
        )
    if int(panel.get("trials") if panel.get("trials") is not None else -1) != CHAMPION_TRIALS:
        raise SystemExit(
            f"match leg failed: trials {panel.get('trials')!r} != {CHAMPION_TRIALS}"
        )
    expected_depth = int(search_rollout_depth)
    if int(panel.get("search_rollout_depth") if panel.get("search_rollout_depth") is not None else -1) != expected_depth:
        raise SystemExit(
            f"match leg failed: search_rollout_depth {panel.get('search_rollout_depth')!r} != {expected_depth}"
        )
    if int(panel.get("games") if panel.get("games") is not None else -1) != games:
        raise SystemExit(f"match leg failed: games {panel.get('games')!r} != {games}")
    if int(panel.get("scheduled_games") if panel.get("scheduled_games") is not None else -1) != games:
        raise SystemExit(
            f"match leg failed: scheduled_games {panel.get('scheduled_games')!r} != {games}"
        )
    if int(panel.get("truncated_games") or 0) != 0:
        raise SystemExit(
            f"match leg failed: truncated_games {panel.get('truncated_games')!r} != 0"
        )
    if "truncated" in panel and int(panel.get("truncated") or 0) != 0:
        raise SystemExit(f"match leg failed: truncated {panel.get('truncated')!r} != 0")


def match_eval_cli_args(
    *,
    games: int,
    base_seed: int,
    lexicon_path: Path,
    panel_json: Path,
    overwrite: bool,
    search_rollout_depth: int = DEFAULT_SEARCH_ROLLOUT_DEPTH,
) -> list[str]:
    args = [
        "--agent-a",
        "search",
        "--agent-b",
        "heuristic",
        "--games",
        str(games),
        "--seed",
        str(base_seed),
        "--candidates",
        str(CHAMPION_CANDIDATES),
        "--trials",
        str(CHAMPION_TRIALS),
        "--search-reply-eval",
        "max_score",
        "--search-rollout-utility",
        "legacy",
        "--search-rollout-depth",
        str(int(search_rollout_depth)),
        "--endgame",
        "wespa_double",
        "--lexicon",
        str(lexicon_path),
        "--json-out",
        str(panel_json),
    ]
    if overwrite:
        args.append("--overwrite")
    return args


def isolated_env(extract_root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(extract_root.resolve())
    env["PYTHONNOUSERSITE"] = "1"
    env["SCRABBLE_ENGINE"] = SEARCH_ENGINE
    env["SCRABBLE_NATIVE"] = "1"
    env["PAIRED_EXTRACT_ROOT"] = str(extract_root.resolve())
    return env


def run_isolated_movegen(
    *,
    python: Path,
    extract_root: Path,
    role: str,
    lexicon_path: Path,
    opening_path: Path,
    bundle_info: dict,
    batch_index: int = 0,
) -> dict:
    del bundle_info
    env = isolated_env(extract_root)
    env["PAIRED_LEXICON"] = str(lexicon_path)
    env["PAIRED_OPENING"] = str(opening_path)
    env["PAIRED_WARMUP"] = str(WARMUP_REPS)
    env["PAIRED_TIMED"] = str(TIMED_REPS)
    env["PAIRED_ROLE"] = role
    env["PAIRED_BATCH"] = str(batch_index)
    result = subprocess.run(
        [str(python), "-c", MOVEGEN_WORKER],
        cwd=str(extract_root),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(
            f"{role} movegen failed: exit {result.returncode}: {result.stderr or result.stdout}"
        )
    try:
        payload = json.loads(result.stdout.strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError) as exc:
        raise SystemExit(f"{role} movegen failed: missing JSON metrics") from exc
    require_movegen_metrics(payload)
    return payload


def run_isolated_match(
    *,
    python: Path,
    extract_root: Path,
    role: str,
    base_seed: int,
    games: int,
    lexicon_path: Path,
    panel_json: Path,
    overwrite: bool,
    bundle_info: dict,
    search_rollout_depth: int = DEFAULT_SEARCH_ROLLOUT_DEPTH,
) -> dict:
    expected_native_sha256 = str((bundle_info or {}).get("native_sha256") or "")
    if not expected_native_sha256:
        raise SystemExit(f"{role} match failed: bundle native sha256 missing")
    isolation_path = extract_root / ".paired_match_isolation.json"
    env = isolated_env(extract_root)
    env["PAIRED_NATIVE_SHA256"] = expected_native_sha256
    env["PAIRED_ISOLATION_JSON"] = str(isolation_path)
    cmd = [
        str(python),
        "-c",
        MATCH_WORKER,
        *match_eval_cli_args(
            games=games,
            base_seed=base_seed,
            lexicon_path=lexicon_path,
            panel_json=panel_json,
            overwrite=overwrite,
            search_rollout_depth=search_rollout_depth,
        ),
    ]
    result = subprocess.run(
        cmd,
        cwd=str(extract_root),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(
            f"{role} match failed: exit {result.returncode}: {result.stderr or result.stdout}"
        )
    if not panel_json.is_file():
        raise SystemExit(f"{role} match failed: panel JSON was not written")
    try:
        report = json.loads(panel_json.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"{role} match failed: malformed panel JSON") from exc
    try:
        isolation = json.loads(isolation_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"{role} match isolation failed: metadata missing") from exc
    cleaned = require_match_isolation(
        isolation,
        extract_root=extract_root,
        expected_native_sha256=expected_native_sha256,
    )
    report.update(cleaned)
    return report


def require_movegen_metrics(payload: dict) -> float:
    rate = payload.get("legal_plays_per_sec") if isinstance(payload, dict) else None
    if not isinstance(rate, (int, float)) or not (rate > 0):
        raise SystemExit("moves/sec leg failed: missing or non-positive legal_plays_per_sec")
    return float(rate)


def movegen_ratio(candidate_rate: float, baseline_rate: float) -> float:
    if not (baseline_rate > 0) or not (candidate_rate > 0):
        raise SystemExit("moves/sec ratio failed: missing or non-positive legal_plays_per_sec")
    return float(candidate_rate) / float(baseline_rate)


def movegen_batch_first_role(batch_index: int) -> str:
    return "baseline" if batch_index % 2 == 0 else "candidate"


def summarize_paired_movegen_batches(batches: list[dict]) -> dict:
    if not isinstance(batches, list) or len(batches) != MOVEGEN_BATCHES:
        raise SystemExit(
            f"moves/sec batches failed: expected {MOVEGEN_BATCHES} paired batches, "
            f"got {0 if not isinstance(batches, list) else len(batches)}"
        )
    baseline_rates: list[float] = []
    candidate_rates: list[float] = []
    ratios: list[float] = []
    log_ratios: list[float] = []
    deltas: list[float] = []
    orders: list[str] = []
    cleaned: list[dict] = []
    for index, row in enumerate(batches):
        if not isinstance(row, dict):
            raise SystemExit(f"moves/sec batches failed: malformed batch {index}")
        expected_first = movegen_batch_first_role(index)
        first_role = str(row.get("first_role") or "")
        if first_role != expected_first:
            raise SystemExit(
                f"moves/sec batches failed: batch {index} order {first_role!r} "
                f"!= expected {expected_first!r}"
            )
        baseline_payload = row.get("baseline")
        candidate_payload = row.get("candidate")
        baseline_rate = require_movegen_metrics(
            baseline_payload if isinstance(baseline_payload, dict) else {}
        )
        candidate_rate = require_movegen_metrics(
            candidate_payload if isinstance(candidate_payload, dict) else {}
        )
        ratio = movegen_ratio(candidate_rate, baseline_rate)
        baseline_rates.append(baseline_rate)
        candidate_rates.append(candidate_rate)
        ratios.append(ratio)
        log_ratios.append(math.log(ratio))
        deltas.append(candidate_rate - baseline_rate)
        orders.append(first_role)
        cleaned.append(
            {
                "batch_index": index,
                "first_role": first_role,
                "baseline_legal_plays_per_sec": baseline_rate,
                "candidate_legal_plays_per_sec": candidate_rate,
                "candidate_over_baseline_ratio": ratio,
                "delta_legal_plays_per_sec": candidate_rate - baseline_rate,
                "baseline": baseline_payload,
                "candidate": candidate_payload,
            }
        )
    log_ci = mean_ci95(log_ratios)
    delta_ci = mean_ci95(deltas)
    baseline_mean = float(math.fsum(baseline_rates) / len(baseline_rates))
    candidate_mean = float(math.fsum(candidate_rates) / len(candidate_rates))
    return {
        "position": "after_one_greedy_opening",
        "warmup_reps": WARMUP_REPS,
        "timed_reps": TIMED_REPS,
        "timed_reps_per_batch": TIMED_REPS,
        "batch_count": MOVEGEN_BATCHES,
        "batch_order_rule": "even batches baseline then candidate; odd batches candidate then baseline",
        "first_role_per_batch": orders,
        "baseline_legal_plays_per_sec_per_batch": baseline_rates,
        "candidate_legal_plays_per_sec_per_batch": candidate_rates,
        "candidate_over_baseline_ratio_per_batch": ratios,
        "baseline_legal_plays_per_sec": baseline_mean,
        "candidate_legal_plays_per_sec": candidate_mean,
        "candidate_over_baseline_ratio": math.exp(log_ci["mean"]),
        "ratio_log": log_ci,
        "ratio_ci95": [math.exp(log_ci["ci95"][0]), math.exp(log_ci["ci95"][1])],
        "arithmetic_delta": delta_ci,
        "ci_method": MOVEGEN_CI_METHOD,
        "timed_excludes_warmup_and_startup": True,
        "batches": cleaned,
        "baseline": cleaned[0]["baseline"],
        "candidate": cleaned[0]["candidate"],
    }


def run_paired_movegen_batches(
    *,
    python: Path,
    baseline_extract: Path,
    candidate_extract: Path,
    lexicon_path: Path,
    opening_path: Path,
    baseline_info: dict,
    candidate_info: dict,
) -> dict:
    batches: list[dict] = []
    for batch_index in range(MOVEGEN_BATCHES):
        first_role = movegen_batch_first_role(batch_index)
        kwargs_base = dict(
            python=python,
            extract_root=baseline_extract,
            role="baseline",
            lexicon_path=lexicon_path,
            opening_path=opening_path,
            bundle_info=baseline_info,
            batch_index=batch_index,
        )
        kwargs_cand = dict(
            python=python,
            extract_root=candidate_extract,
            role="candidate",
            lexicon_path=lexicon_path,
            opening_path=opening_path,
            bundle_info=candidate_info,
            batch_index=batch_index,
        )
        if first_role == "baseline":
            baseline_payload = run_isolated_movegen(**kwargs_base)
            candidate_payload = run_isolated_movegen(**kwargs_cand)
        else:
            candidate_payload = run_isolated_movegen(**kwargs_cand)
            baseline_payload = run_isolated_movegen(**kwargs_base)
        batches.append(
            {
                "batch_index": batch_index,
                "first_role": first_role,
                "baseline": baseline_payload,
                "candidate": candidate_payload,
            }
        )
    return summarize_paired_movegen_batches(batches)


def reinvoke_under_mitsake_venv(argv: list[str] | None) -> int:
    python = venv_python()
    if not python.is_file():
        print(f"mitsake venv python not found: {python}", file=sys.stderr)
        return 2
    forwarded = sys.argv[1:] if argv is None else argv
    cmd = [str(python), str(Path(__file__).resolve()), *forwarded]
    return int(subprocess.call(cmd))


def _row_completed(row: dict) -> bool:
    if "completed" in row:
        return bool(row["completed"]) and not bool(row.get("truncated"))
    return (not bool(row.get("truncated"))) and str(row.get("end_reason") or "") not in {"", "turn_limit"}


def validate_arm_games(panel: dict, *, base_seed: int, games: int) -> list[dict]:
    details = panel.get("games_detail")
    if not isinstance(details, list) or len(details) != games:
        raise SystemExit("match leg failed: games_detail missing or wrong length")
    expected_seeds = root.panel_game_seeds(base_seed, games)
    cleaned: list[dict] = []
    for index, row in enumerate(details):
        if not isinstance(row, dict):
            raise SystemExit(f"match leg failed: malformed game row {index}")
        if "pairing_key" not in row:
            raise SystemExit(f"match leg failed: pairing_key missing on game {index}")
        if "seed" not in row:
            raise SystemExit(f"match leg failed: seed missing on game {index}")
        if "wall_seconds" not in row:
            raise SystemExit(f"match leg failed: wall_seconds missing on game {index}")
        seed = int(row["seed"])
        pairing_key = int(row["pairing_key"])
        expected = expected_seeds[index]
        if seed != expected:
            raise SystemExit(f"match leg failed: seed {seed} != expected {expected} at index {index}")
        if pairing_key != seed:
            raise SystemExit(f"match leg failed: pairing_key {pairing_key} != seed {seed}")
        starter = row.get("agent_a_starts")
        expected_starter = index % 2 == 0
        if starter != expected_starter:
            raise SystemExit(
                f"match leg failed: starter mismatch at index {index}: "
                f"agent_a_starts={starter} expected {expected_starter}"
            )
        if not _row_completed(row):
            raise SystemExit(f"match leg failed: game {seed} is not completed")
        wall = row.get("wall_seconds")
        if not isinstance(wall, (int, float)) or not (wall > 0):
            raise SystemExit(f"match leg failed: non-positive wall_seconds on game {seed}")
        for field in ("outcome_a", "spread_a"):
            if field not in row or row[field] is None:
                raise SystemExit(f"match leg failed: {field} missing on game {seed}")
        cleaned.append(row)
    if int(panel.get("truncated_games") or 0) != 0:
        raise SystemExit("match leg failed: truncated games are not completed")
    return cleaned


def pair_and_summarize(
    baseline_panel: dict,
    candidate_panel: dict,
    *,
    base_seed: int,
    games: int,
    search_rollout_depth: int = DEFAULT_SEARCH_ROLLOUT_DEPTH,
) -> dict:
    validate_panel_metadata(baseline_panel, games=games, search_rollout_depth=search_rollout_depth)
    validate_panel_metadata(candidate_panel, games=games, search_rollout_depth=search_rollout_depth)
    baseline_rows = validate_arm_games(baseline_panel, base_seed=base_seed, games=games)
    candidate_rows = validate_arm_games(candidate_panel, base_seed=base_seed, games=games)
    by_key_b = {int(row["pairing_key"]): row for row in baseline_rows}
    by_key_c = {int(row["pairing_key"]): row for row in candidate_rows}
    if set(by_key_b) != set(by_key_c):
        raise SystemExit("pair failed: baseline and candidate pairing_key sets differ")
    paired_rows = []
    outcome_deltas = []
    spread_deltas = []
    wall_deltas = []
    wall_ratios = []
    for seed in root.panel_game_seeds(base_seed, games):
        left = by_key_b[seed]
        right = by_key_c[seed]
        if int(left["seed"]) != int(right["seed"]) or int(left["pairing_key"]) != int(right["pairing_key"]):
            raise SystemExit(f"pair failed: seed/pairing_key mismatch around {seed}")
        if left["agent_a_starts"] != right["agent_a_starts"]:
            raise SystemExit(f"pair failed: starter schedule mismatch on seed {seed}")
        outcome_delta = float(right["outcome_a"]) - float(left["outcome_a"])
        spread_delta = float(right["spread_a"]) - float(left["spread_a"])
        wall_delta = float(right["wall_seconds"]) - float(left["wall_seconds"])
        wall_ratio = float(right["wall_seconds"]) / float(left["wall_seconds"])
        outcome_deltas.append(outcome_delta)
        spread_deltas.append(spread_delta)
        wall_deltas.append(wall_delta)
        wall_ratios.append(wall_ratio)
        paired_rows.append(
            {
                "seed": seed,
                "pairing_key": seed,
                "index": int(left["index"]),
                "agent_a_starts": bool(left["agent_a_starts"]),
                "baseline": {
                    "outcome_a": left["outcome_a"],
                    "spread_a": left["spread_a"],
                    "wall_seconds": left["wall_seconds"],
                    "completed": True,
                },
                "candidate": {
                    "outcome_a": right["outcome_a"],
                    "spread_a": right["spread_a"],
                    "wall_seconds": right["wall_seconds"],
                    "completed": True,
                },
                "outcome_delta": outcome_delta,
                "spread_delta": spread_delta,
                "wall_delta": wall_delta,
                "wall_ratio": wall_ratio,
            }
        )
    log_ratios = [math.log(ratio) for ratio in wall_ratios]
    log_ci = mean_ci95(log_ratios)
    return {
        "n_pairs": games,
        "paired_rows": paired_rows,
        "outcome_delta": mean_ci95(outcome_deltas),
        "score_rate_delta": mean_ci95(outcome_deltas),
        "spread_delta": mean_ci95(spread_deltas),
        "wall_delta": mean_ci95(wall_deltas),
        "wall_ratio": {
            "geometric_mean": math.exp(log_ci["mean"]),
            "ci95": [math.exp(log_ci["ci95"][0]), math.exp(log_ci["ci95"][1])],
            "log": log_ci,
            "arithmetic_mean": mean_ci95(wall_ratios),
        },
        "ci_method": CI_METHOD,
    }


def _package_files(root_dir: Path) -> list[Path]:
    files = []
    for path in sorted(root_dir.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        files.append(path)
    return files


_SHA256_HEX_CHARS = frozenset("0123456789abcdef")
_NATIVE_SOURCE_NAME_BLOCKLIST = frozenset({"cargo.toml", "cargo.lock", "build.rs"})
_NATIVE_SOURCE_OPTIONAL_RELATIVE = (
    "scrabble_native/Cargo.toml",
    "scrabble_native/Cargo.lock",
    "scrabble_native/build.rs",
    "pyproject.toml",
)


def _is_sha256_hex(value: str) -> bool:
    return len(value) == 64 and all(ch in _SHA256_HEX_CHARS for ch in value)


def snapshot_zip_entry_forbidden_reason(arc: str) -> str | None:
    """Refuse venv, lexicon *data*, and native source/assets in the zip.

    Python source such as ``scrabble_engine/lexicon.py`` is allowed. Directory
    components ``lexicons/`` and ``.venv`` are not.
    """
    posix = _posix_arcname(arc)
    parts = [part.lower() for part in posix.split("/") if part and part != "."]
    if ".venv" in parts:
        return "venv"
    if "lexicons" in parts:
        return "lexicon data"
    name = Path(posix).name.lower()
    if name.endswith(".rs") or name in _NATIVE_SOURCE_NAME_BLOCKLIST:
        return "native source"
    return None


def native_source_tree_digest(records: list[dict]) -> str:
    hasher = hashlib.sha256()
    for rec in sorted(records, key=lambda item: str(item["path"])):
        hasher.update(_posix_arcname(str(rec["path"])).encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(str(rec["sha256"]).encode("ascii"))
        hasher.update(b"\0")
        hasher.update(str(int(rec["size"])).encode("ascii"))
        hasher.update(b"\n")
    return hasher.hexdigest()


def collect_native_source_inputs(engine_root: Path) -> list[dict]:
    """Hash native/maturin source inputs. Never copies those files into a bundle."""
    engine_root = engine_root.resolve()
    paths: list[Path] = []
    src_root = engine_root / "scrabble_native" / "src"
    if src_root.is_dir():
        paths.extend(path for path in src_root.rglob("*.rs") if path.is_file())
    for relative in _NATIVE_SOURCE_OPTIONAL_RELATIVE:
        path = engine_root / relative
        if path.is_file():
            paths.append(path)
    seen: set[Path] = set()
    records: list[dict] = []
    for path in paths:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        rel = resolved.relative_to(engine_root).as_posix()
        data = resolved.read_bytes()
        stat = resolved.stat()
        records.append(
            {
                "path": rel,
                "sha256": sha256_bytes(data),
                "size": stat.st_size,
                "mtime_ns": stat.st_mtime_ns,
            }
        )
    records.sort(key=lambda item: item["path"])
    return records


def parse_native_source_provenance(manifest: dict) -> dict:
    has_inputs = "native_source_inputs" in manifest
    has_digest = "native_source_tree_digest" in manifest
    if not has_inputs and not has_digest:
        return {
            "source_attribution": "unproven",
            "native_source_inputs": None,
            "native_source_tree_digest": None,
        }
    records = manifest.get("native_source_inputs")
    if not isinstance(records, list):
        raise SystemExit("native_source_inputs must be a list when present")
    parsed: list[dict] = []
    seen_paths: set[str] = set()
    for rec in records:
        if not isinstance(rec, dict):
            raise SystemExit("native_source_inputs entries must be objects")
        path = _posix_arcname(str(rec.get("path") or ""))
        if not path or _is_unsafe_arcname(path):
            raise SystemExit(f"invalid native source path: {path!r}")
        sha = str(rec.get("sha256") or "").lower()
        if not _is_sha256_hex(sha):
            raise SystemExit(f"invalid native source sha256 for {path}")
        size = rec.get("size")
        mtime_ns = rec.get("mtime_ns")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise SystemExit(f"invalid native source size for {path}")
        if isinstance(mtime_ns, bool) or not isinstance(mtime_ns, int) or mtime_ns < 0:
            raise SystemExit(f"invalid native source mtime_ns for {path}")
        if path in seen_paths:
            raise SystemExit(f"duplicate native source path: {path}")
        seen_paths.add(path)
        parsed.append(
            {
                "path": path,
                "sha256": sha,
                "size": size,
                "mtime_ns": mtime_ns,
            }
        )
    expected = native_source_tree_digest(parsed)
    digest = str(manifest.get("native_source_tree_digest") or "")
    if digest != expected:
        raise SystemExit(
            f"native_source_tree_digest mismatch: expected {expected}, got {digest or 'missing'}"
        )
    return {
        "source_attribution": "recorded",
        "native_source_inputs": parsed,
        "native_source_tree_digest": digest,
    }


def _source_input_sha_by_path(records: list[dict] | None) -> dict[str, str] | None:
    if records is None:
        return None
    return {str(item["path"]): str(item["sha256"]) for item in records}


def snapshot_current_engine_bundle(
    output_zip: Path,
    *,
    engine_root: Path | None = None,
    native_package_dir: Path | None = None,
    overwrite: bool = False,
) -> tuple[Path, dict]:
    engine_root = engine_root or ENGINE_ROOT
    python_pkg = engine_root / "scrabble_engine"
    if not python_pkg.is_dir():
        raise SystemExit(f"scrabble_engine package missing: {python_pkg}")
    if native_package_dir is None:
        try:
            import scrabble_native
        except ImportError as exc:
            raise SystemExit("scrabble_native is not importable for snapshot") from exc
        native_package_dir = Path(scrabble_native.__file__).resolve().parent
    if not native_package_dir.is_dir():
        raise SystemExit(f"native package dir missing: {native_package_dir}")
    root.refuse_overwrite(output_zip, overwrite=overwrite)
    sidecar = sidecar_path(output_zip)
    root.refuse_overwrite(sidecar, overwrite=overwrite)
    entries: list[tuple[str, bytes, dict]] = []
    for path in _package_files(python_pkg):
        rel = path.relative_to(python_pkg).as_posix()
        arc = f"scrabble_engine/{rel}"
        data = path.read_bytes()
        entries.append(
            (
                arc,
                data,
                {
                    "sha256": sha256_bytes(data),
                    "size_bytes": len(data),
                    "source_path": str(path),
                },
            )
        )
    native_sha = None
    native_arc = ""
    native_count = 0
    for path in _package_files(native_package_dir):
        rel = path.relative_to(native_package_dir).as_posix()
        arc = f"scrabble_native/{rel}"
        data = path.read_bytes()
        digest = sha256_bytes(data)
        if path.suffix in {".pyd", ".so"}:
            native_count += 1
            native_sha = digest
            native_arc = arc
        entries.append(
            (
                arc,
                data,
                {
                    "sha256": digest,
                    "size_bytes": len(data),
                    "source_path": str(path),
                },
            )
        )
    if native_count != 1 or not native_arc or not native_sha:
        raise SystemExit(
            f"snapshot refused: exactly one native extension (.pyd/.so) is required; found {native_count}"
        )
    forbidden = [
        (arc, snapshot_zip_entry_forbidden_reason(arc))
        for arc, _data, _meta in entries
    ]
    blocked = [(arc, reason) for arc, reason in forbidden if reason]
    if blocked:
        details = ", ".join(f"{arc} ({reason})" for arc, reason in blocked)
        raise SystemExit(f"snapshot refused: lexicon data, venv, or native source would be copied: {details}")
    native_source_inputs = collect_native_source_inputs(engine_root)
    source_digest = native_source_tree_digest(native_source_inputs)
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    buffer = io.BytesIO()
    files_meta = {}
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arc, data, meta in entries:
            zf.writestr(arc, data)
            files_meta[arc] = meta
    raw = buffer.getvalue()
    output_zip.write_bytes(raw)
    identity = root.worktree_identity(REPO_ROOT)
    lexicon_hash = file_sha256(LEXICON_NWL23) if LEXICON_NWL23.is_file() else None
    manifest = {
        "bundle_zip_path": str(output_zip),
        "bundle_zip_sha256": sha256_bytes(raw),
        "bundle_zip_size_bytes": len(raw),
        "identity_confidence": "snapshot of currently tested package/native; not a match arm",
        "exact_four_game_arm_claimed": False,
        "files": files_meta,
        "native": {
            "extension_arcname": native_arc,
            "sha256": native_sha,
            "abi": parse_extension_abi(native_arc) if native_arc else None,
            "platform": sysconfig.get_platform(),
            "soabi": sysconfig.get_config_var("SOABI"),
            "ext_suffix": sysconfig.get_config_var("EXT_SUFFIX"),
        },
        "lexicon": {
            "copied_into_bundle": False,
            "identifier": "nwl23",
            "sha256": lexicon_hash,
            "note": "hash only; lexicon contents are not in this bundle",
        },
        "native_source_inputs": native_source_inputs,
        "native_source_tree_digest": source_digest,
        "native_source_copied_into_bundle": False,
        "excluded": ["venv", "lexicon contents", "native source/assets", "secrets", "game outcomes"],
        "patch_sha256": identity.get("patch_sha256"),
        "git_revision": identity.get("git_revision"),
        "status_porcelain": identity.get("status_porcelain"),
    }
    sidecar.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return sidecar, manifest


def _require_fresh_block(base_seed: int, games: int) -> None:
    if any(seed in CONSUMED_PRELIMINARY_SEEDS for seed in root.panel_game_seeds(base_seed, games)):
        raise SystemExit("seed block overlaps consumed 20298311-20298314; reuse is forbidden")
    err = root.seed_block_error(
        base_seed,
        games,
        registry_path=SEED_REGISTRY,
        experiments_dir=EXPERIMENTS_DIR,
        overwrite=False,
    )
    if err:
        raise SystemExit(err)


def _arm_config(search_rollout_depth: int = DEFAULT_SEARCH_ROLLOUT_DEPTH) -> dict:
    return {
        "lexicon": "nwl23",
        "endgame_mode": "wespa_double",
        "candidates": CHAMPION_CANDIDATES,
        "trials": CHAMPION_TRIALS,
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_rollout_depth": int(search_rollout_depth),
        "search_engine": SEARCH_ENGINE,
        "native_movegen": True,
        "opponent": "frozen heuristic",
        "starter_schedule": "alternate; A starts on even game index",
        "same_base_seed_both_arms": True,
        "parallel_processes": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Paired isolated-bundle heuristic pre-screen. Not Macondo, not promotion. "
            "Both arms share one fresh RESERVED_NOT_INVOKED seed block."
        )
    )
    parser.add_argument("--baseline-bundle", type=Path, help="pinned baseline engine zip")
    parser.add_argument("--candidate-bundle", type=Path, help="pinned candidate engine zip")
    parser.add_argument("--base-seed", type=int, help="first game seed; required for a run, no default")
    parser.add_argument(
        "--games",
        type=int,
        help=f"game count; required, no default, minimum {MIN_PAIRED_GAMES}",
    )
    parser.add_argument("--lexicon", type=Path, default=None)
    parser.add_argument("--opening", type=Path, default=None)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace existing paired JSON for a fresh reserved block; never reuses seeds",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="validate bundles, seed lifecycle, and paths without invoking arms",
    )
    parser.add_argument(
        "--snapshot-candidate",
        type=Path,
        help="write a candidate zip from the currently tested package/native and exit",
    )
    args = parser.parse_args(argv)

    if not args.validate_only and not running_under_mitsake_venv():
        return reinvoke_under_mitsake_venv(argv)

    if args.snapshot_candidate is not None and args.baseline_bundle is None:
        snapshot_current_engine_bundle(args.snapshot_candidate, overwrite=args.overwrite)
        return 0

    if args.baseline_bundle is None or args.candidate_bundle is None:
        parser.error("--baseline-bundle and --candidate-bundle are required")
    if args.base_seed is None or args.games is None:
        parser.error("--base-seed and --games are required (no defaults)")
    if args.games < MIN_PAIRED_GAMES:
        raise SystemExit(f"games must be at least {MIN_PAIRED_GAMES} for a paired pre-screen")

    if not running_under_mitsake_venv():
        return reinvoke_under_mitsake_venv(argv)

    lexicon = (args.lexicon or LEXICON_NWL23).resolve()
    opening = (args.opening or OPENING_PATH).resolve()
    if not lexicon.is_file():
        raise SystemExit(f"lexicon not found: {lexicon}")
    if not opening.is_file():
        raise SystemExit(f"frozen opening not found: {opening}")

    baseline_info = validate_engine_bundle(args.baseline_bundle)
    candidate_info = validate_engine_bundle(args.candidate_bundle)
    bundle_comparison = require_native_only_bundle_delta(baseline_info, candidate_info)
    _require_fresh_block(args.base_seed, args.games)
    paths = paired_artifact_paths(EXPERIMENTS_DIR, args.base_seed, args.games)
    for path in paths.values():
        root.refuse_overwrite(path, overwrite=args.overwrite)

    if args.validate_only:
        print(
            json.dumps(
                {
                    "ok": True,
                    "validate_only": True,
                    "base_seed": args.base_seed,
                    "games": args.games,
                    "game_seeds": root.panel_game_seeds(args.base_seed, args.games),
                    "same_seed_pairing": True,
                    "artifact_paths": {key: str(value) for key, value in paths.items()},
                    "baseline_bundle": baseline_info,
                    "candidate_bundle": candidate_info,
                    "bundle_comparison": bundle_comparison,
                    "screen_kind": SCREEN_KIND,
                    "baseline_identity": BASELINE_BUNDLE_IDENTITY,
                },
                indent=2,
            )
        )
        return 0

    python = venv_python()
    if not python.is_file():
        raise SystemExit(f"mitsake venv python not found: {python}")

    identity = root.worktree_identity(REPO_ROOT)
    lexicon_hash = file_sha256(lexicon)
    root.mark_lifecycle_row_status(
        SEED_REGISTRY,
        base_seed=args.base_seed,
        games=args.games,
        from_status=root.RESERVED_STATUS,
        to_status=root.INVOKED_STATUS,
    )
    rollout_depth = DEFAULT_SEARCH_ROLLOUT_DEPTH
    with tempfile.TemporaryDirectory(prefix="paired-engine-") as tmp:
        tmp_root = Path(tmp)
        baseline_extract = safe_extract_bundle(args.baseline_bundle.resolve(), tmp_root / "baseline")
        candidate_extract = safe_extract_bundle(args.candidate_bundle.resolve(), tmp_root / "candidate")
        movegen = run_paired_movegen_batches(
            python=python,
            baseline_extract=baseline_extract,
            candidate_extract=candidate_extract,
            lexicon_path=lexicon,
            opening_path=opening,
            baseline_info=baseline_info,
            candidate_info=candidate_info,
        )
        baseline_panel = run_isolated_match(
            python=python,
            extract_root=baseline_extract,
            role="baseline",
            base_seed=args.base_seed,
            games=args.games,
            lexicon_path=lexicon,
            panel_json=paths["baseline_panel"],
            overwrite=args.overwrite,
            bundle_info=baseline_info,
            search_rollout_depth=rollout_depth,
        )
        candidate_panel = run_isolated_match(
            python=python,
            extract_root=candidate_extract,
            role="candidate",
            base_seed=args.base_seed,
            games=args.games,
            lexicon_path=lexicon,
            panel_json=paths["candidate_panel"],
            overwrite=args.overwrite,
            bundle_info=candidate_info,
            search_rollout_depth=rollout_depth,
        )

    paired = pair_and_summarize(
        baseline_panel,
        candidate_panel,
        base_seed=args.base_seed,
        games=args.games,
        search_rollout_depth=rollout_depth,
    )
    report = {
        "screen_kind": SCREEN_KIND,
        "claim": "internal heuristic pre-screen only; not Macondo; not promotion; not a keep/revert Macondo win-rate",
        "promotion": False,
        "opponent_is_macondo": False,
        "Win Rate vs. Baseline/Macondo": MACONDO_SKIP_REASON,
        "opponent": opponent_label(rollout_depth),
        "four_game_root_result": "preliminary only; seeds 20298311-20298314 consumed and never reused",
        "baseline_bundle_identity": BASELINE_BUNDLE_IDENTITY,
        "config": _arm_config(search_rollout_depth=rollout_depth),
        "cli": {
            "base_seed": args.base_seed,
            "games": args.games,
            "search_rollout_depth": rollout_depth,
        },
        "seeds": {
            "base_seed": args.base_seed,
            "games": args.games,
            "game_seeds": root.panel_game_seeds(args.base_seed, args.games),
            "same_seed_both_arms": True,
        },
        "lexicon": {
            "path": str(lexicon),
            "sha256": lexicon_hash,
            "copied_into_bundle": False,
        },
        "opening_path": str(opening),
        "git_revision": identity.get("git_revision"),
        "dirty_tree": identity.get("dirty"),
        "patch_sha256": identity.get("patch_sha256"),
        "status_porcelain": identity.get("status_porcelain"),
        "baseline_bundle": baseline_info,
        "candidate_bundle": candidate_info,
        "bundle_comparison": bundle_comparison,
        "movegen": movegen,
        "baseline_panel_path": str(paths["baseline_panel"]),
        "candidate_panel_path": str(paths["candidate_panel"]),
        "baseline_match_isolation": match_isolation_from_panel(baseline_panel),
        "candidate_match_isolation": match_isolation_from_panel(candidate_panel),
        "paired": paired,
        "ci_method": CI_METHOD,
        "artifact_path": str(paths["summary"]),
        "python": str(python),
        "same_interpreter_both_arms": True,
    }
    root.write_artifact(paths["summary"], report, overwrite=args.overwrite)
    root.mark_lifecycle_row_status(
        SEED_REGISTRY,
        base_seed=args.base_seed,
        games=args.games,
        from_status=root.INVOKED_STATUS,
        to_status=root.CONSUMED_STATUS,
    )
    print(json.dumps(
        {
            "screen_kind": SCREEN_KIND,
            "Moves/Sec baseline": movegen["baseline_legal_plays_per_sec"],
            "Moves/Sec candidate": movegen["candidate_legal_plays_per_sec"],
            "Moves/Sec candidate/baseline": movegen["candidate_over_baseline_ratio"],
            "Moves/Sec candidate/baseline ci95": movegen["ratio_ci95"],
            "Moves/Sec arithmetic_delta": movegen["arithmetic_delta"],
            "Moves/Sec batch_count": movegen["batch_count"],
            "paired_score_rate_delta": paired["score_rate_delta"],
            "paired_spread_delta": paired["spread_delta"],
            "Win Rate vs. Baseline/Macondo": MACONDO_SKIP_REASON,
            "artifact_path": str(paths["summary"]),
        },
        indent=2,
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
