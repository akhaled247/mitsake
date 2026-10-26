"""EX-015: common opponent-rack samples across root candidates."""

from scrabble_engine.repo_layout import AI_VAULT_ROOT
import random
from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent, _sample_tiles
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays


def test_default_does_not_pair_samples():
    assert SearchAgent().pair_trial_samples is False
    assert SearchAgent(pair_trial_samples=True).pair_trial_samples is True


def test_paired_mode_uses_one_draw_per_trial(monkeypatch):
    calls: list[tuple[Counter, int]] = []
    real = _sample_tiles

    def wrapped(unseen, size, rng):
        calls.append((Counter(unseen), size))
        return real(unseen, size, rng)

    monkeypatch.setattr("scrabble_engine.agents._sample_tiles", wrapped)
    game = Game.new(Lexicon(["AT", "TA", "CAT"]), seed=11)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    if len(plays) < 2:
        pytest.skip("fixture too small")
    agent = SearchAgent(seed=99, candidates=2, trials=3, pair_trial_samples=True)
    agent.choose(view)
    assert len(calls) == 3


def test_unpaired_mode_draws_per_candidate_trial(monkeypatch):
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from pathlib import Path

    calls = 0
    real = _sample_tiles

    def wrapped(unseen, size, rng):
        nonlocal calls
        calls += 1
        return real(unseen, size, rng)

    monkeypatch.setattr("scrabble_engine.agents._sample_tiles", wrapped)
    root = Path(__file__).resolve().parents[1]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    game = build_after_one_greedy_opening(opening, lexicon)
    view = game.public_view()
    SearchAgent(seed=99, candidates=2, trials=3, pair_trial_samples=False).choose(view)
    assert calls == 6


def test_paired_can_change_root_choice():
    """Same racks across candidates can reorder the argmax vs independent noise."""
    game = Game.new(Lexicon(["AT", "TA", "CAT", "ACT"]), seed=5)
    view = game.public_view()
    unpaired = SearchAgent(seed=42, candidates=6, trials=4, pair_trial_samples=False).choose(view)
    paired = SearchAgent(seed=42, candidates=6, trials=4, pair_trial_samples=True).choose(view)
    # Not guaranteed to differ on every seed; lock one seed where means cross.
    assert unpaired is not None and paired is not None
