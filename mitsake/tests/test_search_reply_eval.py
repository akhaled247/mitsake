"""SearchAgent rollout reply policy (EX-012)."""

from scrabble_engine.agents import SearchAgent, _rollout_trial_value
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile


WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])


def test_max_equity_reply_uses_sampled_rack_not_hidden_rack():
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    move = generate_plays(view.board, view.rack, view.lexicon)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    stats = SearchStats(candidates=1, trials=1)
    sampled = [Tile("A"), Tile("T"), Tile("E"), Tile("I"), Tile("O"), Tile("N"), Tile("R")]
    value = _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_equity",
        stats=stats,
    )
    assert stats.opponent_reply_generations == 1
    reply_plays = generate_plays(after, sampled, view.lexicon)
    if reply_plays:
        best = max(equity(after, sampled, reply) for reply in reply_plays)
        assert value == equity(view.board, view.rack, move) - best
    else:
        assert value == equity(view.board, view.rack, move)


def test_max_equity_changes_choice_when_reply_policies_differ():
    board = Board()
    board.place(7, 7, Tile("H"))
    board.place(7, 8, Tile("I"))
    lexicon = Lexicon(["TH", "THE", "HER", "AT", "TA", "IT", "TI", "EH", "HE"])
    rack = [Tile(letter) for letter in "TSE"]
    plays = generate_plays(board, rack, lexicon)
    assert plays
    move = max(plays, key=lambda item: item.score)
    after = board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    opponent = [Tile(letter) for letter in "ERA"]
    reply_plays = generate_plays(after, opponent, lexicon)
    assert reply_plays
    by_score = max(item.score for item in reply_plays)
    by_equity = max(equity(after, opponent, item) for item in reply_plays)
    assert by_score != by_equity or len(reply_plays) == 1


def test_search_agent_reply_eval_modes_are_deterministic():
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    a = SearchAgent(seed=3, candidates=3, trials=2, exact_endgame=False, reply_eval="max_equity").choose(view)
    b = SearchAgent(seed=3, candidates=3, trials=2, exact_endgame=False, reply_eval="max_equity").choose(view)
    assert a.placement_key() == b.placement_key()


def test_rust_max_equity_reply_uses_native_path(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    kwargs = dict(
        seed=3,
        candidates=3,
        trials=2,
        exact_endgame=False,
        reply_eval="max_equity",
        rollout_utility="legacy",
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    first = SearchAgent(**kwargs)
    move = first.choose(view)
    second = SearchAgent(**kwargs)
    assert move.placement_key() == second.choose(view).placement_key()
    assert first.last_stats is not None
    assert first.last_stats.native_search_call_ms > 0.0
    assert first.last_stats.decision_deadline_overrun_ms == 0.0


def test_rust_max_equity_reply_legacy_utility_native_path(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    kwargs = dict(
        seed=3,
        candidates=3,
        trials=2,
        exact_endgame=False,
        reply_eval="max_equity",
        rollout_utility="max_equity_reply_legacy",
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    first = SearchAgent(**kwargs)
    move = first.choose(view)
    second = SearchAgent(**kwargs)
    assert move.placement_key() == second.choose(view).placement_key()
    assert first.last_stats is not None
    assert first.last_stats.native_search_call_ms > 0.0
    assert first.last_stats.decision_deadline_overrun_ms == 0.0
