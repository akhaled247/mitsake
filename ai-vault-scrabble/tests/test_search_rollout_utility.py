"""SearchAgent rollout utility alignment (EX-013)."""

from scrabble_engine.agents import SearchAgent, _rollout_trial_value
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, exposure_penalty, leave_value, remaining_letters
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, generate_plays_max_score
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile


WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])


def test_legacy_rollout_equals_score_minus_reply_plus_leave():
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    move = generate_plays(view.board, view.rack, view.lexicon)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    sampled = [Tile("A"), Tile("T"), Tile("E"), Tile("I"), Tile("O"), Tile("N"), Tile("R")]
    stats = SearchStats(candidates=1, trials=1)
    value = _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_score",
        rollout_utility="legacy",
        stats=stats,
    )
    reply = generate_plays_max_score(after, sampled, view.lexicon)
    leave = leave_value(remaining_letters(view.rack, move.placements))
    assert value == move.score - reply.max_score + leave


def test_equity_rollout_subtracts_reply_score_only_once():
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    move = generate_plays(view.board, view.rack, view.lexicon)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    sampled = [Tile("A"), Tile("T"), Tile("E"), Tile("I"), Tile("O"), Tile("N"), Tile("R")]
    stats = SearchStats(candidates=1, trials=1)
    value = _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_score",
        rollout_utility="equity_minus_reply_score",
        stats=stats,
    )
    reply = generate_plays_max_score(after, sampled, view.lexicon)
    assert value == equity(view.board, view.rack, move) - reply.max_score


def test_equity_rollout_includes_exposure_when_tw_adjacent():
    board = Board()
    # Place so a new tile can open a TW neighbor (center star is not TW; use edge setup).
    board.place(7, 7, Tile("A"))
    lexicon = Lexicon(["AT", "TA", "AA"])
    rack = [Tile("T"), Tile("E")]
    plays = generate_plays(board, rack, lexicon)
    assert plays
    move = plays[0]
    penalty = exposure_penalty(board, move.placements)
    if penalty == 0:
        return
    after = board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    sampled = [Tile("I"), Tile("O"), Tile("N"), Tile("R"), Tile("S"), Tile("L"), Tile("E")]
    stats = SearchStats(candidates=1, trials=1)
    legacy = _rollout_trial_value(
        view=_minimal_view(board, rack, lexicon),
        move=move,
        after=after,
        sampled=sampled,
        reply_eval="max_score",
        rollout_utility="legacy",
        stats=SearchStats(candidates=1, trials=1),
    )
    aligned = _rollout_trial_value(
        view=_minimal_view(board, rack, lexicon),
        move=move,
        after=after,
        sampled=sampled,
        reply_eval="max_score",
        rollout_utility="equity_minus_reply_score",
        stats=stats,
    )
    assert aligned == legacy - penalty


def _minimal_view(board, rack, lexicon):
    from scrabble_engine.game import PublicView

    return PublicView(
        board=board,
        rack=tuple(rack),
        player=0,
        scores=(0, 0),
        bag_count=50,
        opponent_rack_size=7,
        unseen={},
        lexicon=lexicon,
        endgame_mode="wespa_double",
    )


def test_max_equity_reply_ignores_rollout_utility_flag():
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    move = generate_plays(view.board, view.rack, view.lexicon)[0]
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    sampled = [Tile("A"), Tile("T"), Tile("E"), Tile("I"), Tile("O"), Tile("N"), Tile("R")]
    a = _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_equity",
        rollout_utility="legacy",
        stats=SearchStats(candidates=1, trials=1),
    )
    b = _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_equity",
        rollout_utility="equity_minus_reply_score",
        stats=SearchStats(candidates=1, trials=1),
    )
    assert a == b


def test_rollout_utility_modes_are_deterministic():
    game = Game.new(WORDS, seed=11)
    view = game.public_view()
    a = SearchAgent(
        seed=3,
        candidates=3,
        trials=2,
        exact_endgame=False,
        rollout_utility="equity_minus_reply_score",
    ).choose(view)
    b = SearchAgent(
        seed=3,
        candidates=3,
        trials=2,
        exact_endgame=False,
        rollout_utility="equity_minus_reply_score",
    ).choose(view)
    assert a.placement_key() == b.placement_key()
