"""Fresh M1321 shared-RNG baseline/opt-in contract preflight."""
from __future__ import annotations

import hashlib
import importlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREFIX = "M1321_sole_feasible_skip_rng_paired_preflight"
SEEDS = range(13211001, 13211129)
ROOT_LIMIT = 16
REPEATS = 8

sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def as_tuple(value):
    return tuple(as_tuple(x) for x in value) if isinstance(value, list) else value


def agent(seed: int, skip: bool = False) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
        skip_sole_feasible_guarded_rollout=skip,
    )


def collect_root(seed: int, lexicon) -> dict | None:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = [agent(seed * 31), agent(seed * 31 + 1)]
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        eligible = view.player == 0 and view.board.tile_count() >= 8 and 20 <= view.bag_count <= 50
        if eligible:
            ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            if len(ranked) != 6:
                game.apply(agents[view.player].choose(view))
                continue
            pre_rng = agents[view.player].rng.getstate()
            chosen = agents[view.player].choose(view)
            floor = ranked[0].score
            feasible = [i for i, move in enumerate(ranked) if move.score >= floor]
            return {
                "seed": seed, "ply": ply,
                "view": serialize_view(view),
                "pre_decision_rng_state": pre_rng,
                "baseline_action": notation(view.board, chosen),
                "static_action": notation(view.board, ranked[0]),
                "score_feasible_indices": feasible,
                "sole_feasible": len(feasible) == 1,
            }
        game.apply(agents[view.player].choose(view))
    return None


def run_decision(row: dict, lexicon, skip: bool) -> dict:
    view = deserialize_view(row["view"], lexicon)
    seed = int(row["seed"]) * 31
    search = agent(seed, skip)
    search.rng.setstate(as_tuple(row["pre_decision_rng_state"]))
    started = time.perf_counter()
    chosen = search.choose(view)
    stats = search.last_stats
    return {
        "action": notation(view.board, chosen),
        "simulations": int(stats.simulations) if stats else -1,
        "decision_ms": (time.perf_counter() - started) * 1000.0,
        "rng_state": search.rng.getstate(),
        "deadline_overrun_ms": float(stats.decision_deadline_overrun_ms) if stats else -1.0,
    }


def main() -> None:
    freeze_path = EXP / f"{PREFIX}_source_freeze.json"
    roots_path = EXP / f"{PREFIX}_roots.json"
    progress_path = EXP / f"{PREFIX}_progress.jsonl"
    result_path = EXP / f"{PREFIX}_results.json"
    if any(p.exists() for p in (freeze_path, roots_path, progress_path, result_path)):
        raise SystemExit("M1321 is one-shot; refusing output collision")
    extension = importlib.import_module("scrabble_native.scrabble_native")
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lex_path)
    frozen = [Path(__file__).resolve(), ROOT / "scrabble_engine/agents.py",
              ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_native/src/search.rs",
              ROOT / "scrabble_native/src/lib.rs", lex_path,
              EXP / "M1321_sole_feasible_skip_rng_paired_preflight_preregistration.md"]
    freeze = {
        "experiment": "M1321", "stage": "FROZEN_BEFORE_FRESH_ROOTS",
        "seed_range_inclusive": [SEEDS.start, SEEDS.stop - 1],
        "root_limit": ROOT_LIMIT, "repeats": REPEATS,
        "source_sha256": {str(p.relative_to(REPO)).replace("\\", "/"): sha256(p) for p in frozen},
        "extension_path": str(Path(extension.__file__).resolve().relative_to(REPO)),
        "extension_sha256": sha256(Path(extension.__file__).resolve()),
    }
    freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")

    roots = []
    started = time.perf_counter()
    for seed in SEEDS:
        row = collect_root(seed, lexicon)
        if row is not None:
            roots.append(row)
            with progress_path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
        if len(roots) == ROOT_LIMIT:
            break
    if len(roots) != ROOT_LIMIT or len({r["seed"] for r in roots}) != ROOT_LIMIT:
        raise RuntimeError(f"collected {len(roots)}/{ROOT_LIMIT} distinct roots")
    roots_path.write_text(json.dumps(roots, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    paired = []
    for index, row in enumerate(roots):
        arms = []
        for repeat in range(REPEATS):
            order = [False, True]
            random.Random(int(row["seed"]) ^ (repeat * 0x13210001)).shuffle(order)
            measured = {}
            for skip in order:
                measured["candidate" if skip else "baseline"] = run_decision(row, lexicon, skip)
            baseline, candidate = measured["baseline"], measured["candidate"]
            arms.append({
                "baseline": baseline,
                "candidate": candidate,
                "same_action": baseline["action"] == candidate["action"],
                "same_rng": baseline["rng_state"] == candidate["rng_state"],
                "same_deadline_status": baseline["deadline_overrun_ms"] == candidate["deadline_overrun_ms"],
            })
            with progress_path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps({"root_index": index, "repeat": repeat,
                                         "same_action": arms[-1]["same_action"],
                                         "same_rng": arms[-1]["same_rng"],
                                         "same_deadline_status": arms[-1]["same_deadline_status"],
                                         "baseline_simulations": baseline["simulations"],
                                         "candidate_simulations": candidate["simulations"]},
                                        separators=(",", ":")) + "\n")
        paired.append({"root_index": index, "seed": row["seed"],
                       "sole_feasible": row["sole_feasible"], "repeats": arms})
    sole = [root for root in paired if root["sole_feasible"]]
    checks = [arm for root in paired for arm in root["repeats"]]
    passed = (
        len(sole) >= 4
        and all(x["same_action"] and x["same_rng"] and x["same_deadline_status"] for x in checks)
        and all(x["baseline"]["simulations"] == 24 and x["candidate"]["simulations"] == 0
                for root in sole for x in root["repeats"])
        and all(x["baseline"]["simulations"] == 24 and x["candidate"]["simulations"] == 24
                for root in paired if not root["sole_feasible"] for x in root["repeats"])
        and all(x["baseline"]["deadline_overrun_ms"] == 0 and x["candidate"]["deadline_overrun_ms"] == 0
                for x in checks)
    )
    baseline_times = [x["baseline"]["decision_ms"] for r in paired for x in r["repeats"]]
    candidate_times = [x["candidate"]["decision_ms"] for r in paired for x in r["repeats"]]
    result = {
        "experiment": "M1321", "status": "paired_contract_preflight",
        "roots": len(roots), "sole_feasible_roots": len(sole), "repeats_per_root": REPEATS,
        "paired_checks": len(checks), "checks_passed": passed,
        "same_action_fraction": sum(x["same_action"] for x in checks) / len(checks),
        "same_rng_fraction": sum(x["same_rng"] for x in checks) / len(checks),
        "same_deadline_status_fraction": sum(x["same_deadline_status"] for x in checks) / len(checks),
        "baseline_mean_decision_ms": statistics.fmean(baseline_times),
        "candidate_mean_decision_ms": statistics.fmean(candidate_times),
        "strength_inference": False, "elapsed_seconds": time.perf_counter() - started,
        "paired": paired,
    }
    result_path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "paired"}, indent=2))
    if not passed:
        raise SystemExit("M1321 preregistered paired contract failed")


if __name__ == "__main__":
    main()
