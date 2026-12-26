"""M1452: one-root depth2 intervention with shared Macondo prefixes."""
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
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scrabble_native
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_opponents import (
    assert_panel_ready,
    get_macondo_opponent,
    macondo_shell_executable,
)
from scrabble_engine.macondo_match import _MacondoAgent
from scrabble_engine.moves import Move
from scrabble_engine.native_bridge import native_list_plays

import m1444_shared_prefix_smoke as shared

EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1452_one_root_depth2_shared_prefix_preregistration.md"
AMENDMENT = EXP / "M1452_protocol_amendment_01.md"
FREEZE = EXP / "M1452_source_freeze.json"
SMOKE = EXP / "M1452_smoke.json"
ROOT_LOCK = EXP / "M1452_actions_locked.jsonl"
PROGRESS = EXP / "M1452_progress.jsonl"
RESULT = EXP / "M1452_results.json"
AUDIT = EXP / "M1452_blind_integrity_audit.json"
OPPONENT_ID = "macondo-simming"
SEAT_COUNT = 2
CLUSTER_COUNT = 12
ROOT_MIN_BAG = 7
ROOT_MAX_BAG = 14
DECISION_CAP_MS = 2000.0
DEPTH2_INNER_CAP_MS = 1800.0
BOOT_SEED = 14520123
DIAGNOSTIC_SMOKE_SEED = 20303703


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def frozen_paths(cwd: Path, exe: Path, helper: Path) -> list[Path]:
    paths = [
        Path(__file__).resolve(), PREREG, AMENDMENT, Path(shared.__file__).resolve(),
        REPO / "docs/plan/benchmark-seeds.md",
        ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/game.py",
        ROOT / "scrabble_engine/board.py", ROOT / "scrabble_engine/tiles.py",
        ROOT / "scrabble_engine/rules.py", ROOT / "scrabble_engine/lexicon.py",
        ROOT / "scrabble_engine/moves.py", ROOT / "scrabble_engine/macondo_match.py",
        ROOT / "scrabble_engine/macondo_opponents.py", ROOT / "scrabble_engine/macondo_move.py",
        ROOT / "scrabble_engine/macondo_cgp.py", ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_native/src/lib.rs", ROOT / "scrabble_native/src/search.rs",
        Path(scrabble_native.__file__).resolve(), Path(scrabble_native.scrabble_native.__file__).resolve(),
        default_lexicon_path(), exe, helper,
        REPO / ".tools/cgp-helper-v108-build/main.go",
        REPO / ".tools/cgp-helper-v108-build/go.mod",
        REPO / ".tools/cgp-helper-v108-build/go.sum",
    ]
    data_dir = cwd / "data"
    if not data_dir.is_dir():
        raise FileNotFoundError(data_dir)
    paths.extend(sorted(p for p in data_dir.rglob("*") if p.is_file()))
    return paths


def freeze(cwd: Path, exe: Path, helper: Path) -> None:
    paths = frozen_paths(cwd, exe, helper)
    hashes = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in paths}
    data = {
        "experiment": "M1452", "stage": "frozen_before_smoke",
        "opponent": "Macondo v1.0.8 BestPlay(SIMMING_BOT)",
        "search_workers": 1, "decision_cap_ms": DECISION_CAP_MS,
        "depth2_inner_cap_ms": DEPTH2_INNER_CAP_MS, "sha256": hashes,
        "environment": {
            "python": sys.version, "platform": sys.platform,
            "platform_release": platform.platform(), "machine": platform.machine(),
            "macondo_cgp_bot_timeout_sim": os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM"),
            "macondo_helper": str(helper),
        },
    }
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "frozen_files": len(hashes)}))


def verify(cwd: Path, exe: Path, helper: Path) -> None:
    freeze_data = json.loads(FREEZE.read_text(encoding="utf-8"))
    frozen = freeze_data["sha256"]
    actual = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in frozen_paths(cwd, exe, helper)}
    if actual != frozen:
        changed = sorted(set(actual) ^ set(frozen) | {
            key for key in set(actual) & set(frozen) if actual[key] != frozen[key]
        })
        raise RuntimeError(f"M1452 frozen input mismatch: {changed[:8]}")
    environment = freeze_data.get("environment", {})
    actual_environment = {
        "python": sys.version, "platform": sys.platform,
        "platform_release": platform.platform(), "machine": platform.machine(),
        "macondo_cgp_bot_timeout_sim": os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM"),
        "macondo_helper": str(helper),
    }
    if actual_environment != environment:
        raise RuntimeError("M1452 execution environment differs from the frozen environment")


def action_key(move: Move) -> tuple:
    return shared.move_key(move)


def action_hash(move: Move) -> str:
    kind, placements, exchange = action_key(move)
    payload = {"kind": kind, "placements": sorted(placements), "exchange": list(exchange)}
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def move_record(move: Move) -> dict:
    return {
        "kind": move.kind,
        "placements": [{"row": p.row, "col": p.col, "letter": p.letter,
                        "is_blank": p.is_blank} for p in move.placements],
        "exchange": list(move.exchange), "score": int(move.score),
        "words": list(move.words), "main_word": move.main_word,
        "direction": move.direction, "row": move.row, "col": move.col,
    }


def agent(seed: int, depth: int) -> SearchAgent:
    kwargs = {
        "seed": seed, "candidates": 6, "trials": 4,
        "exact_endgame": True, "exact_endgame_tile_threshold": 6,
        "reply_eval": "max_score", "rollout_depth": depth,
        "reject_score_sacrifice_override": True, "candidate_pool": "equity",
        "search_cooperative_movegen_deadline": True,
        "total_decision_deadline_ms": DECISION_CAP_MS,
    }
    if depth == 2:
        kwargs["rollout_depth_ms_cap"] = DEPTH2_INNER_CAP_MS
    return SearchAgent(**kwargs)


def state_equal(left: Game, right: Game) -> bool:
    return (
        left.turn == right.turn
        and left.board.grid == right.board.grid
        and left.racks == right.racks
        and left.bag == right.bag
        and left.scores == right.scores
        and left.consecutive_zeros == right.consecutive_zeros
        and left.history == right.history
        and left.endgame_mode == right.endgame_mode
        and left.end_reason == right.end_reason
    )


def macondo_move(game: Game, spec, exe: Path, cwd: Path, helper: Path) -> tuple[Move, float]:
    start = time.perf_counter()
    wrapped = _MacondoAgent(game, spec=spec, macondo_exe=exe, macondo_cwd=cwd,
                            lua_script=None, cgp_bot_exe=helper)
    move = wrapped.choose(game.public_view(game.turn))
    return move, (time.perf_counter() - start) * 1000.0


def terminal_value(game: Game, search_seat: int) -> tuple[float, int]:
    margin = int(game.scores[search_seat] - game.scores[1 - search_seat])
    return (1.0 if margin > 0 else 0.5 if margin == 0 else 0.0), margin


def run_pair(seed: int, search_seat: int, lex, spec, exe: Path, cwd: Path,
             helper: Path, *, stop_at_root: bool = False, root_lock_writer=None) -> dict:
    left = Game.new(lex, seed=seed)
    right = copy.deepcopy(left)
    left_d1, right_d1, right_d2 = agent(seed, 1), agent(seed, 1), agent(seed, 2)
    root_locked = False
    root_turn = None
    root_bag = None
    root_left = root_right = None
    root_left_ms = root_right_ms = 0.0
    left_search_ms = right_search_ms = 0.0
    left_search_max_ms = right_search_max_ms = 0.0
    left_search_calls = right_search_calls = 0
    left_macondo_ms = right_macondo_ms = host_ms = 0.0
    shared_plies = shared_macondo_calls = independent_macondo_calls = 0
    first_divergence = None

    for ply in range(240):
        if left.over and right.over:
            break
        same = not left.over and not right.over and state_equal(left, right)
        if same:
            actor = left.turn
            if actor == search_seat:
                started = time.perf_counter()
                left_move = left_d1.choose(left.public_view(actor))
                left_ms = (time.perf_counter() - started) * 1000.0
                started = time.perf_counter()
                right_control_move = right_d1.choose(right.public_view(actor))
                right_d1_ms = (time.perf_counter() - started) * 1000.0
                left_search_ms += left_ms
                left_search_max_ms = max(left_search_max_ms, left_ms)
                left_search_calls += 1
                host_ms += left_ms + right_d1_ms
                if action_key(left_move) != action_key(right_control_move):
                    raise RuntimeError(f"identical D1 controls diverged before treatment at ply {ply}")
                if (not root_locked and ROOT_MIN_BAG <= len(left.bag) <= ROOT_MAX_BAG):
                    root_locked = True
                    root_turn = ply
                    root_bag = len(left.bag)
                    started = time.perf_counter()
                    candidate_move = right_d2.choose(right.public_view(actor))
                    d2_ms = (time.perf_counter() - started) * 1000.0
                    right_search_ms += d2_ms
                    right_search_max_ms = max(right_search_max_ms, d2_ms)
                    right_search_calls += 1
                    host_ms += d2_ms
                    root_left, root_right = left_move, candidate_move
                    root_left_ms = left_ms
                    # D1 is the separately measured control arm. Candidate execution
                    # consists only of its one depth2 call at this root.
                    root_right_ms = d2_ms
                    if root_right_ms > 2050.0 or root_left_ms > 2050.0:
                        raise RuntimeError(
                            "M1452 root decision exceeded 2,050 ms "
                            f"(control_depth1_ms={root_left_ms:.3f}, "
                            f"candidate_depth2_ms={root_right_ms:.3f})"
                        )
                    right_move = candidate_move
                    locked_root = {
                        "seed": seed, "search_seat": search_seat,
                        "turn": root_turn, "bag_count": root_bag,
                        "control_action_hash": action_hash(left_move),
                        "candidate_action_hash": action_hash(candidate_move),
                        "candidate_changed": action_key(left_move) != action_key(candidate_move),
                        "control_action": move_record(left_move),
                        "candidate_action": move_record(candidate_move),
                        "control_root_total_ms": root_left_ms,
                        "candidate_root_total_ms": root_right_ms,
                    }
                    if root_lock_writer is not None:
                        root_lock_writer(locked_root)
                    if stop_at_root:
                        left_copy, right_copy = copy.deepcopy(left), copy.deepcopy(right)
                        left_copy.apply(left_move)
                        right_copy.apply(right_move)
                        left_copy.assert_tile_invariant()
                        right_copy.assert_tile_invariant()
                        forced = None
                        actions_differ = action_key(left_move) != action_key(right_move)
                        if actions_differ and state_equal(left_copy, right_copy):
                            raise RuntimeError("different smoke actions did not produce distinct states")
                        if not actions_differ:
                            alternatives = [m for m in native_list_plays(
                                right.board, right.racks[actor], right.lexicon
                            ) if action_key(m) != action_key(right_move)]
                            if alternatives:
                                forced = alternatives[0]
                                fixture = copy.deepcopy(right)
                                fixture.apply(forced)
                                fixture.assert_tile_invariant()
                        if not actions_differ and forced is None:
                            raise RuntimeError("smoke could not exercise an independent legal branch")
                        if root_right_ms > 2050.0:
                            raise RuntimeError("M1452 smoke candidate root exceeded 2,050 ms")
                        return {
                            "seed": seed, "search_seat": search_seat,
            "legal_replay_completed": True,
                            "root_turn": root_turn, "root_bag": root_bag,
                            "control_action_hash": action_hash(root_left),
                            "candidate_action_hash": action_hash(root_right),
                            "candidate_changed": action_key(root_left) != action_key(root_right),
                            "control_and_candidate_replay_legal": True,
                            "forced_branch_fixture_applied": forced is not None,
                            "shared_prefix_state_equal": True,
                            "root_control_ms": root_left_ms,
                            "root_candidate_total_ms": root_right_ms,
                        }
                else:
                    right_search_ms += right_d1_ms
                    right_search_max_ms = max(right_search_max_ms, right_d1_ms)
                    right_search_calls += 1
                    right_move = right_control_move
                left.apply(left_move)
                right.apply(right_move)
                shared_plies += 1
                if action_key(left_move) != action_key(right_move):
                    first_divergence = ply
            else:
                move, elapsed = macondo_move(left, spec, exe, cwd, helper)
                left.apply(move)
                right.apply(move)
                shared_plies += 1
                shared_macondo_calls += 1
                left_macondo_ms += elapsed
                right_macondo_ms += elapsed
                host_ms += elapsed
        else:
            for game, d1, side in ((left, left_d1, 0), (right, right_d1, 1)):
                if game.over:
                    continue
                actor = game.turn
                if actor == search_seat:
                    started = time.perf_counter()
                    move = d1.choose(game.public_view(actor))
                    elapsed = (time.perf_counter() - started) * 1000.0
                    if side == 0:
                        left_search_ms += elapsed
                        left_search_max_ms = max(left_search_max_ms, elapsed)
                        left_search_calls += 1
                    else:
                        right_search_ms += elapsed
                        right_search_max_ms = max(right_search_max_ms, elapsed)
                        right_search_calls += 1
                else:
                    move, elapsed = macondo_move(game, spec, exe, cwd, helper)
                    if side == 0:
                        left_macondo_ms += elapsed
                    else:
                        right_macondo_ms += elapsed
                    independent_macondo_calls += 1
                host_ms += elapsed
                game.apply(move)
    else:
        raise RuntimeError(f"M1452 turn bound exceeded for seed {seed}")

    if stop_at_root:
        raise RuntimeError("M1452 smoke seed had no eligible bag-7–14 root")
    if not root_locked:
        if left.over and right.over:
            left_mp, left_spread = terminal_value(left, search_seat)
            right_mp, right_spread = terminal_value(right, search_seat)
        else:
            left_mp = right_mp = None
            left_spread = right_spread = None
        return {
            "seed": seed, "search_seat": search_seat, "eligible_root_found": False,
            "legal_replay_completed": True,
            "terminal": bool(left.over and right.over), "shared_prefix_plies": shared_plies,
            "shared_macondo_calls": shared_macondo_calls,
            "independent_macondo_calls": independent_macondo_calls,
            "left_search_ms": left_search_ms, "right_search_ms": right_search_ms,
            "control_search_max_ms": left_search_max_ms,
            "candidate_search_max_ms": right_search_max_ms,
            "control_search_calls": left_search_calls,
            "candidate_search_calls": right_search_calls,
            "left_macondo_ms": left_macondo_ms, "right_macondo_ms": right_macondo_ms,
            "host_decision_ms": host_ms,
            "left_mp": left_mp, "right_mp": right_mp,
            "left_spread": left_spread, "right_spread": right_spread,
            "root_action_changed": False, "root_decision_ms": None,
        }
    if not left.over or not right.over:
        raise RuntimeError("M1452 paired game did not reach terminal state")
    left_mp, left_spread = terminal_value(left, search_seat)
    right_mp, right_spread = terminal_value(right, search_seat)
    return {
        "seed": seed, "search_seat": search_seat, "eligible_root_found": True,
        "legal_replay_completed": True,
        "terminal": True, "root_turn": root_turn, "root_bag": root_bag,
        "root_action_changed": action_key(root_left) != action_key(root_right),
        "root_control_action_hash": action_hash(root_left),
        "root_candidate_action_hash": action_hash(root_right),
        "root_control_ms": root_left_ms, "root_candidate_total_ms": root_right_ms,
        "first_divergence_ply": first_divergence,
        "shared_prefix_plies": shared_plies,
        "shared_macondo_calls": shared_macondo_calls,
        "independent_macondo_calls": independent_macondo_calls,
        "left_mp": left_mp, "right_mp": right_mp,
        "left_spread": left_spread, "right_spread": right_spread,
        "left_search_ms": left_search_ms, "right_search_ms": right_search_ms,
        "control_search_max_ms": left_search_max_ms,
        "candidate_search_max_ms": right_search_max_ms,
        "control_search_calls": left_search_calls,
        "candidate_search_calls": right_search_calls,
        "left_macondo_ms": left_macondo_ms, "right_macondo_ms": right_macondo_ms,
        "host_decision_ms": host_ms,
    }


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOT_SEED)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def blind_audit(seed: int) -> dict:
    rows = read_jsonl(PROGRESS)
    locks = read_jsonl(ROOT_LOCK)
    expected = {(seed + i, seat) for i in range(CLUSTER_COUNT) for seat in range(SEAT_COUNT)}
    keys = [(int(r["seed"]), int(r["search_seat"])) for r in rows]
    lock_keys = [(int(r["seed"]), int(r["search_seat"])) for r in locks]
    unique = len(keys) == len(set(keys)) and set(keys) == expected
    lock_match = len(lock_keys) == len(set(lock_keys)) and set(lock_keys) == expected
    by_key = {(int(r["seed"]), int(r["search_seat"])): r for r in rows}
    locked_by_key = {(int(r["seed"]), int(r["search_seat"])): r for r in locks}
    actions_match = unique and lock_match and all(
        by_key[k].get("root_control_action_hash") == locked_by_key[k].get("control_action_hash")
        and by_key[k].get("root_candidate_action_hash") == locked_by_key[k].get("candidate_action_hash")
        for k in expected
    )
    terminal = len(rows) == len(expected) and all(r.get("terminal") is True for r in rows)
    legal = len(rows) == len(expected) and all(r.get("legal_replay_completed") is True for r in rows)
    eligible = len(rows) == len(expected) and all(r.get("eligible_root_found") is True for r in rows)
    times = [float(r["root_candidate_total_ms"]) for r in rows
             if r.get("root_candidate_total_ms") is not None]
    clocks = len(rows) == len(expected) and all(
        float(r.get("control_search_max_ms", float("inf"))) <= 2050.0
        and float(r.get("candidate_search_max_ms", float("inf"))) <= 2050.0 for r in rows
    )
    p95 = sorted(times)[math.ceil(0.95 * len(times)) - 1] if len(times) == len(expected) else None
    checks = {
        "exact_24_unique_seed_seat_rows": unique,
        "exact_24_unique_locked_roots": lock_match,
        "locked_actions_match_progress": actions_match,
        "all_games_terminal": terminal,
        "legal_replay_completed": legal,
        "all_games_have_eligible_root": eligible,
        "all_search_decisions_within_2050ms": clocks,
        "candidate_root_p95_within_2000ms": p95 is not None and p95 <= 2000.0,
        "candidate_root_max_within_2050ms": len(times) == len(expected) and max(times) <= 2050.0,
    }
    result = {
        "experiment": "M1452", "stage": "blind_integrity_audit",
        "outcomes_read_or_aggregated": False, "progress_rows": len(rows),
        "locked_roots": len(locks), "checks": checks, "pass": all(checks.values()),
        "candidate_root_p95_ms": p95,
        "candidate_root_max_ms": max(times) if len(times) == len(expected) else None,
        "progress_sha256": sha(PROGRESS), "action_lock_sha256": sha(ROOT_LOCK),
    }
    if AUDIT.exists():
        raise FileExistsError(AUDIT)
    AUDIT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return result


def analyze_results() -> dict:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if audit.get("pass") is not True or audit.get("outcomes_read_or_aggregated") is not False:
        raise RuntimeError("M1452 blind integrity audit did not pass")
    rows = read_jsonl(PROGRESS)
    by_seed: dict[int, list[dict]] = {}
    for row in rows:
        by_seed.setdefault(int(row["seed"]), []).append(row)
    seeds = sorted(by_seed)
    cluster_mp = [statistics.fmean(r["right_mp"] - r["left_mp"] for r in by_seed[s]) for s in seeds]
    cluster_spread = [statistics.fmean(r["right_spread"] - r["left_spread"] for r in by_seed[s]) for s in seeds]
    changed = sum(bool(r["root_action_changed"]) for r in rows)
    root_times = [float(r["root_candidate_total_ms"]) for r in rows]
    mean_mp = statistics.fmean(cluster_mp)
    ci_mp, ci_spread = bootstrap(cluster_mp), bootstrap(cluster_spread)
    control_wdl = [sum(r["left_mp"] == value for r in rows) for value in (1.0, 0.5, 0.0)]
    candidate_wdl = [sum(r["right_mp"] == value for r in rows) for value in (1.0, 0.5, 0.0)]
    p95 = sorted(root_times)[math.ceil(0.95 * len(root_times)) - 1]
    result = {
        "experiment": "M1452", "stage": "paired_screen_complete",
        "clusters": len(by_seed), "paired_seat_games": len(rows),
        "changed_root_actions": changed, "candidate_root_p95_ms": p95,
        "candidate_root_max_ms": max(root_times),
        "control_wdl": control_wdl, "candidate_wdl": candidate_wdl,
        "mean_cluster_mp_delta": mean_mp, "cluster_bootstrap_mp_ci95": ci_mp,
        "mean_cluster_spread_delta": statistics.fmean(cluster_spread),
        "cluster_bootstrap_spread_ci95": ci_spread,
        "advance": (len(seeds) == CLUSTER_COUNT and changed >= 4 and p95 <= 2000
                    and max(root_times) <= 2050 and mean_mp >= 0.03 and ci_mp[0] > 0),
        "strength_inference_permitted": False, "blind_audit_sha256": sha(AUDIT),
        "seed_cluster_details": [
            {"seed": seed, "mp_delta": cluster_mp[i], "spread_delta": cluster_spread[i],
             "seat_games": by_seed[seed]} for i, seed in enumerate(seeds)
        ],
    }
    if RESULT.exists():
        raise FileExistsError(RESULT)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "seed_cluster_details"}, sort_keys=True))
    return result


def resolve_setup(macondo_dir: Path):
    spec = get_macondo_opponent(OPPONENT_ID)
    assert_panel_ready(spec)
    cwd = macondo_dir.resolve()
    exe = macondo_shell_executable(cwd)
    # Match M1444's verified repo-level helper location. The generic resolver
    # assumes a helper beside the unpacked Macondo directory on this platform.
    helper = REPO / ".tools" / "macondo-cgp-bot.exe"
    if not exe.is_file() or not helper.is_file():
        raise FileNotFoundError("M1452 pinned Macondo executable/helper is missing")
    return spec, exe, cwd, helper


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("freeze", "smoke", "run", "audit", "analyze"), required=True)
    parser.add_argument("--macondo-dir", type=Path, default=shared.DEFAULT_MACONDO)
    parser.add_argument("--seed", type=int, help="reserved smoke seed or main block start")
    parser.add_argument("--clusters", type=int, default=CLUSTER_COUNT)
    args = parser.parse_args()
    spec, exe, cwd, helper = resolve_setup(args.macondo_dir)
    if args.mode == "freeze":
        freeze(cwd, exe, helper)
        return 0
    verify(cwd, exe, helper)
    if args.mode == "audit":
        if args.seed is None or args.clusters != CLUSTER_COUNT or AUDIT.exists():
            raise RuntimeError("audit requires the reserved 12-cluster block and a fresh audit path")
        result = blind_audit(args.seed)
        return 0 if result["pass"] else 2
    if args.mode == "analyze":
        if RESULT.exists():
            raise FileExistsError(RESULT)
        analyze_results()
        return 0
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "smoke":
        if args.seed is None or SMOKE.exists():
            raise RuntimeError("supply one fresh reserved M1452 smoke seed; output must be absent")
        try:
            row = run_pair(args.seed, 0, lex, spec, exe, cwd, helper, stop_at_root=True)
            if args.seed == DIAGNOSTIC_SMOKE_SEED:
                result = {
                    "experiment": "M1452", "stage": "clock_attribution_diagnostic",
                    "seed": args.seed, "outcomes_read_or_aggregated": False,
                    "root_control_depth1_ms": row["root_control_ms"],
                    "root_candidate_depth2_ms": row["root_candidate_total_ms"],
                    "diagnostic_can_authorize_main": False,
                }
            else:
                result = {"experiment": "M1452", "stage": "root_replay_smoke",
                          "strength_inference_permitted": False, "smoke": row}
        except Exception as exc:
            result = {"experiment": "M1452", "stage": "clock_diagnostic_failed",
                      "seed": args.seed, "outcomes_read_or_aggregated": False,
                      "diagnostic_can_authorize_main": False,
                      "error": str(exc)}
            SMOKE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(result, sort_keys=True))
            return 2
        SMOKE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, sort_keys=True))
        return 0

    if args.seed is None or args.clusters != CLUSTER_COUNT:
        raise RuntimeError("main requires the exact reserved 12-cluster seed block")
    if any(path.exists() for path in (ROOT_LOCK, PROGRESS, AUDIT, RESULT)):
        raise FileExistsError("M1452 main outputs already exist")
    with ROOT_LOCK.open("x", encoding="utf-8", newline="\n") as root_lock, \
            PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        def save_root(row: dict) -> None:
            root_lock.write(json.dumps(row, separators=(",", ":")) + "\n")
            root_lock.flush()

        for offset in range(args.clusters):
            seed = args.seed + offset
            for seat in range(SEAT_COUNT):
                row = run_pair(seed, seat, lex, spec, exe, cwd, helper,
                               root_lock_writer=save_root)
                progress.write(json.dumps(row, separators=(",", ":")) + "\n")
                progress.flush()
    print(json.dumps({"experiment": "M1452", "stage": "paired_screen_run_complete",
                      "outcomes_aggregated": False, "progress": str(PROGRESS)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
