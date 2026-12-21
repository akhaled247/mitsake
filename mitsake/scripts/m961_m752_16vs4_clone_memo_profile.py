"""Gated M-961 M752 16-vs-4 clone-memo recovery diagnostic.

Reuses M-960 protocol helpers without mutating that file. Diagnostic clones
share the original lexicon via copy.deepcopy memo. Default: refuse execute.
--validate-only records hashes/host/seed exclusion without SearchAgent.choose
or result JSONL. --execute runs the frozen profile.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import psutil

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))

from scripts import m960_m752_16vs4_broader_cohort_profile as m960

CHECKPOINT_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints"
PREREG = CHECKPOINT_DIR / "2026-12-10-m961-m752-16vs4-clone-memo-preregistration.md"
JSONL_OUT = CHECKPOINT_DIR / "2026-12-10-m961-m752-16vs4-clone-memo-profile.jsonl"
JSON_OUT = CHECKPOINT_DIR / "2026-12-10-m961-m752-16vs4-clone-memo-profile.json"
M960_JSONL = m960.JSONL_OUT
M960_JSON = m960.JSON_OUT
LEXICON_PATH = m960.LEXICON_PATH

EXPERIMENT_ID = "M-961"
WORD_COUNT = m960.WORD_COUNT
FIXTURE_SEEDS = tuple(range(96100101, 96100121))
N_REPEATS = m960.N_REPEATS
CONTROL_WORKERS = m960.CONTROL_WORKERS
TREATMENT_WORKERS = m960.TREATMENT_WORKERS
SEARCH_RNG_XOR = m960.SEARCH_RNG_XOR
MAX_CHOOSE_WALL_S = m960.MAX_CHOOSE_WALL_S
MAX_AGGREGATE_S = m960.MAX_AGGREGATE_S
TIMED_CALLS_COMPLETE = m960.TIMED_CALLS_COMPLETE

FORBIDDEN_FIXTURE_SEEDS = frozenset(m960.FORBIDDEN_FIXTURE_SEEDS) | frozenset(
    range(96000101, 96000121)
)
FORBIDDEN_OFFICIAL_SEEDS = m960.FORBIDDEN_OFFICIAL_SEEDS

HASH_PATHS = (
    PREREG,
    Path(__file__).resolve(),
    PACKAGE / "scripts" / "m960_m752_16vs4_broader_cohort_profile.py",
    PACKAGE / "scripts" / "m752_parallel_worker_bench.py",
    PACKAGE / "scrabble_engine" / "agents.py",
    PACKAGE / "scrabble_engine" / "native_bridge.py",
    PACKAGE / "scrabble_native" / "src" / "search.rs",
    LEXICON_PATH,
)

fixture_game = m960.fixture_game
eligibility_ok = m960.eligibility_ok
arm_order = m960.arm_order
persistable_arm = m960.persistable_arm
pair_integrity = m960.pair_integrity
summarize = m960.summarize
append_jsonl = m960.append_jsonl
sha256_file = m960.sha256_file
native_pyd_path = m960.native_pyd_path
git_head_and_dirty = m960.git_head_and_dirty
host_payload = m960.host_payload
process_cpu_seconds = m960.process_cpu_seconds


def clone_game(game):
    return copy.deepcopy(game, {id(game.lexicon): game.lexicon})


def legal_move(game, move) -> bool:
    clone = clone_game(game)
    try:
        clone.apply(move)
    except Exception:
        return False
    return True


def seed_exclusion_errors(seeds: tuple[int, ...] = FIXTURE_SEEDS) -> list[str]:
    errors: list[str] = []
    expected = tuple(range(96100101, 96100121))
    if seeds != expected:
        errors.append("fixture seed list is not 96100101-96100120 inclusive")
    if len(seeds) != 20:
        errors.append("fixture seed count is not 20")
    overlap_forbidden = sorted(set(seeds) & FORBIDDEN_FIXTURE_SEEDS)
    if overlap_forbidden:
        errors.append(f"forbidden fixture reuse: {overlap_forbidden}")
    overlap_official = sorted(set(seeds) & FORBIDDEN_OFFICIAL_SEEDS)
    if overlap_official:
        errors.append(f"official/retired seed reuse: {overlap_official}")
    if 20299175 in seeds:
        errors.append("official seed 20299175 used")
    return errors


def files_sha256() -> dict[str, str]:
    payload: dict[str, str] = {}
    for path in HASH_PATHS:
        rel = str(path.relative_to(REPO))
        if not path.is_file():
            payload[rel] = "MISSING"
            continue
        payload[rel] = sha256_file(path)
    pyd = native_pyd_path()
    if pyd is not None:
        payload[str(pyd.relative_to(REPO))] = sha256_file(pyd)
    else:
        payload["native_pyd"] = "ABSENT"
    return payload


def provenance() -> dict:
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "git_head": head,
        "git_dirty": dirty,
        "host": host_payload(),
        "files_sha256": files_sha256(),
        "fixture_seeds": list(FIXTURE_SEEDS),
        "seed_exclusion_errors": seed_exclusion_errors(),
        "invoked": False,
        "official_seed_20299175_used": False,
        "m960_jsonl_untouched_sha256": (
            sha256_file(M960_JSONL) if M960_JSONL.is_file() else "ABSENT"
        ),
    }


def validate_only() -> dict:
    from scrabble_engine.lexicon import get_cached_lexicon

    errors = seed_exclusion_errors()
    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    word_count = len(lex)
    if word_count != WORD_COUNT:
        errors.append(f"lexicon word count {word_count} != {WORD_COUNT}")
    host = host_payload()
    logical = host["logical_cpus"]
    if logical is None or int(logical) < 16:
        errors.append(f"logical CPUs {logical} < 16")
    payload = provenance()
    payload.update(
        {
            "validate_only": True,
            "wrote_artifacts": False,
            "choose_invoked": False,
            "lexicon_word_count": word_count,
            "integrity_ready": not errors,
            "errors": errors,
        }
    )
    return payload


def run_arm(game, seed: int, workers: int) -> dict:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import notation

    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(workers)
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        search_parallel_root_policy="legacy_fixed",
    )
    view = game.public_view(game.turn)
    proc = psutil.Process()
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    psutil_start = process_cpu_seconds(proc)
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    cpu = time.process_time() - cpu_start
    psutil_cpu = process_cpu_seconds(proc) - psutil_start
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")
    notation_text = notation(view.board, move)
    return {
        "requested_workers": workers,
        "observed_worker_slots": len(stats.parallel_worker_jobs),
        "full_trials": int(stats.depth2_trials_full),
        "fallback_trials": int(stats.depth2_trials_fallback_depth1),
        "candidate_visits": list(stats.depth2_candidate_visits),
        "move_legal": legal_move(game, move),
        "action_digest": hashlib.sha256(notation_text.encode("utf-8")).hexdigest(),
        "decision_wall_seconds": wall,
        "decision_process_cpu_seconds": cpu,
        "decision_psutil_cpu_seconds": psutil_cpu,
        "cap_hit": bool(stats.depth2_cap_hit),
        "rss_bytes_after_decision": psutil.Process().memory_info().rss,
    }


def execute() -> dict:
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie

    errors = seed_exclusion_errors()
    if errors:
        raise RuntimeError("; ".join(errors))
    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    if len(lex) != WORD_COUNT:
        raise RuntimeError(f"lexicon word count {len(lex)} != {WORD_COUNT}")
    logical = psutil.cpu_count(logical=True)
    if logical is None or int(logical) < 16:
        raise RuntimeError(f"logical CPUs {logical} < 16")
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    if JSONL_OUT.exists() or JSON_OUT.exists():
        raise RuntimeError("refusing to overwrite M-961 result files")
    if JSONL_OUT.resolve() in {M960_JSONL.resolve(), M960_JSON.resolve()} or JSON_OUT.resolve() in {
        M960_JSONL.resolve(),
        M960_JSON.resolve(),
    }:
        raise RuntimeError("refusing to write M-961 results onto M-960 paths")

    provenance_payload = provenance()
    provenance_payload["invoked"] = True
    timed_rows: list[dict] = []
    invalid_reason: str | None = None
    aggregate_start = time.perf_counter()
    _ensure_trie(lex)

    games = []
    for position_index, seed in enumerate(FIXTURE_SEEDS):
        game = fixture_game(lex, seed)
        ok, meta = eligibility_ok(game, lex)
        if not ok:
            invalid_reason = f"eligibility_fail_closed_seed_{seed}"
            JSONL_OUT.write_text(
                json.dumps(
                    {
                        "experiment_id": EXPERIMENT_ID,
                        "warmup": False,
                        "integrity_ok": False,
                        "invalid_reason": invalid_reason,
                        "eligibility": meta,
                        "fixture_seed": seed,
                        "position_index": position_index,
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            report = {
                "experiment_id": EXPERIMENT_ID,
                "classification": "fixed-public-position throughput/CPU diagnostic; no strength inference",
                "integrity": "INVALID",
                "invalid_reason": invalid_reason,
                "provenance": provenance_payload,
                "timed_calls": 0,
            }
            JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            return report
        games.append(game)

    warmup_game = games[0]
    warmup_seed = FIXTURE_SEEDS[0] ^ SEARCH_RNG_XOR
    for workers in (CONTROL_WORKERS, TREATMENT_WORKERS):
        arm = run_arm(clone_game(warmup_game), warmup_seed, workers)
        row = {
            "experiment_id": EXPERIMENT_ID,
            "warmup": True,
            "position_index": 0,
            "fixture_seed": FIXTURE_SEEDS[0],
            "repeat_index": None,
            **persistable_arm(arm),
        }
        append_jsonl(JSONL_OUT, row)

    timed_calls = 0
    for position_index, (seed, game) in enumerate(zip(FIXTURE_SEEDS, games)):
        search_seed = seed ^ SEARCH_RNG_XOR
        for repeat_index in range(N_REPEATS):
            order = arm_order(repeat_index)
            pair: dict[int, dict] = {}
            for workers in order:
                if time.perf_counter() - aggregate_start > MAX_AGGREGATE_S:
                    invalid_reason = "aggregate_wall_exceeded"
                    break
                arm = run_arm(clone_game(game), search_seed, workers)
                if arm["decision_wall_seconds"] > MAX_CHOOSE_WALL_S:
                    invalid_reason = "per_choose_wall_exceeded"
                row = {
                    "experiment_id": EXPERIMENT_ID,
                    "warmup": False,
                    "position_index": position_index,
                    "fixture_seed": seed,
                    "repeat_index": repeat_index,
                    **persistable_arm(arm),
                }
                append_jsonl(JSONL_OUT, row)
                timed_rows.append(row)
                pair[workers] = arm
                timed_calls += 1
                if invalid_reason:
                    break
            if invalid_reason:
                break
            ok, reason = pair_integrity(pair[CONTROL_WORKERS], pair[TREATMENT_WORKERS])
            if not ok:
                invalid_reason = reason
                break
        if invalid_reason:
            break

    integrity_ok = invalid_reason is None and timed_calls == TIMED_CALLS_COMPLETE
    if not integrity_ok and invalid_reason is None:
        invalid_reason = "incomplete_200"
    summary = summarize(timed_rows) if integrity_ok else None
    if integrity_ok and summary and not summary.get("throughput_support"):
        verdict = "THROUGHPUT_NOT_SUPPORTED"
        integrity_label = "PASS"
    elif integrity_ok and summary and summary.get("throughput_support"):
        verdict = "THROUGHPUT_SUPPORTED_DIAGNOSTIC_ONLY"
        integrity_label = "PASS"
    else:
        verdict = "INVALID"
        integrity_label = "INVALID"
    report = {
        "experiment_id": EXPERIMENT_ID,
        "classification": "fixed-public-position throughput/CPU diagnostic; no strength inference",
        "integrity": integrity_label,
        "invalid_reason": invalid_reason,
        "timed_calls": timed_calls,
        "verdict": verdict,
        "summary": summary,
        "provenance": provenance_payload,
        "promotion_authorized": False,
        "cannot_claim": [
            "Macondo win rate",
            "champion/default change",
            "whole-game thinking time",
            "16 workers as default",
        ],
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return {
        "experiment_id": EXPERIMENT_ID,
        "integrity": integrity_label,
        "timed_calls": timed_calls,
        "verdict": verdict,
        "json": str(JSON_OUT),
        "jsonl": str(JSONL_OUT),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    if args.validate_only and args.execute:
        print("refuse --execute: --validate-only is also set", file=sys.stderr)
        return 2
    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return 0
    if args.execute:
        print(json.dumps(execute(), indent=2))
        return 0
    print("execute is refused: pass --validate-only or --execute", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
