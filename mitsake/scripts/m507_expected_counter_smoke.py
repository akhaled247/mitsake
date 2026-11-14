"""One fixed-state feasibility smoke for M507's opt-in native response rule."""

from __future__ import annotations

import json
import time
from pathlib import Path

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-507_expected_counter_smoke.json"


def main() -> None:
    lexicon = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(AI_VAULT_ROOT / "experiments" / "sample_opening.json", lexicon)
    agent = SearchAgent(
        seed=507,
        candidates=2,
        trials=1,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=False,
        depth2_inner_eval="counter_search_expected",
    )
    started = time.perf_counter()
    move = agent.choose(game.public_view(0))
    elapsed = time.perf_counter() - started
    stats = agent.last_stats
    result = {
        "experiment_id": "M-507",
        "status": "FIXED_STATE_FEASIBILITY_PASS",
        "state_source": "experiments/sample_opening.json after one deterministic greedy opening",
        "search_configuration": {"seed": 507, "candidates": 2, "trials": 1, "rollout_depth": 2, "cap_ms": 6000},
        "selected_action_kind": move.kind,
        "full_depth2_trials": stats.depth2_trials_full,
        "depth1_fallback_trials": stats.depth2_trials_fallback_depth1,
        "cap_hit": stats.depth2_cap_hit,
        "native_rollout_elapsed_ms": stats.rollout_elapsed_ms,
        "wall_seconds": elapsed,
        "strength_inference": False,
    }
    if move.kind != "play" or stats.depth2_trials_full != 2 or stats.depth2_trials_fallback_depth1 != 0 or stats.depth2_cap_hit:
        raise RuntimeError(f"expected counter-search smoke failed: {result}")
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
