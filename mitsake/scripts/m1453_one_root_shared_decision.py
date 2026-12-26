"""M1453: one-root D1/D2 screen with a single shared-prefix policy call."""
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
PREREG = EXP / "M1453_one_root_depth2_shared_decision_preregistration.md"
FREEZE = EXP / "M1453_source_freeze.json"
SMOKE = EXP / "M1453_smoke.json"
ROOT_LOCK = EXP / "M1453_actions_locked.jsonl"
PROGRESS = EXP / "M1453_progress.jsonl"
AUDIT = EXP / "M1453_blind_integrity_audit.json"
RESULT = EXP / "M1453_results.json"
OPPONENT_ID = "macondo-simming"
CLUSTER_COUNT = 12
SEAT_COUNT = 2
ROOT_MIN_BAG = 7
ROOT_MAX_BAG = 14
DECISION_CAP_MS = 2000.0
DEPTH2_CAP_MS = 1800.0
BOOT_SEED = 14530123


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def frozen_paths(cwd: Path, exe: Path, helper: Path) -> list[Path]:
    paths = [
        Path(__file__).resolve(), PREREG, Path(shared.__file__).resolve(),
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


def environment(helper: Path) -> dict:
    return {
        "python": sys.version, "platform": sys.platform,
        "platform_release": platform.platform(), "machine": platform.machine(),
        "macondo_cgp_bot_timeout_sim": os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM"),
        "macondo_helper": str(helper),
    }


def freeze(cwd: Path, exe: Path, helper: Path) -> None:
    paths = frozen_paths(cwd, exe, helper)
    hashes = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in paths}
    data = {
        "experiment": "M1453", "stage": "frozen_before_smoke",
        "opponent": "Macondo v1.0.8 BestPlay(SIMMING_BOT)",
        "search_workers": 1, "decision_cap_ms": DECISION_CAP_MS,
        "depth2_cap_ms": DEPTH2_CAP_MS, "sha256": hashes,
        "environment": environment(helper),
    }
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "frozen_files": len(hashes)}))


def verify(cwd: Path, exe: Path, helper: Path) -> None:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    expected = data["sha256"]
    actual = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in frozen_paths(cwd, exe, helper)}
    if actual != expected:
        changed = sorted(set(actual) ^ set(expected) | {
            k for k in set(actual) & set(expected) if actual[k] != expected[k]
        })
        raise RuntimeError(f"M1453 frozen input mismatch: {changed[:8]}")
    if data.get("environment") != environment(helper):
        raise RuntimeError("M1453 execution environment differs from frozen environment")


def agent(seed: int, depth: int = 1) -> SearchAgent:
    kwargs = {
        "seed": seed, "candidates": 6, "trials": 4,
        "exact_endgame": True, "exact_endgame_tile_threshold": 6,
        "reply_eval": "max_score", "rollout_depth": depth,
        "reject_score_sacrifice_override": True, "candidate_pool": "equity",
        "search_cooperative_movegen_deadline": True,
        "total_decision_deadline_ms": DECISION_CAP_MS,
    }
    if depth == 2:
        kwargs["rollout_depth_ms_cap"] = DEPTH2_CAP_MS
    return SearchAgent(**kwargs)


def move_key(move: Move) -> tuple:
    return shared.move_key(move)


def move_hash(move: Move) -> str:
    kind, placements, exchange = move_key(move)
    data = {"kind": kind, "placements": sorted(placements), "exchange": list(exchange)}
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def state_equal(a: Game, b: Game) -> bool:
    return (a.turn == b.turn and a.board.grid == b.board.grid and a.racks == b.racks
            and a.bag == b.bag and a.scores == b.scores
            and a.consecutive_zeros == b.consecutive_zeros and a.history == b.history
            and a.endgame_mode == b.endgame_mode and a.end_reason == b.end_reason)


def macondo_move(game: Game, spec, exe: Path, cwd: Path, helper: Path) -> tuple[Move, float]:
    started = time.perf_counter()
    bot = _MacondoAgent(game, spec=spec, macondo_exe=exe, macondo_cwd=cwd,
                        lua_script=None, cgp_bot_exe=helper)
    move = bot.choose(game.public_view(game.turn))
    return move, (time.perf_counter() - started) * 1000.0


def terminal_value(game: Game, seat: int) -> tuple[float, int]:
    margin = int(game.scores[seat] - game.scores[1 - seat])
    return (1.0 if margin > 0 else 0.5 if margin == 0 else 0.0), margin


def run_pair(seed: int, search_seat: int, lex, spec, exe: Path, cwd: Path,
             helper: Path, *, stop_at_root: bool = False, root_writer=None) -> dict:
    left = Game.new(lex, seed=seed)
    right = copy.deepcopy(left)
    common_agent = agent(seed, 1)
    left_agent = right_agent = common_agent
    treated = False
    root_turn = root_bag = None
    root_left = root_right = None
    root_left_ms = root_right_ms = 0.0
    left_search_ms = right_search_ms = 0.0
    left_search_max = right_search_max = 0.0
    left_search_calls = right_search_calls = 0
    left_macondo_ms = right_macondo_ms = host_ms = 0.0
    shared_plies = shared_macondo_calls = independent_macondo_calls = 0
    first_divergence = None
    locked_root = None

    for ply in range(240):
        if left.over and right.over:
            break
        same = not left.over and not right.over and state_equal(left, right)
        if same:
            actor = left.turn
            if actor == search_seat and not treated:
                if ROOT_MIN_BAG <= len(left.bag) <= ROOT_MAX_BAG:
                    # Both policies inherit exactly the same post-prefix agent state.
                    left_agent = copy.deepcopy(common_agent)
                    right_agent = copy.deepcopy(common_agent)
                    right_agent.rollout_depth = 2
                    right_agent.rollout_depth_ms_cap = DEPTH2_CAP_MS
                    root_turn, root_bag = ply, len(left.bag)
                    started = time.perf_counter()
                    root_left = left_agent.choose(left.public_view(actor))
                    root_left_ms = (time.perf_counter() - started) * 1000.0
                    started = time.perf_counter()
                    root_right = right_agent.choose(right.public_view(actor))
                    root_right_ms = (time.perf_counter() - started) * 1000.0
                    left_search_ms += root_left_ms
                    right_search_ms += root_right_ms
                    left_search_max = max(left_search_max, root_left_ms)
                    right_search_max = max(right_search_max, root_right_ms)
                    left_search_calls += 1
                    right_search_calls += 1
                    host_ms += root_left_ms + root_right_ms
                    if max(root_left_ms, root_right_ms) > 2050.0:
                        raise RuntimeError(
                            f"M1453 root over 2050ms: control={root_left_ms:.3f}, "
                            f"candidate={root_right_ms:.3f}"
                        )
                    lock = {
                        "seed": seed, "search_seat": search_seat,
                        "turn": root_turn, "bag_count": root_bag,
                        "control_action_hash": move_hash(root_left),
                        "candidate_action_hash": move_hash(root_right),
                        "candidate_changed": move_key(root_left) != move_key(root_right),
                        "control_ms": root_left_ms, "candidate_ms": root_right_ms,
                    }
                    locked_root = lock
                    if root_writer:
                        root_writer(lock)
                    if stop_at_root:
                        a, b = copy.deepcopy(left), copy.deepcopy(right)
                        a.apply(root_left)
                        b.apply(root_right)
                        a.assert_tile_invariant()
                        b.assert_tile_invariant()
                        changed = move_key(root_left) != move_key(root_right)
                        if changed and state_equal(a, b):
                            raise RuntimeError("different root actions produced identical states")
                        forced = None
                        if not changed:
                            alt = next((m for m in native_list_plays(
                                right.board, right.racks[actor], right.lexicon
                            ) if move_key(m) != move_key(root_right)), None)
                            if alt is None:
                                raise RuntimeError("smoke has no alternate legal branch action")
                            c = copy.deepcopy(right)
                            c.apply(alt)
                            c.assert_tile_invariant()
                            forced = move_hash(alt)
                        return {
                            "seed": seed, "search_seat": search_seat,
                            "root_turn": root_turn, "root_bag": root_bag,
                            "prefix_state_equal": True,
                            "control_and_candidate_replay_legal": True,
                            "root_actions_differ": changed,
                            "forced_alternate_action_hash": forced,
                            "control_root_ms": root_left_ms,
                            "candidate_root_ms": root_right_ms,
                        }
                    left.apply(root_left)
                    right.apply(root_right)
                    treated = True
                    right_agent.rollout_depth = 1
                    right_agent.rollout_depth_ms_cap = 2500.0
                    if move_key(root_left) != move_key(root_right):
                        first_divergence = ply
                    continue

                started = time.perf_counter()
                move = common_agent.choose(left.public_view(actor))
                elapsed = (time.perf_counter() - started) * 1000.0
                left.apply(move)
                right.apply(move)
                left_search_ms += elapsed
                right_search_ms += elapsed
                left_search_max = max(left_search_max, elapsed)
                right_search_max = max(right_search_max, elapsed)
                left_search_calls += 1
                right_search_calls += 1
                host_ms += elapsed
                shared_plies += 1
            elif actor == search_seat:
                # Once treatment is applied, both arms retain independent agent state.
                started = time.perf_counter()
                lm = left_agent.choose(left.public_view(actor))
                le = (time.perf_counter() - started) * 1000.0
                started = time.perf_counter()
                rm = right_agent.choose(right.public_view(actor))
                re = (time.perf_counter() - started) * 1000.0
                left_search_ms += le
                right_search_ms += re
                left_search_max = max(left_search_max, le)
                right_search_max = max(right_search_max, re)
                left_search_calls += 1
                right_search_calls += 1
                host_ms += le + re
                left.apply(lm)
                right.apply(rm)
                shared_plies += 1
                if move_key(lm) != move_key(rm) and first_divergence is None:
                    first_divergence = ply
            else:
                move, elapsed = macondo_move(left, spec, exe, cwd, helper)
                left.apply(move)
                right.apply(move)
                left_macondo_ms += elapsed
                right_macondo_ms += elapsed
                host_ms += elapsed
                shared_macondo_calls += 1
                shared_plies += 1
        else:
            for game, bot, side in ((left, left_agent, 0), (right, right_agent, 1)):
                if game.over:
                    continue
                actor = game.turn
                if actor == search_seat:
                    started = time.perf_counter()
                    move = bot.choose(game.public_view(actor))
                    elapsed = (time.perf_counter() - started) * 1000.0
                    if side == 0:
                        left_search_ms += elapsed
                        left_search_max = max(left_search_max, elapsed)
                        left_search_calls += 1
                    else:
                        right_search_ms += elapsed
                        right_search_max = max(right_search_max, elapsed)
                        right_search_calls += 1
                else:
                    move, elapsed = macondo_move(game, spec, exe, cwd, helper)
                    if side == 0:
                        left_macondo_ms += elapsed
                    else:
                        right_macondo_ms += elapsed
                    independent_macondo_calls += 1
                game.apply(move)
                host_ms += elapsed
    else:
        raise RuntimeError(f"M1453 turn bound exceeded for seed {seed}")

    if stop_at_root:
        raise RuntimeError(f"M1453 smoke seed {seed} had no eligible root")
    terminal = left.over and right.over
    left_mp = right_mp = left_spread = right_spread = None
    if terminal:
        left_mp, left_spread = terminal_value(left, search_seat)
        right_mp, right_spread = terminal_value(right, search_seat)
    return {
        "seed": seed, "search_seat": search_seat,
        "eligible_root_found": treated, "terminal": terminal,
        "legal_replay_completed": True,
        "root_turn": root_turn, "root_bag": root_bag,
        "root_action_changed": (move_key(root_left) != move_key(root_right)) if treated else False,
        "root_control_action_hash": move_hash(root_left) if treated else None,
        "root_candidate_action_hash": move_hash(root_right) if treated else None,
        "root_control_ms": root_left_ms if treated else None,
        "root_candidate_ms": root_right_ms if treated else None,
        "first_divergence_ply": first_divergence,
        "shared_prefix_plies": shared_plies,
        "shared_macondo_calls": shared_macondo_calls,
        "independent_macondo_calls": independent_macondo_calls,
        "left_mp": left_mp, "right_mp": right_mp,
        "left_spread": left_spread, "right_spread": right_spread,
        "left_search_ms": left_search_ms, "right_search_ms": right_search_ms,
        "left_search_max_ms": left_search_max, "right_search_max_ms": right_search_max,
        "left_search_calls": left_search_calls, "right_search_calls": right_search_calls,
        "left_macondo_ms": left_macondo_ms, "right_macondo_ms": right_macondo_ms,
        "host_wall_ms": host_ms,
    }


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOT_SEED)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def blind_audit(seed: int) -> dict:
    rows, roots = read_jsonl(PROGRESS), read_jsonl(ROOT_LOCK)
    expected = {(seed + i, seat) for i in range(CLUSTER_COUNT) for seat in range(SEAT_COUNT)}
    keys = [(int(r["seed"]), int(r["search_seat"])) for r in rows]
    root_keys = [(int(r["seed"]), int(r["search_seat"])) for r in roots]
    unique = len(keys) == len(set(keys)) and set(keys) == expected
    root_match = len(root_keys) == len(set(root_keys)) and set(root_keys) == expected
    by_key = {(int(r["seed"]), int(r["search_seat"])): r for r in rows}
    roots_by_key = {(int(r["seed"]), int(r["search_seat"])): r for r in roots}
    actions = unique and root_match and all(
        by_key[k].get("root_control_action_hash") == roots_by_key[k].get("control_action_hash")
        and by_key[k].get("root_candidate_action_hash") == roots_by_key[k].get("candidate_action_hash")
        for k in expected
    )
    terminal = len(rows) == len(expected) and all(r.get("terminal") is True for r in rows)
    legal = len(rows) == len(expected) and all(r.get("legal_replay_completed") is True for r in rows)
    eligible = len(rows) == len(expected) and all(r.get("eligible_root_found") is True for r in rows)
    clocks = len(rows) == len(expected) and all(
        float(r.get("left_search_max_ms", float("inf"))) <= 2050
        and float(r.get("right_search_max_ms", float("inf"))) <= 2050 for r in rows
    )
    roots_ms = [float(r["root_candidate_ms"]) for r in rows
                if r.get("root_candidate_ms") is not None]
    p95 = sorted(roots_ms)[math.ceil(0.95 * len(roots_ms)) - 1] if len(roots_ms) == len(expected) else None
    checks = {
        "exact_unique_seed_seat_rows": unique, "exact_unique_root_locks": root_match,
        "root_lock_matches_progress": actions, "all_terminal": terminal,
        "legal_replay_completed": legal, "all_roots_eligible": eligible,
        "all_search_calls_within_2050ms": clocks,
        "candidate_root_p95_within_2000ms": p95 is not None and p95 <= 2000,
        "candidate_root_max_within_2050ms": len(roots_ms) == len(expected) and max(roots_ms) <= 2050,
    }
    result = {
        "experiment": "M1453", "stage": "blind_integrity_audit",
        "outcomes_read_or_aggregated": False, "progress_rows": len(rows),
        "root_locks": len(roots), "checks": checks, "pass": all(checks.values()),
        "progress_sha256": sha(PROGRESS), "root_locks_sha256": sha(ROOT_LOCK),
    }
    if AUDIT.exists():
        raise FileExistsError(AUDIT)
    AUDIT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return result


def analyze_results() -> dict:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if audit.get("pass") is not True or audit.get("outcomes_read_or_aggregated") is not False:
        raise RuntimeError("M1453 blind audit failed")
    rows = read_jsonl(PROGRESS)
    by_seed: dict[int, list[dict]] = {}
    for row in rows:
        by_seed.setdefault(int(row["seed"]), []).append(row)
    seeds = sorted(by_seed)
    mp = [statistics.fmean(r["right_mp"] - r["left_mp"] for r in by_seed[s]) for s in seeds]
    spread = [statistics.fmean(r["right_spread"] - r["left_spread"] for r in by_seed[s]) for s in seeds]
    times = [float(r["root_candidate_ms"]) for r in rows]
    p95 = sorted(times)[math.ceil(0.95 * len(times)) - 1]
    mean_mp, ci_mp = statistics.fmean(mp), bootstrap(mp)
    ci_spread = bootstrap(spread)
    changed = sum(bool(r["root_action_changed"]) for r in rows)
    control_wdl = [sum(r["left_mp"] == v for r in rows) for v in (1.0, 0.5, 0.0)]
    candidate_wdl = [sum(r["right_mp"] == v for r in rows) for v in (1.0, 0.5, 0.0)]
    result = {
        "experiment": "M1453", "stage": "paired_screen_complete",
        "clusters": len(seeds), "paired_games": len(rows), "changed_root_actions": changed,
        "control_wdl": control_wdl, "candidate_wdl": candidate_wdl,
        "mean_cluster_mp_delta": mean_mp, "cluster_bootstrap_mp_ci95": ci_mp,
        "mean_cluster_spread_delta": statistics.fmean(spread),
        "cluster_bootstrap_spread_ci95": ci_spread,
        "candidate_root_p95_ms": p95, "candidate_root_max_ms": max(times),
        "mean_control_game_search_ms": statistics.fmean(r["left_search_ms"] for r in rows),
        "mean_candidate_game_search_ms": statistics.fmean(r["right_search_ms"] for r in rows),
        "advance": (len(seeds) == CLUSTER_COUNT and changed >= 4 and p95 <= 2000
                    and max(times) <= 2050 and mean_mp >= 0.03 and ci_mp[0] > 0),
        "strength_inference_permitted": False, "blind_audit_sha256": sha(AUDIT),
        "seed_cluster_details": [
            {"seed": s, "mp_delta": mp[i], "spread_delta": spread[i], "seat_games": by_seed[s]}
            for i, s in enumerate(seeds)
        ],
    }
    if RESULT.exists():
        raise FileExistsError(RESULT)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "seed_cluster_details"}, sort_keys=True))
    return result


def setup(macondo_dir: Path):
    spec = get_macondo_opponent(OPPONENT_ID)
    assert_panel_ready(spec)
    cwd = macondo_dir.resolve()
    exe = macondo_shell_executable(cwd)
    helper = REPO / ".tools" / "macondo-cgp-bot.exe"
    if not exe.is_file() or not helper.is_file():
        raise FileNotFoundError("M1453 Macondo shell/helper missing")
    return spec, exe, cwd, helper


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("freeze", "smoke", "run", "audit", "analyze"), required=True)
    parser.add_argument("--macondo-dir", type=Path, default=shared.DEFAULT_MACONDO)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--clusters", type=int, default=CLUSTER_COUNT)
    args = parser.parse_args()
    spec, exe, cwd, helper = setup(args.macondo_dir)
    if args.mode == "freeze":
        freeze(cwd, exe, helper)
        return 0
    verify(cwd, exe, helper)
    if args.mode == "audit":
        if args.seed is None or args.clusters != CLUSTER_COUNT:
            raise RuntimeError("audit requires the registered main seed block")
        result = blind_audit(args.seed)
        return 0 if result["pass"] else 2
    if args.mode == "analyze":
        analyze_results()
        return 0
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "smoke":
        if args.seed is None or SMOKE.exists():
            raise RuntimeError("smoke requires one fresh reserved seed and absent output")
        try:
            row = run_pair(args.seed, 0, lex, spec, exe, cwd, helper, stop_at_root=True)
            result = {"experiment": "M1453", "stage": "root_replay_smoke",
                      "outcomes_read_or_aggregated": False, "smoke": row}
        except Exception as exc:
            result = {"experiment": "M1453", "stage": "smoke_failed",
                      "seed": args.seed, "outcomes_read_or_aggregated": False,
                      "error": str(exc)}
            SMOKE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(result, sort_keys=True))
            return 2
        SMOKE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.seed is None or args.clusters != CLUSTER_COUNT:
        raise RuntimeError("run requires the exact 12-cluster seed block")
    if any(p.exists() for p in (ROOT_LOCK, PROGRESS, AUDIT, RESULT)):
        raise FileExistsError("M1453 main outputs already exist")
    with ROOT_LOCK.open("x", encoding="utf-8", newline="\n") as locks, \
            PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        def save_root(row: dict) -> None:
            locks.write(json.dumps(row, separators=(",", ":")) + "\n")
            locks.flush()
        for offset in range(args.clusters):
            for seat in range(SEAT_COUNT):
                row = run_pair(args.seed + offset, seat, lex, spec, exe, cwd, helper,
                               root_writer=save_root)
                progress.write(json.dumps(row, separators=(",", ":")) + "\n")
                progress.flush()
    print(json.dumps({"experiment": "M1453", "stage": "run_complete",
                      "outcomes_aggregated": False, "progress": str(PROGRESS)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
