"""EX-014 correctness. Expected values come from Game.apply, not from the utility."""

from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent, _rollout_trial_value, make_agent
from scrabble_engine.endgame import (
    _clone_for_search,
    game_from_public_view,
    public_view_exact_eligible,
    solve_exact,
)
from scrabble_engine.evaluate import equity
from scrabble_engine.game import ENDGAME_DOUBLE, ENDGAME_TRANSFER, Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, generate_plays_max_score, pass_move
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile
from test_search_objective_audit import _going_out_game


def _hook(game: Game) -> Move:
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    return next(item for item in plays if [(p.row, p.col) for p in item.placements] == [(7, 8)])


def _apply_delta(game: Game, move: Move) -> int:
    player = game.turn
    opponent = 1 - player
    before = game.scores[player] - game.scores[opponent]
    child = _clone_for_search(game)
    child.apply(move)
    after = child.scores[player] - child.scores[opponent]
    return after - before


def _value(view, move, sampled, mode: str) -> float:
    after = view.board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_score",
        rollout_utility=mode,
        stats=SearchStats(candidates=1, trials=1),
    )


def _positive_reply_game(mode: str = ENDGAME_DOUBLE) -> Game:
    """T hooks center A. Opponent A can still play AA. The game ends before that reply."""
    from scrabble_engine.board import Board
    from scrabble_engine.tiles import make_bag

    pool = make_bag()

    def take(letter: str, blank: bool = False) -> Tile:
        for index, tile in enumerate(pool):
            if tile.is_blank == blank and (blank or tile.letter == letter):
                return pool.pop(index)
        raise AssertionError(letter)

    reserved = {(7, 6), (7, 8), (7, 9), (6, 7), (6, 8), (8, 7), (8, 8)}
    game = Game(Lexicon(["AT", "AA"]), seed=0, endgame_mode=mode)
    game.board = Board()
    game.board.place(7, 7, take("A"))
    game.racks[0] = [take("T")]
    game.racks[1] = [take("A")]
    row = col = 0
    while pool:
        if (row, col) not in reserved and game.board.grid[row][col] is None:
            tile = pool.pop()
            if tile.is_blank:
                tile = Tile("E", True)
            game.board.place(row, col, tile)
        else:
            col += 1
            if col == 15:
                col = 0
                row += 1
    game.bag = []
    game.scores = [0, 0]
    game.turn = 0
    game.consecutive_zeros = 0
    game.assert_tile_invariant()
    return game


def test_treatment_matches_apply_on_the_audit_fixture():
    game = _going_out_game()
    move = _hook(game)
    view = game.public_view()
    sampled = list(game.racks[1])
    assert move.score == 2
    assert sampled[0].value == 10
    delta = _apply_delta(game, move)
    assert delta == 22
    assert _value(view, move, sampled, "legacy") == 2
    assert _value(view, move, sampled, "root_playout_spread") == delta
    child = _clone_for_search(game)
    child.apply(move)
    assert child.end_reason == "playout"
    assert child.scores == [22, 0]
    assert child.adjustment["amount"] == 20


def test_prior_scores_are_not_added_again():
    game = _going_out_game()
    game.scores = [5, 3]
    move = _hook(game)
    delta = _apply_delta(game, move)
    assert delta == 22
    value = _value(game.public_view(), move, list(game.racks[1]), "root_playout_spread")
    assert value == delta
    assert value != 5 + 22 - 3


def test_positive_reply_is_not_subtracted_after_the_game_ends():
    game = _positive_reply_game()
    move = _hook(game)
    view = game.public_view()
    after = view.board.copy()
    after.place(7, 8, Tile("T"))
    reply = generate_plays_max_score(after, list(game.racks[1]), view.lexicon)
    assert reply.max_score > 0
    sampled = list(game.racks[1])
    legacy = _value(view, move, sampled, "legacy")
    treatment = _value(view, move, sampled, "root_playout_spread")
    delta = _apply_delta(game, move)
    assert treatment == delta
    assert treatment == move.score + 2 * sampled[0].value
    assert legacy == move.score - reply.max_score
    assert treatment != legacy
    child = _clone_for_search(game)
    child.apply(move)
    assert child.over is True
    assert child.end_reason == "playout"


def test_nonempty_bag_stays_on_legacy():
    words = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])
    game = Game.new(words, seed=11)
    assert len(game.bag) > 0
    view = game.public_view()
    move = generate_plays(view.board, view.rack, view.lexicon)[0]
    sampled = [Tile("A"), Tile("E"), Tile("I"), Tile("O"), Tile("N"), Tile("R"), Tile("S")]
    assert _value(view, move, sampled, "root_playout_spread") == _value(view, move, sampled, "legacy")


def test_nonempty_leave_on_an_empty_bag_stays_on_legacy():
    game = _going_out_game()
    view = game.public_view()
    view.rack = (Tile("T"), Tile("E"))
    move = Move(
        kind="play",
        placements=(Placement(7, 8, "T", False),),
        score=2,
        main_word="AT",
        direction="H",
        row=7,
        col=7,
    )
    sampled = [Tile("Q")]
    assert _value(view, move, sampled, "root_playout_spread") == _value(view, move, sampled, "legacy")


def test_partial_unseen_multiset_stays_on_legacy():
    game = _going_out_game()
    view = game.public_view()
    view.unseen = Counter({"Q": 1, "A": 1})
    move = _hook(game)
    sampled = [Tile("Q")]
    assert sum(view.unseen.values()) != view.opponent_rack_size
    assert _value(view, move, sampled, "root_playout_spread") == _value(view, move, sampled, "legacy")


def test_short_sample_stays_on_legacy():
    game = _going_out_game()
    view = game.public_view()
    move = _hook(game)
    assert _value(view, move, [], "root_playout_spread") == _value(view, move, [], "legacy")


def test_player_one_and_both_settlement_modes_match_apply():
    for mode in (ENDGAME_DOUBLE, ENDGAME_TRANSFER):
        game = _going_out_game()
        game.endgame_mode = mode
        game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game.turn = 1
        game.scores = [4, 9]
        move = _hook(game)
        view = game.public_view()
        assert view.player == 1
        sampled = list(game.racks[0])
        assert sampled[0].letter == "Q"
        delta = _apply_delta(game, move)
        assert delta == move.score + 2 * sampled[0].value
        assert _value(view, move, sampled, "root_playout_spread") == delta


def test_blank_face_value_is_zero_in_the_settlement():
    game = _going_out_game()
    blank = None
    for row in game.board.grid:
        for index, cell in enumerate(row):
            if cell is not None and cell.is_blank:
                blank = row[index]
                row[index] = None
                break
        if blank is not None:
            break
    assert blank is not None
    game.racks[1].append(Tile("?", True))
    game.board.sync_placed_count()
    game.assert_tile_invariant()
    move = _hook(game)
    sampled = list(game.racks[1])
    assert sum(tile.value for tile in sampled) == 10
    assert any(tile.is_blank for tile in sampled)
    delta = _apply_delta(game, move)
    assert delta == move.score + 20
    assert _value(game.public_view(), move, sampled, "root_playout_spread") == delta


def test_pass_and_exchange_stay_on_legacy():
    game = _going_out_game()
    view = game.public_view()
    sampled = [Tile("Q")]
    for move in (pass_move(), Move(kind="exchange", exchange=("T",))):
        assert _value(view, move, sampled, "root_playout_spread") == _value(view, move, sampled, "legacy")


def test_treatment_does_not_generate_a_reply(monkeypatch):
    def boom(*_args, **_kwargs):
        raise AssertionError("reply generation")

    monkeypatch.setattr("scrabble_engine.agents.generate_plays_max_score", boom)
    game = _going_out_game()
    move = _hook(game)
    stats = SearchStats(candidates=1, trials=1)
    after = game.board.copy()
    after.place(7, 8, Tile("T"))
    value = _rollout_trial_value(
        game.public_view(),
        move,
        after,
        [Tile("Q")],
        reply_eval="max_score",
        rollout_utility="root_playout_spread",
        stats=stats,
    )
    assert value == 22
    assert stats.opponent_reply_generations == 0
    assert stats.root_playout_trials == 1


def test_exact_endgame_supersedes_the_new_utility(monkeypatch):
    def boom(*_args, **_kwargs):
        raise AssertionError("rollout")

    monkeypatch.setattr("scrabble_engine.agents._rollout_trial_value", boom)
    game = _going_out_game()
    view = game.public_view()
    assert public_view_exact_eligible(view) is True
    agent = SearchAgent(seed=0, exact_endgame=True, rollout_utility="root_playout_spread")
    chosen = agent.choose(view)
    solved = solve_exact(game_from_public_view(view), root_player=0)
    assert solved.move is not None
    assert chosen.placement_key() == solved.move.placement_key()
    assert solved.score_diff == _apply_delta(game, solved.move)
    assert agent.root_playout_trials == 0


def test_empty_bag_above_the_exact_cap_still_reaches_rollout(monkeypatch):
    game = _going_out_game()
    moved = 0
    for row in game.board.grid:
        for index, cell in enumerate(row):
            if moved == 6:
                break
            if cell is None or cell.is_blank:
                continue
            if cell.letter == "A" and not cell.is_blank:
                continue
            row[index] = None
            game.racks[0].append(cell)
            moved += 1
        if moved == 6:
            break
    game.board.sync_placed_count()
    game.assert_tile_invariant()
    assert len(game.racks[0]) + len(game.racks[1]) == 8
    view = game.public_view()
    assert public_view_exact_eligible(view) is False
    calls = {"n": 0}
    real = _rollout_trial_value

    def wrapped(*args, **kwargs):
        calls["n"] += 1
        return real(*args, **kwargs)

    monkeypatch.setattr("scrabble_engine.agents._rollout_trial_value", wrapped)
    SearchAgent(
        seed=0,
        candidates=2,
        trials=1,
        exact_endgame=True,
        rollout_utility="root_playout_spread",
    ).choose(view)
    assert calls["n"] > 0


def test_legacy_default_is_unchanged():
    assert SearchAgent().rollout_utility == "legacy"
    assert make_agent("search").rollout_utility == "legacy"
    game = _going_out_game()
    move = _hook(game)
    assert _value(game.public_view(), move, [Tile("Q")], "legacy") == 2
    assert _apply_delta(game, move) == 22
    with pytest.raises(ValueError):
        SearchAgent(rollout_utility="not-a-mode")


def test_max_equity_ignores_root_playout_spread():
    game = _going_out_game()
    move = _hook(game)
    view = game.public_view()
    after = view.board.copy()
    after.place(7, 8, Tile("T"))
    sampled = [Tile("Q")]
    stats = SearchStats(candidates=1, trials=1)
    value = _rollout_trial_value(
        view,
        move,
        after,
        sampled,
        reply_eval="max_equity",
        rollout_utility="root_playout_spread",
        stats=stats,
    )
    assert value == equity(view.board, view.rack, move)
    assert value != _apply_delta(game, move)
    assert stats.root_playout_trials == 0
