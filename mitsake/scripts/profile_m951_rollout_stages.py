"""Replay one ordinary rollout turn per completed M951 control game."""

import json
import os
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view
from scripts.m576_deadline_stage_profile import run


def main():
    if os.environ.get("SCRABBLE_ENGINE") != "rust":
        raise SystemExit("Set SCRABBLE_ENGINE=rust before running the profile")

    experiment = PACKAGE.parent / "ai-vault-scrabble/AI_Vault/experiments/M-951"
    paths = sorted(experiment.glob("data/*/independent_sampling/turns.jsonl"))
    if len(paths) != 20:
        raise ValueError(f"Expected 20 completed control traces, got {len(paths)}")
    lexicon = get_cached_lexicon(PACKAGE / "lexicons/nwl23.txt")
    for path in paths:
        turns = [json.loads(line) for line in path.read_text().splitlines()]
        eligible = [
            row for row in turns
            if row["player"] == row["search_seat"]
            and row["turn_index"] > 0
            and row["bag_count_before"] >= 7
        ]
        row = eligible[len(eligible) // 2]
        row["consecutive_zeros_before"] = row["public_view_before"]["consecutive_zeros"]
        view = _view(row, lexicon)
        agent = SearchAgent(
            seed=row["seed"], candidates=12, trials=8, rollout_depth=2,
            rollout_depth_ms_cap=6000, candidate_pool="equity_score_union",
            depth2_inner_eval="score",
        )
        agent.diagnostic_depth2_stage_timing = True
        run(agent, view, row["seed"])
        samples = [run(agent, view, row["seed"]) for _ in range(3)]
        if any(sample["reply_generation_ms"] <= 0 for sample in samples):
            raise RuntimeError(f"Missing native reply timings on seed {row['seed']}")
        if any(sample["cap_hit"] for sample in samples):
            raise RuntimeError(f"Runtime cap hit on seed {row['seed']}")
        print(json.dumps({"seed": row["seed"], "turn": row["turn_index"], "samples": samples}), flush=True)


if __name__ == "__main__":
    main()
