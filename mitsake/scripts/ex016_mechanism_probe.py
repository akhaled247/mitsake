"""Mechanism-level CRN probe on three fixed positions (EX-016)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scripts.profile_search_three_positions import _empty_bag_above_exact_cap


def rollout_means(view, *, seed: int, pair: bool, resample_seed: int) -> dict:
    """Resample with search seed = resample_seed; return per-candidate means and pick."""
    agent = SearchAgent(
        seed=resample_seed,
        candidates=6,
        trials=4,
        pair_trial_samples=pair,
        isolated_trial_sampling=True,
        exact_endgame=False,
    )
    move = agent.choose(view)
    return {"chosen": notation(view.board, move), "decision_index": agent.decision_index}


def probe_position(name: str, game: Game, seeds: list[int]) -> dict:
    view = game.public_view(0)
    control_choices = []
    treatment_choices = []
    for s in seeds:
        control_choices.append(rollout_means(view, seed=0, pair=False, resample_seed=s)["chosen"])
        treatment_choices.append(rollout_means(view, seed=0, pair=True, resample_seed=s)["chosen"])
    agree_c = len(set(control_choices)) == 1
    agree_t = len(set(treatment_choices)) == 1
    return {
        "name": name,
        "seeds": len(seeds),
        "control_unique_choices": len(set(control_choices)),
        "treatment_unique_choices": len(set(treatment_choices)),
        "control_stability": agree_c,
        "treatment_stability": agree_t,
    }


def main() -> None:
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    games = {
        "opening_seed7": Game.load(str(opening), lexicon),
        "after_one_greedy_opening": build_after_one_greedy_opening(opening, lexicon),
        "empty_bag_8_rack_tiles": _empty_bag_above_exact_cap(lexicon),
    }
    seeds = list(range(100, 140))
    report = {
        "positions": [probe_position(name, game, seeds) for name, game in games.items()],
    }
    out = AI_VAULT_ROOT / "experiments" / "EX-016_mechanism_probe_2026-10-13.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
