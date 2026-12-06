"""M917 fixed-work 4-versus-5 worker profile for the Cloud host."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import psutil
import scipy.stats

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-917_worker_profile"
PREREG = EXP / "M-917_worker_profile_preregistration.md"
FREEZE = OUT / "source_freeze.json"
RESULT = OUT / "results.json"
SEEDS = tuple(range(91700101, 91700113))
WORKERS = (4, 5)
SOURCE_FILES = (
    "mitsake/scripts/m917_parallel_worker_cloud_profile.py",
    "mitsake/scripts/m752_parallel_worker_bench.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "ai-vault-scrabble/AI_Vault/experiments/M-917_worker_profile_preregistration.md",
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def source_payload() -> dict:
    from scrabble_engine.lexicon import get_cached_lexicon
    lex_path = PACKAGE / "lexicons/nwl23.txt"
    lex = get_cached_lexicon(str(lex_path))
    if len(lex) != 196_601:
        raise RuntimeError(f"unexpected NWL23 word count {len(lex)}")
    paths = [ROOT / p for p in SOURCE_FILES]
    paths += [lex_path, PACKAGE / "scrabble_native/target/release/libscrabble_native.so"]
    if any(not p.is_file() for p in paths):
        raise RuntimeError("M917 freeze input is missing")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    err = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if err:
        raise RuntimeError(err)
    return {"experiment_id": "M-917", "git_head": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "files_sha256": {str(p.relative_to(ROOT)): sha(p) for p in paths},
        "seed_list": list(SEEDS), "workers": list(WORKERS),
        "lexicon": "NWL23", "lexicon_words": len(lex),
        "host": {"platform": platform.platform(), "machine": platform.machine(),
                 "logical_cpus": psutil.cpu_count(logical=True),
                 "physical_cpus": psutil.cpu_count(logical=False),
                 "available_parallelism": os.cpu_count(),
                 "memory_bytes": psutil.virtual_memory().total},
        "configuration": {"candidates": 12, "trials": 8, "rollout_depth": 2,
                          "rollout_cap_ms": 6000, "candidate_pool": "equity_score_union",
                          "root_policy": "legacy_fixed", "exact_endgame": False},
        "preregistration_sha256": sha(PREREG)}


def legal_move(game, move) -> bool:
    clone = copy.deepcopy(game)
    try:
        clone.apply(move)
    except Exception:
        return False
    return True


def run_arm(game, seed: int, workers: int) -> dict:
    from scrabble_engine.agents import GreedyAgent, SearchAgent
    from scrabble_engine.moves import notation
    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(workers)
    agent = SearchAgent(seed=seed, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=6000.0, exact_endgame=False,
        candidate_pool="equity_score_union", search_parallel_rollouts=True,
        search_parallel_root_policy="legacy_fixed")
    view = game.public_view(game.turn)
    wall0, cpu0 = time.perf_counter(), time.process_time()
    move = agent.choose(view)
    wall, cpu = time.perf_counter() - wall0, time.process_time() - cpu0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("M917 decision returned no SearchStats")
    return {"requested_workers": workers,
        "observed_worker_slots": len(stats.parallel_worker_jobs),
        "worker_jobs": list(stats.parallel_worker_jobs),
        "full_trials": int(stats.depth2_trials_full),
        "fallback_trials": int(stats.depth2_trials_fallback_depth1),
        "candidate_visits": list(stats.depth2_candidate_visits),
        "candidate_ids": list(stats.depth2_candidate_root_ids),
        "selected_move": notation(view.board, move), "move_legal": legal_move(game, move),
        "wall_seconds": wall, "process_cpu_seconds": cpu,
        "cap_hit": bool(stats.depth2_cap_hit),
        "rss_bytes_after_decision": psutil.Process().memory_info().rss}


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    return game


def run() -> dict:
    frozen = json.loads(FREEZE.read_text())
    if frozen != source_payload():
        raise RuntimeError("M917 frozen source/host/asset inputs changed")
    if RESULT.exists():
        raise RuntimeError("refusing to overwrite M917 result")
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    lex = get_cached_lexicon(str((PACKAGE / "lexicons/nwl23.txt").resolve()))
    positions = []
    for i, seed in enumerate(SEEDS):
        game = fixture_game(lex, seed)
        roots = len(generate_plays(game.board, game.racks[game.turn], lex))
        order = WORKERS if i % 2 == 0 else tuple(reversed(WORKERS))
        arms = {}
        for worker in order:
            arms[str(worker)] = run_arm(game, seed ^ 0x917, worker)
        a, b = arms["4"], arms["5"]
        integrity = (a["move_legal"] and b["move_legal"]
            and a["selected_move"] == b["selected_move"]
            and a["full_trials"] == b["full_trials"]
            and a["fallback_trials"] == b["fallback_trials"]
            and a["candidate_visits"] == b["candidate_visits"]
            and not a["cap_hit"] and not b["cap_hit"])
        positions.append({"fixture_seed": seed, "turn_player": game.turn,
                          "bag_count": len(game.bag), "legal_root_count": roots,
                          "arm_order": list(order), "integrity_pass": integrity,
                          "arms": arms})
        if not integrity:
            raise RuntimeError(f"M917 integrity failure at fixture seed {seed}; inspect no aggregate")
    ratios = [p["arms"]["5"]["wall_seconds"] / p["arms"]["4"]["wall_seconds"] for p in positions]
    logs = [__import__("math").log(x) for x in ratios]
    import statistics, math
    mean_log = statistics.mean(logs)
    se = scipy.stats.tstd(logs) / math.sqrt(len(logs))
    q = float(scipy.stats.t.ppf(.975, len(logs) - 1))
    result = {"experiment_id": "M-917", "classification": "seeded local fixed-work throughput profile; no strength inference",
        "host": frozen["host"], "positions": positions,
        "integrity_pass": True, "requested_worker_slots": WORKERS,
        "observed_slots": {str(w): sorted(set(p["arms"][str(w)]["observed_worker_slots"] for p in positions)) for w in WORKERS},
        "geometric_wall_ratio_5_over_4": math.exp(mean_log),
        "wall_ratio_95ci": [math.exp(mean_log - q * se), math.exp(mean_log + q * se)],
        "geometric_cpu_ratio_5_over_4": math.exp(statistics.mean(math.log(p["arms"]["5"]["process_cpu_seconds"] / p["arms"]["4"]["process_cpu_seconds"]) for p in positions)),
        "median_wall_ratio_5_over_4": statistics.median(ratios),
        "same_legal_action_positions": len(positions), "work_parity_positions": len(positions),
        "promotion_authorized": False}
    OUT.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(result, indent=2) + "\n")
    return {k: result[k] for k in ("experiment_id", "integrity_pass", "observed_slots",
        "geometric_wall_ratio_5_over_4", "wall_ratio_95ci", "geometric_cpu_ratio_5_over_4",
        "same_legal_action_positions", "work_parity_positions")}


def main() -> int:
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--freeze", action="store_true")
    g.add_argument("--run", action="store_true")
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.freeze:
        if FREEZE.exists() or RESULT.exists():
            raise RuntimeError("refusing to overwrite M917 profile files")
        FREEZE.write_text(json.dumps(source_payload(), indent=2) + "\n")
        print(FREEZE)
    else:
        print(json.dumps(run(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
