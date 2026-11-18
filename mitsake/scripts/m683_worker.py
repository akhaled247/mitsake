"""Bounded per-root exact-oracle or fixed-budget M683 rollout worker."""
from __future__ import annotations

import json
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def atom(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def load_root(stage: str, root_index: int):
    implementation = json.loads((EXP / "M-683_implementation_freeze.json").read_text())
    cohort = json.loads((EXP / "M-683_public_cohort.json").read_text())
    frozen = json.loads((EXP / "M-683_cohort_freeze.json").read_text())
    selected = frozen["selected"][stage]
    root = selected[root_index]
    row = next(r for r in cohort["rows"] if
               (r["source_seed"], r["turn_index"]) ==
               (root["source_seed"], root["turn_index"]))
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m683_protocol import action_from_record
    game = public_state_to_template(row, get_cached_lexicon(implementation["lexicon_path"]))
    actions = tuple(action_from_record(item) for item in root["root_actions"])
    return implementation, cohort, frozen, root, row, game, actions


def exact(stage: str, root_index: int) -> None:
    from scrabble_engine.m675_exact_search import SearchBudget
    from scrabble_engine.m683_exact import physical_index_root_value
    _, _, _, root, row, game, actions = load_root(stage, root_index)
    budget = SearchBudget(max_expansions=250_000, max_seconds=60.0,
                          max_rss_bytes=2 * 1024**3)
    started = time.monotonic()
    physical = []
    for action in actions:
        physical.append(physical_index_root_value(
            game, root_player=row["player"], first_action=action, budget=budget
        ))
    result = {
        "status": "EXACT",
        "source_seed": root["source_seed"], "turn_index": root["turn_index"],
        "physical_values": [atom(v) for v in physical],
        "expansions": budget.expansions,
        "elapsed_seconds": time.monotonic() - started,
    }
    print(json.dumps(result, sort_keys=True), flush=True)


def simulate(stage: str, root_index: int) -> None:
    from scrabble_engine.m683_information_mcts import PublicInformationMCTS
    from scrabble_engine.m683_rollout import PublicObservationRollout, run_repetition
    _, _, _, root, row, game, actions = load_root(stage, root_index)
    output = []
    for repetition in range(10):
        arms = []
        for omniscient in (False, True):
            tree = PublicInformationMCTS(root_player=row["player"],
                                         omniscient_control=omniscient)
            rollout = PublicObservationRollout(game, root_player=row["player"],
                                              root_actions=actions, tree=tree)
            started = time.monotonic()
            rewards = run_repetition(
                rollout, root_id=f"{root['source_seed']}:{root['turn_index']}",
                repetition=repetition, simulations=512,
            )
            counts = tree.root_counts(game)
            chosen = tree.recommend(game)
            selected = actions.index(chosen)
            if len(rewards) != 512 or sum(counts) != 512 or selected not in range(4):
                raise AssertionError("M683 simulation budget or root support mismatch")
            arms.append({"selected_root_index": selected,
                         "root_action_counts": list(counts),
                         "simulations": len(rewards),
                         "elapsed_seconds": time.monotonic() - started})
        output.append({"repetition": repetition, "treatment": arms[0], "control": arms[1]})
        print(json.dumps({"repetition_complete": repetition, "arms": arms}, sort_keys=True),
              flush=True)
    print(json.dumps({"status": "SIMULATED", "source_seed": root["source_seed"],
                      "turn_index": root["turn_index"], "repetitions": output},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in {"exact", "simulate"}:
        raise SystemExit("usage: m683_worker.py exact|simulate development|heldout ROOT_INDEX")
    mode, stage, index = sys.argv[1], sys.argv[2], int(sys.argv[3])
    (exact if mode == "exact" else simulate)(stage, index)
