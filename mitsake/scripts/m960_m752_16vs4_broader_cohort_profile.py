"""Gated M-960 M752 16-vs-4 broader-cohort throughput/CPU diagnostic.

Default: refuse execute. --validate-only records hashes/host/seed exclusion
without SearchAgent.choose or result JSONL. --execute runs the frozen profile.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import psutil

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))

CHECKPOINT_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints"
PREREG = CHECKPOINT_DIR / "2026-12-10-m752-16vs4-broader-cohort-preregistration.md"
JSONL_OUT = CHECKPOINT_DIR / "2026-12-10-m752-16vs4-broader-cohort-profile.jsonl"
JSON_OUT = CHECKPOINT_DIR / "2026-12-10-m752-16vs4-broader-cohort-profile.json"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"
NATIVE_PYD = (
    PACKAGE / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    / "scrabble_native.cp313-win_amd64.pyd"
)

EXPERIMENT_ID = "M-960"
WORD_COUNT = 196_601
FIXTURE_SEEDS = tuple(range(96000101, 96000121))
N_REPEATS = 5
CONTROL_WORKERS = 4
TREATMENT_WORKERS = 16
SEARCH_RNG_XOR = 0x752
BOOTSTRAP_B = 10_000
BOOTSTRAP_SEED = 0
MAX_CHOOSE_WALL_S = 240.0
MAX_AGGREGATE_S = 14_400.0
MIN_LEGAL_ROOTS = 12
SPEEDUP_THRESHOLD = 1.50
TIMED_CALLS_COMPLETE = 200

FORBIDDEN_FIXTURE_SEEDS = frozenset(range(7520001, 7520005)) | frozenset(
    range(91700101, 91700113)
)
FORBIDDEN_OFFICIAL_SEEDS = frozenset({20299175}) | frozenset(
    range(20299095, 20299175)
) | frozenset(range(20298935, 20298975))

HASH_PATHS = (
    PREREG,
    Path(__file__).resolve(),
    PACKAGE / "scripts" / "m752_parallel_worker_bench.py",
    PACKAGE / "scrabble_engine" / "agents.py",
    PACKAGE / "scrabble_engine" / "native_bridge.py",
    PACKAGE / "scrabble_native" / "src" / "search.rs",
    LEXICON_PATH,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def native_pyd_path() -> Path | None:
    if NATIVE_PYD.is_file():
        return NATIVE_PYD
    site = PACKAGE / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    matches = sorted(site.glob("scrabble_native*.pyd")) if site.is_dir() else []
    return matches[0] if matches else None


def git_head_and_dirty() -> tuple[str, bool]:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True
    ).strip()
    dirty = bool(
        subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=str(REPO), text=True
        ).strip()
    )
    return head, dirty


def process_cpu_seconds(proc: psutil.Process) -> float:
    times = proc.cpu_times()
    return float(times.user) + float(times.system)


def host_payload() -> dict:
    return {
        "platform": platform.platform(),
        "logical_cpus": psutil.cpu_count(logical=True),
        "physical_cpus": psutil.cpu_count(logical=False),
        "os_cpu_count": os.cpu_count(),
        "memory_bytes": psutil.virtual_memory().total,
    }


def seed_exclusion_errors(seeds: tuple[int, ...] = FIXTURE_SEEDS) -> list[str]:
    errors: list[str] = []
    expected = tuple(range(96000101, 96000121))
    if seeds != expected:
        errors.append("fixture seed list is not 96000101-96000120 inclusive")
    if len(seeds) != 20:
        errors.append("fixture seed count is not 20")
    overlap_m752 = sorted(set(seeds) & FORBIDDEN_FIXTURE_SEEDS)
    if overlap_m752:
        errors.append(f"forbidden fixture reuse: {overlap_m752}")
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


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    return game


def legal_move(game, move) -> bool:
    clone = copy.deepcopy(game)
    try:
        clone.apply(move)
    except Exception:
        return False
    return True


def eligibility_ok(game, lexicon) -> tuple[bool, dict]:
    from scrabble_engine.endgame import bag_empty_exact_eligible
    from scrabble_engine.moves import generate_plays

    bag_remaining = len(game.bag)
    rack = game.racks[game.turn]
    legal_root_count = len(generate_plays(game.board, rack, lexicon))
    bag_empty_exact = bool(bag_empty_exact_eligible(game))
    ok = (
        bag_remaining > 0
        and len(rack) > 0
        and legal_root_count >= MIN_LEGAL_ROOTS
        and not bag_empty_exact
    )
    return ok, {
        "bag_remaining": bag_remaining,
        "side_to_move_rack_nonempty": len(rack) > 0,
        "legal_root_count": legal_root_count,
        "bag_empty_exact": bag_empty_exact,
    }


def arm_order(repeat_index: int) -> tuple[int, int]:
    if repeat_index % 2 == 0:
        return CONTROL_WORKERS, TREATMENT_WORKERS
    return TREATMENT_WORKERS, CONTROL_WORKERS


def _geomean(values: list[float]) -> float:
    if not values or any(v <= 0 for v in values):
        raise RuntimeError("geometric mean requires positive values")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def bootstrap_geomean_ci(ratios: list[float]) -> tuple[float, float, float]:
    point = _geomean(ratios)
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(ratios)
    boots: list[float] = []
    for _ in range(BOOTSTRAP_B):
        sample = [ratios[rng.randrange(n)] for _ in range(n)]
        boots.append(_geomean(sample))
    boots.sort()
    lo_i = int(0.025 * (BOOTSTRAP_B - 1))
    hi_i = int(0.975 * (BOOTSTRAP_B - 1))
    return point, boots[lo_i], boots[hi_i]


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


def persistable_arm(record: dict) -> dict:
    return {k: v for k, v in record.items() if k != "notation"}


def pair_integrity(control: dict, treatment: dict) -> tuple[bool, str]:
    if not control["move_legal"] or not treatment["move_legal"]:
        return False, "illegal_action"
    if control["action_digest"] != treatment["action_digest"]:
        return False, "action_mismatch"
    if control["full_trials"] != treatment["full_trials"]:
        return False, "work_mismatch_full_trials"
    if control["fallback_trials"] != treatment["fallback_trials"]:
        return False, "work_mismatch_fallback_trials"
    if control["cap_hit"] or treatment["cap_hit"]:
        return False, "cap_hit"
    if control["observed_worker_slots"] != CONTROL_WORKERS:
        return False, "worker_slot_mismatch_control"
    if treatment["observed_worker_slots"] != TREATMENT_WORKERS:
        return False, "worker_slot_mismatch_treatment"
    for arm in (control, treatment):
        if arm["decision_wall_seconds"] <= 0 or arm["decision_process_cpu_seconds"] <= 0:
            return False, "non_positive_clock"
        if arm["decision_psutil_cpu_seconds"] <= 0:
            return False, "non_positive_psutil_cpu"
    return True, "ok"


def append_jsonl(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")


def summarize(timed_rows: list[dict]) -> dict:
    by_position: dict[int, dict[str, list[float]]] = {}
    for row in timed_rows:
        pos = row["position_index"]
        bucket = by_position.setdefault(
            pos,
            {
                "wall_4": [],
                "wall_16": [],
                "cpu_4": [],
                "cpu_16": [],
                "psutil_4": [],
                "psutil_16": [],
            },
        )
        workers = row["requested_workers"]
        bucket[f"wall_{workers}"].append(row["decision_wall_seconds"])
        bucket[f"cpu_{workers}"].append(row["decision_process_cpu_seconds"])
        bucket[f"psutil_{workers}"].append(row["decision_psutil_cpu_seconds"])
    wall_speedups: list[float] = []
    cpu_speedups: list[float] = []
    psutil_speedups: list[float] = []
    wall_ratios_16_over_4: list[float] = []
    position_medians: list[dict] = []
    for pos in sorted(by_position):
        bucket = by_position[pos]
        if any(len(bucket[k]) != N_REPEATS for k in bucket):
            continue
        med_wall_4 = statistics.median(bucket["wall_4"])
        med_wall_16 = statistics.median(bucket["wall_16"])
        med_cpu_4 = statistics.median(bucket["cpu_4"])
        med_cpu_16 = statistics.median(bucket["cpu_16"])
        med_psutil_4 = statistics.median(bucket["psutil_4"])
        med_psutil_16 = statistics.median(bucket["psutil_16"])
        wall_speedup = med_wall_4 / med_wall_16
        wall_speedups.append(wall_speedup)
        cpu_speedups.append(med_cpu_4 / med_cpu_16)
        psutil_speedups.append(med_psutil_4 / med_psutil_16)
        wall_ratios_16_over_4.append(med_wall_16 / med_wall_4)
        position_medians.append(
            {
                "position_index": pos,
                "median_wall_4": med_wall_4,
                "median_wall_16": med_wall_16,
                "median_process_cpu_4": med_cpu_4,
                "median_process_cpu_16": med_cpu_16,
                "wall_speedup_4_over_16": wall_speedup,
            }
        )
    if len(wall_speedups) != 20:
        return {
            "primary": None,
            "reason": "incomplete_position_medians",
            "position_median_count": len(wall_speedups),
        }
    primary_geomean, primary_lo, primary_hi = bootstrap_geomean_ci(wall_speedups)
    cpu_geomean, cpu_lo, cpu_hi = bootstrap_geomean_ci(cpu_speedups)
    psutil_geomean, psutil_lo, psutil_hi = bootstrap_geomean_ci(psutil_speedups)
    ratio_geomean, ratio_lo, ratio_hi = bootstrap_geomean_ci(wall_ratios_16_over_4)
    worst = min(wall_speedups)
    support = (
        primary_geomean >= SPEEDUP_THRESHOLD
        and primary_lo > 1.0
        and worst >= 1.0
    )
    return {
        "n_positions": 20,
        "primary_wall_speedup_4_over_16": {
            "geomean": primary_geomean,
            "ci95": [primary_lo, primary_hi],
            "worst_position": worst,
        },
        "secondary_process_cpu_speedup_4_over_16": {
            "geomean": cpu_geomean,
            "ci95": [cpu_lo, cpu_hi],
        },
        "psutil_cpu_speedup_4_over_16": {
            "geomean": psutil_geomean,
            "ci95": [psutil_lo, psutil_hi],
        },
        "wall_ratio_16_over_4": {
            "geomean": ratio_geomean,
            "ci95": [ratio_lo, ratio_hi],
        },
        "throughput_support": support,
        "throughput_verdict": (
            "THROUGHPUT_SUPPORTED_DIAGNOSTIC_ONLY"
            if support
            else "THROUGHPUT_NOT_SUPPORTED"
        ),
        "position_medians": position_medians,
        "promotion_authorized": False,
        "strength_claim_authorized": False,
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
        raise RuntimeError("refusing to overwrite M-960 result files")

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
        arm = run_arm(copy.deepcopy(warmup_game), warmup_seed, workers)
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
                arm = run_arm(copy.deepcopy(game), search_seed, workers)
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

    integrity_ok = (
        invalid_reason is None and timed_calls == TIMED_CALLS_COMPLETE
    )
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
