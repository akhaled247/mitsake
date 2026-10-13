"""Semantic locks for the search objective audit.

Expected numbers are hand arithmetic from tile faces, TILE_LEAVE, and
OPEN_TW_PENALTY. They are not computed by calling equity() or leave_value()
to obtain the oracle.
"""

import math
from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent, _rollout_trial_value, _sample_tiles
from scrabble_engine.board import Board
from scrabble_engine.endgame import _clone_for_search, public_view_exact_eligible, solve_exact
from scrabble_engine.evaluate import TILE_LEAVE, equity
from scrabble_engine.game import ENDGAME_DOUBLE, Game, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.match_eval import play_series_recorded
from scrabble_engine.moves import Move, PlaySearchSummary, generate_plays, pass_move
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile, make_bag
from test_endgame import _game_with_tiles


def _view(board, rack, lexicon, *, bag_count=40, opponent_rack_size=7):
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter({"E": opponent_rack_size}),
        opponent_rack_size=opponent_rack_size,
        bag_count=bag_count,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def test_rollout_equations_match_hand_arithmetic(monkeypatch):
    """legacy = score - reply + leave. equity mode = score + leave - exposure - reply."""
    monkeypatch.setattr(
        "scrabble_engine.agents.generate_plays_max_score",
        lambda board, rack, lexicon: PlaySearchSummary(max_score=4, count=1),
    )
    board = Board()
    # (0, 1) touches the corner TW. Leave is one S. Blank is not on the rack.
    move = Move(
        kind="play",
        placements=(Placement(0, 1, "A", False),),
        score=11,
        main_word="AA",
        direction="H",
        row=0,
        col=1,
    )
    rack = [Tile("A"), Tile("S")]
    lexicon = Lexicon(["AA"])
    view = _view(board, rack, lexicon)
    after = board.copy()
    after.place(0, 1, Tile("A"))
    stats = SearchStats(candidates=1, trials=1)
    # S leave is the table value 2.5. One consonant: no vowel/consonant penalty.
    assert TILE_LEAVE["S"] == 2.5
    leave = 2.5
    exposure = 3.0
    reply = 4
    legacy = _rollout_trial_value(
        view, move, after, [Tile("E")], reply_eval="max_score", rollout_utility="legacy", stats=stats
    )
    aligned = _rollout_trial_value(
        view,
        move,
        after,
        [Tile("E")],
        reply_eval="max_score",
        rollout_utility="equity_minus_reply_score",
        stats=SearchStats(candidates=1, trials=1),
    )
    assert legacy == 11 - reply + leave
    assert aligned == 11 + leave - exposure - reply
    assert legacy == 9.5
    assert aligned == 6.5
    assert equity(board, rack, move) == 11 + leave - exposure


def test_kept_blank_adds_its_leave_once():
    board = Board()
    move = Move(
        kind="play",
        placements=(Placement(7, 7, "A", False), Placement(7, 8, "T", False)),
        score=4,
        main_word="AT",
        direction="H",
        row=7,
        col=7,
    )
    rack = [Tile("A"), Tile("T"), Tile("?", True)]
    lexicon = Lexicon(["AT"])
    view = _view(board, rack, lexicon)
    after = board.copy()
    after.place(7, 7, Tile("A"))
    after.place(7, 8, Tile("T"))
    assert TILE_LEAVE["?"] == 18.0
    value = _rollout_trial_value(
        view,
        move,
        after,
        [Tile("Q")],
        reply_eval="max_score",
        rollout_utility="legacy",
        stats=SearchStats(candidates=1, trials=1),
    )
    # Q cannot form a word in this lexicon, so the reply term is 0.
    assert generate_plays(after, [Tile("Q")], lexicon) == []
    assert value == 4 - 0 + 18.0


def test_root_rank_and_rollout_modes_select_different_moves(monkeypatch):
    """Exposure changes the top-k order. legacy then ignores it. One slot hides the other move."""
    exposed = Move(
        kind="play",
        placements=(Placement(0, 1, "A", False), Placement(0, 2, "T", False)),
        score=20,
        main_word="AT",
        direction="H",
        row=0,
        col=1,
    )
    safe = Move(
        kind="play",
        placements=(Placement(7, 7, "A", False), Placement(7, 8, "T", False)),
        score=18,
        main_word="AT",
        direction="H",
        row=7,
        col=7,
    )
    lexicon = Lexicon(["AT"])
    rack = [Tile("A"), Tile("T")]
    assert equity(Board(), rack, exposed) == 17.0
    assert equity(Board(), rack, safe) == 18.0
    monkeypatch.setattr("scrabble_engine.agents.generate_plays", lambda board, rack, lexicon: [exposed, safe])
    monkeypatch.setattr(
        "scrabble_engine.agents.generate_plays_max_score",
        lambda board, rack, lexicon: PlaySearchSummary(max_score=0, count=0),
    )
    view = _view(Board(), rack, lexicon, bag_count=50)

    def choose(mode, candidates):
        return SearchAgent(
            seed=1,
            candidates=candidates,
            trials=1,
            exact_endgame=False,
            reply_eval="max_score",
            rollout_utility=mode,
        ).choose(view)

    assert choose("legacy", 2).score == 20
    assert choose("equity_minus_reply_score", 2).score == 18
    assert choose("legacy", 1).score == 18
    assert choose("equity_minus_reply_score", 1).score == 18


def test_samples_are_sequential_submultisets(monkeypatch):
    unseen = Counter({"A": 2, "B": 1, "?": 1})
    for seed in range(30):
        drawn = _sample_tiles(unseen, 3, __import__("random").Random(seed))
        assert len(drawn) == 3
        got = Counter("?" if tile.is_blank else tile.letter for tile in drawn)
        assert got["A"] <= 2 and got["B"] <= 1 and got["?"] <= 1
        assert sum(got.values()) == 3
    short = _sample_tiles(unseen, 9, __import__("random").Random(0))
    assert len(short) == 4

    game = Game.new(Lexicon(["AT", "TA"]), seed=4)
    view = game.public_view()
    assert sum(view.unseen.values()) == view.opponent_rack_size + view.bag_count
    assert sum(view.unseen.values()) > view.opponent_rack_size
    states = []
    real = _sample_tiles
    tile = view.rack[0]
    forced = Move(
        kind="play",
        placements=(Placement(7, 7, "A" if tile.is_blank else tile.letter, tile.is_blank),),
        score=1,
        main_word="AA",
        direction="H",
        row=7,
        col=7,
    )

    def wrapped(unseen_arg, size, rng):
        states.append(rng.getstate())
        assert size == view.opponent_rack_size
        assert dict(unseen_arg) == dict(view.unseen)
        return real(unseen_arg, size, rng)

    monkeypatch.setattr("scrabble_engine.agents.generate_plays", lambda board, rack, lexicon: [forced, forced])
    monkeypatch.setattr("scrabble_engine.agents._sample_tiles", wrapped)
    monkeypatch.setattr(
        "scrabble_engine.agents.generate_plays_max_score",
        lambda board, rack, lexicon: PlaySearchSummary(max_score=0, count=0),
    )
    SearchAgent(seed=2, candidates=2, trials=2, exact_endgame=False).choose(view)
    assert len(states) == 4
    assert states[0] != states[1]


def _going_out_game() -> Game:
    """Rack T hooks A on the center and empties the rack. Bag is empty. Lexicon is AT."""
    pool = make_bag()

    def take(letter: str) -> Tile:
        for index, tile in enumerate(pool):
            if not tile.is_blank and tile.letter == letter:
                return pool.pop(index)
        raise AssertionError(letter)

    reserved = {(7, 6), (7, 8), (7, 9), (6, 8), (8, 8)}
    game = Game(Lexicon(["AT"]), seed=0, endgame_mode=ENDGAME_DOUBLE)
    game.board = Board()
    game.board.place(7, 7, take("A"))
    game.racks[0] = [take("T")]
    game.racks[1] = [take("Q")]
    row = col = 0
    while pool:
        if (row, col) not in reserved and game.board.grid[row][col] is None:
            tile = pool.pop()
            # A rack blank has no designated letter. Board blanks must name one.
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


def test_one_ply_legacy_omits_the_playout_bonus():
    game = _going_out_game()
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    move = next(item for item in plays if [(p.row, p.col) for p in item.placements] == [(7, 8)])
    # New T is on an ordinary square. The center DW under the old A is not reused.
    assert move.score == 1 + 1
    after = view.board.copy()
    after.place(7, 8, Tile("T"))
    value = _rollout_trial_value(
        view,
        move,
        after,
        [Tile("Q")],
        reply_eval="max_score",
        rollout_utility="legacy",
        stats=SearchStats(candidates=1, trials=1),
    )
    assert value == 2
    game.apply(move)
    assert game.end_reason == "playout"
    assert game.adjustment["amount"] == 2 * 10
    assert game.scores[0] == 2 + 20


def test_exact_eligibility_boundary():
    lexicon = Lexicon(["AT"])

    def view(bag: int, own: int, opp: int) -> PublicView:
        return PublicView(
            board=Board(),
            rack=tuple(Tile("A") for _ in range(own)),
            unseen=Counter(),
            opponent_rack_size=opp,
            bag_count=bag,
            scores=(0, 0),
            player=0,
            lexicon=lexicon,
            endgame_mode=ENDGAME_DOUBLE,
            consecutive_zeros=0,
        )

    assert public_view_exact_eligible(view(0, 1, 5)) is True
    assert public_view_exact_eligible(view(0, 2, 4)) is True
    assert public_view_exact_eligible(view(0, 1, 6)) is False
    assert public_view_exact_eligible(view(1, 1, 1)) is False


def test_pass_line_beats_every_play_when_the_sixth_zero_is_next():
    """Rules oracle, independent of solve_exact.

    Start 10–5, zeros already 5. Pass deducts A+Q=11 and S=1.
    Scores become -1 and 4, spread -5. Playing lets S hook CATS and go out.
    """
    words = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"])
    game = _game_with_tiles(
        words,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
    )
    game.consecutive_zeros = 5
    passed = _clone_for_search(game)
    passed.apply(pass_move())
    assert passed.end_reason == "six_zeros"
    assert passed.scores == [-1, 4]
    assert passed.scores[0] - passed.scores[1] == -5

    play_spreads = []
    for move in generate_plays(game.board, game.racks[0], game.lexicon):
        child = _clone_for_search(game)
        child.apply(move)
        assert child.over is False
        replies = generate_plays(child.board, child.racks[1], child.lexicon)
        assert any(reply.main_word == "CATS" for reply in replies)
        reply = next(item for item in replies if item.main_word == "CATS")
        assert reply.score == 6
        child.apply(reply)
        assert child.end_reason == "playout"
        assert child.adjustment["amount"] == 20
        play_spreads.append(child.scores[0] - child.scores[1])
    assert play_spreads
    assert max(play_spreads) == -18
    assert -5 > max(play_spreads)


def test_exact_solver_selects_the_better_pass():
    words = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"])
    game = _game_with_tiles(
        words,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
    )
    game.consecutive_zeros = 5
    result = solve_exact(game)
    assert result.move is not None
    assert result.move.kind == "pass"
    assert result.score_diff == -5


def test_summarize_standard_error_matches_hand_calculation():
    from scrabble_engine.benchmark import summarize

    outcomes = [1.0, 0.0, 0.5]
    spreads = [3, -3, 0]
    report = summarize(outcomes, spreads)
    outcome_se = math.sqrt(0.25 / 3)
    spread_se = math.sqrt(3)
    assert report["games"] == 3
    assert report["wins"] == 1 and report["draws"] == 1 and report["losses"] == 1
    assert report["score_rate"] == 0.5
    assert report["mean_spread"] == 0
    assert report["score_rate_se"] == pytest.approx(outcome_se)
    assert report["spread_se"] == pytest.approx(spread_se)
    assert report["score_rate_ci95"] == pytest.approx([0.5 - 1.96 * outcome_se, 0.5 + 1.96 * outcome_se])
    assert report["spread_ci95"] == pytest.approx([-1.96 * spread_se, 1.96 * spread_se])


def test_mixed_truncation_drops_only_the_unfinished_game(monkeypatch, tmp_path):
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)

    def fake(game, agent_for_turn, *, max_turns=120):
        if game.seed % 2 == 0:
            game.scores = [30, 10]
            game.over = True
            game.end_reason = "playout"
            game.history = [{"player": 0, "notation": "8H AT 4", "score": 4, "scores": [30, 10], "end": "playout"}]
        else:
            game.scores = [9, 1]
            game.over = True
            game.end_reason = "turn_limit"
            game.history = [{"player": 0, "notation": "PASS", "score": 0, "scores": [9, 1], "end": None}]
        return game

    monkeypatch.setattr("scrabble_engine.match_eval.play_match", fake)
    path = tmp_path / "tiny.txt"
    path.write_text("at\n", encoding="utf-8")
    report = play_series_recorded(str(path), "greedy", "greedy", 2, 10, max_turns=5)
    assert report["scheduled_games"] == 2
    assert report["truncated_games"] == 1
    assert report["games"] == 1
    assert report["wins"] == 1
    assert report["mean_spread"] == 20
    unfinished = report["games_detail"][1]
    assert unfinished["truncated"] is True
    assert unfinished["agent_a_starts"] is False
    assert unfinished["pairing_key"] == 11
    assert unfinished["spread_a"] == 1 - 9
    assert unfinished["spread_a"] != report["mean_spread"]
