"""Verify M1320 action, RNG, work-count and clock contracts on frozen M1319 views."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREFIX = "M1320_sole_feasible_skip"
REPEATS = 8
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402


def main() -> None:
    rows = json.loads((EXP / "M1319_sole_feasible_root_skip_preflight_views.json").read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(default_lexicon_path())
    output = []
    failures = []
    started = time.perf_counter()
    for row in rows:
        view = deserialize_view(row["view"], lexicon)
        seed = int(row["seed"]) * 29
        ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        times = []
        actions = []
        simulations = []
        rng_equal = []
        for _ in range(REPEATS):
            search = SearchAgent(
                seed=seed, candidates=6, trials=4, rollout_depth=1,
                candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
                exact_endgame=True, exact_endgame_tile_threshold=6,
                reject_score_sacrifice_override=True,
                total_decision_deadline_ms=2000.0,
                search_cooperative_movegen_deadline=True,
                search_decision_deadline_reserve_ms=20.0,
            )
            expected_rng = random.Random(seed)
            if row["sole_feasible"]:
                pool = [letter for letter, count in view.unseen.items() for _ in range(int(count))]
                for _ in range(len(ranked) * 4):
                    expected_rng.shuffle(pool.copy())
            begin = time.perf_counter()
            chosen = search.choose(view)
            times.append((time.perf_counter() - begin) * 1000.0)
            actions.append(notation(view.board, chosen))
            simulations.append(search.last_stats.simulations if search.last_stats else -1)
            rng_equal.append(search.rng.getstate() == expected_rng.getstate() if row["sole_feasible"] else True)
        expected_trials = 0 if row["sole_feasible"] else 24
        okay = (
            all(action == row["chosen_notation"] for action in actions)
            and all(count == expected_trials for count in simulations)
            and all(rng_equal)
            and max(times) < 2000.0
        )
        if not okay:
            failures.append(int(row["seed"]))
        output.append({
            "seed": row["seed"], "sole_feasible": row["sole_feasible"],
            "expected_action": row["chosen_notation"], "actions": actions,
            "simulation_counts": simulations, "rng_equal_to_24_native_equivalent_shuffles": rng_equal,
            "decision_ms_median": statistics.median(times),
            "decision_ms_max": max(times), "passed": okay,
        })
    result = {
        "experiment": "M1320", "status": "candidate_contract_verification",
        "roots": len(output), "repeats_per_root": REPEATS,
        "sole_feasible_roots": sum(bool(x["sole_feasible"]) for x in output),
        "roots_passed": sum(bool(x["passed"]) for x in output),
        "failed_seeds": failures,
        "candidate_saved_simulations_per_sole_feasible_root": 24,
        "strength_inference": False,
        "elapsed_seconds": time.perf_counter() - started,
        "per_root": output,
    }
    out = EXP / f"{PREFIX}_contract_results.json"
    if out.exists():
        raise SystemExit("M1320 one-shot output collision")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "per_root"}, indent=2))
    if failures:
        raise SystemExit("M1320 candidate contract failed")


if __name__ == "__main__":
    main()
