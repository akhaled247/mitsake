"""One isolated exact M699 solver arm for a single frozen public root."""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import get_cached_lexicon  # noqa: E402
from scrabble_engine.m675_exact_search import (  # noqa: E402
    SearchBudget, _legal_actions, public_state_to_template, worlds_from_public_state,
)
from scrabble_engine.m681_oracle import fixed_action_value as physical_oracle  # noqa: E402
from scrabble_engine.m698_search_audit import fixed_action_value as uncached_fixed_action  # noqa: E402
from scrabble_engine.m699_belief_dag import ExactBeliefDAGSolver  # noqa: E402

CAPS = {"max_expansions": 250_000, "max_seconds": 60.0,
        "max_rss_bytes": 2 * 1024**3}


def _action_key(move):
    return (move.kind, tuple((p.row, p.col, p.letter, bool(p.is_blank))
                             for p in move.placements), tuple(move.exchange))


def _fraction(value: Fraction):
    return {"numerator": value.numerator, "denominator": value.denominator,
            "spread": float(value)}


def _run(payload: dict) -> dict:
    arm = payload["arm"]
    root_record = payload["root"]
    row = root_record["public_root"]
    lexicon = get_cached_lexicon(payload["lexicon_path"])
    template = public_state_to_template(row, lexicon)
    root_player = int(row["player"])
    worlds = worlds_from_public_state(template, root_player=root_player)
    if sum((item.probability for item in worlds), Fraction()) != 1:
        raise ValueError("hidden-world prior does not normalize")
    budget = SearchBudget(**CAPS)
    started = budget.started

    if arm == "uncached":
        actions = _legal_actions(template)
        values = tuple(
            (action, uncached_fixed_action(
                worlds, root_player=root_player, action=action, budget=budget
            ))
            for action in actions
        )
        stats = {"memo_hits": 0, "memo_misses": 0, "recursive_calls": 0,
                 "grouped_states": 0, "key_states": 0}
    elif arm == "dag":
        solver = ExactBeliefDAGSolver(budget)
        values = solver.action_values_from_public_root(template, root_player=root_player)
        stats = {
            "memo_hits": solver.stats.memo_hits,
            "memo_misses": solver.stats.memo_misses,
            "recursive_calls": solver.stats.recursive_calls,
            "grouped_states": solver.stats.grouped_states,
            "key_states": solver.stats.key_states,
        }
    else:
        raise ValueError(f"unknown M699 arm: {arm}")

    if not values:
        raise AssertionError("no exact root actions returned")
    best = max(value for _, value in values)
    best_index = next(index for index, (_, value) in enumerate(values) if value == best)
    nonbest = [(index, move) for index, (move, value) in enumerate(values) if value < best]
    check_actions = [(best_index, values[best_index][0])]
    if nonbest:
        check_actions.append(nonbest[(len(nonbest) - 1) // 2])
    independent = []
    checked_keys = set()
    for index, move in check_actions:
        key = _action_key(move)
        if key in checked_keys:
            continue
        checked_keys.add(key)
        oracle_budget = SearchBudget(started=started, **CAPS)
        exact = physical_oracle(
            template, root_player=root_player, first_action=move,
            second_policy="optimal-information", budget=oracle_budget,
        )
        if exact != values[index][1]:
            raise AssertionError("independent physical-index oracle mismatch")
        independent.append({"action_index": index, "value": _fraction(exact),
                           "matched": True,
                           "expansions": oracle_budget.expansions})

    return {
        "arm": arm,
        "root_id_sha256": payload["root_id_sha256"],
        "public_complexity": root_record["public_complexity"],
        "legal_action_count": len(values),
        "exact_action_values": [
            {"action": {
                "kind": move.kind,
                "placements": [[p.row, p.col, p.letter, bool(p.is_blank)]
                               for p in move.placements],
                "exchange": list(move.exchange),
            }, "value": _fraction(value)}
            for move, value in values
        ],
        "oracle_best_value": _fraction(best),
        "expansions": budget.expansions,
        "wall_seconds": time.monotonic() - started,
        "rss_cap_bytes": CAPS["max_rss_bytes"],
        "independent_crosschecks": independent,
        "dag_stats": stats,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = _run(payload)
    out = Path(args.output)
    temp = out.with_suffix(out.suffix + ".tmp")
    temp.write_text(json.dumps(result, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(out)


if __name__ == "__main__":
    main()
