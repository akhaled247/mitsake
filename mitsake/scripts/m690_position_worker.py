"""Killable one-root M690 worker; emits feasibility telemetry only."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))


def main(row_path: Path, mode: str) -> None:
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m688_public_search import _public_template
    from scrabble_engine.m690_rollout import compare_allocators_on_position, top_four_public_actions

    frozen = json.loads(row_path.read_text(encoding="utf-8"))
    if mode == "evaluation":
        row = frozen["public_root"]
        frozen_actions = frozen["ordered_action_placement_keys"]
    elif mode == "pilot":
        row = frozen
        frozen_actions = None
    else:
        raise ValueError("M690 worker mode must be pilot or evaluation")
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = _public_template(row, lexicon)
    actions = top_four_public_actions(game)
    if len(actions) != 4:
        raise RuntimeError("frozen public root no longer has four native top actions")
    action_keys = [
        [[int(r), int(c), str(letter), bool(blank)]
         for r, c, letter, blank in move.placement_key()]
        for move in actions
    ]
    if frozen_actions is not None and action_keys != frozen_actions:
        raise RuntimeError("M690 recomputed action support differs from frozen ordered support")
    source_seed = int(row["source_seed"])
    comparison = compare_allocators_on_position(
        game, actions, player=game.turn,
        seed=source_seed ^ 0x4D363930,
        reference_seed=source_seed ^ 0x52454631,
    )
    payload = {
        "status": "PASS",
        "root_sha256": row["root_sha256"],
        "phase": row["phase"],
        "elapsed_ms": comparison.elapsed_ms,
        "pssh_logical_calls": comparison.pssh_logical_calls,
        "ucb1_logical_calls": comparison.ucb1_logical_calls,
        "unique_exploration_rollouts": comparison.unique_exploration_rollouts,
        "reference_rollouts": comparison.reference_rollouts,
        "reference_stable": comparison.reference_stable,
        "selected_actions_or_rewards_persisted": False,
    }
    if mode == "evaluation":
        payload.update({
            "pssh_selected_index": comparison.pssh.selected_arm,
            "ucb1_selected_index": comparison.ucb1.selected_arm,
            "pssh_sample_counts": comparison.pssh.sample_counts,
            "ucb1_sample_counts": comparison.ucb1.sample_counts,
            "reference1_means": comparison.reference1_means,
            "reference2_means": comparison.reference2_means,
            "pssh_regret_reference1": comparison.pssh_regret_reference1,
            "ucb1_regret_reference1": comparison.ucb1_regret_reference1,
            "pssh_regret_reference2": comparison.pssh_regret_reference2,
            "ucb1_regret_reference2": comparison.ucb1_regret_reference2,
            "selected_actions_or_rewards_persisted": True,
        })
    print(json.dumps(payload, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: python scripts/m690_position_worker.py <root.json> [pilot|evaluation]")
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) == 3 else "pilot")
