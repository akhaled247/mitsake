"""Independent move-generation oracle for EX-224 reply lookahead."""

import math
import statistics
import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays, _rack_counts
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, scored_tuple_to_move
from scrabble_engine.tiles import Tile


def test_counter_search_rejects_unsupported_courts(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    for mode in ("counter_search", "counter_search_expected", "counter_search_expected4", "counter_search_racing"):
        for kwargs in ({"rollout_depth": 1}, {"rollout_depth": 4},
                       {"rollout_depth": 2, "depth2_reply_topk": 2}):
            with pytest.raises(ValueError):
                SearchAgent(depth2_inner_eval=mode, **kwargs)
        assert SearchAgent(rollout_depth=2, depth2_inner_eval=mode)._rust_rollout_eligible()


@pytest.mark.parametrize("word", ["CAT", "AT", "RAT"])
def test_counter_reply_matches_python_continuation_oracle(word):
    import scrabble_native

    lex = Lexicon(["AT", "TA", "CAT", "CATS", "AS", "SAT", "RAT", "RATS", "ART", "TAR", "STAR", "TARS", "CAR", "CARS", "SCAR"])
    board = Board()
    for col, letter in enumerate(word, 7):
        board.place(7, col, Tile(letter))
    opponent = [Tile(c) for c in "CS"]
    own = [Tile(c) for c in "ART"]
    _ensure_trie(lex)
    packed_reply, packed_counter = scrabble_native.counter_search_reply(
        pack_board_cells(board), _rack_counts(opponent), _rack_counts(own), pack_cross_masks(board, lex)
    )
    reply = scored_tuple_to_move(packed_reply) if packed_reply is not None else None
    counter = scored_tuple_to_move(packed_counter) if packed_counter is not None else None
    replies = generate_plays(board, opponent, lex)
    # Every reply whose score is strictly above the boundary must be examined.
    boundary = sorted((m.score for m in replies), reverse=True)[min(2, len(replies) - 1)]
    assert reply is not None and reply.score >= boundary
    after = board.copy()
    for p in reply.placements:
        after.place(p.row, p.col, Tile(p.letter, p.is_blank))
    expected_counter = max((m.score for m in generate_plays(after, own, lex)), default=0)
    assert (counter.score if counter else 0) == expected_counter
    if counter:
        assert counter.placement_key() in {m.placement_key() for m in generate_plays(after, own, lex)}
    chosen_value = expected_counter - reply.score
    for alternative in replies:
        if alternative.score <= boundary:
            continue
        other_board = board.copy()
        for p in alternative.placements:
            other_board.place(p.row, p.col, Tile(p.letter, p.is_blank))
        best = max((m.score for m in generate_plays(other_board, own, lex)), default=0)
        assert chosen_value <= best - alternative.score


def test_counter_search_no_reply():
    import scrabble_native

    lex = Lexicon(["AT"])
    board = Board()
    _ensure_trie(lex)
    reply, counter = scrabble_native.counter_search_reply(
        pack_board_cells(board), _rack_counts([Tile("Q")]),
        _rack_counts([Tile("A"), Tile("T")]), pack_cross_masks(board, lex)
    )
    assert reply is None
    assert scored_tuple_to_move(counter).score == 4


@pytest.mark.parametrize("cap", [1200.0, 0.0])
def test_counter_search_agent_returns_legal_move_and_reports_cap(monkeypatch, cap):
    from scrabble_engine.lexicon import load_wordlist, default_lexicon_path
    from scrabble_engine.repo_layout import AI_VAULT_ROOT
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from scrabble_engine.rules import score_placements

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(AI_VAULT_ROOT / "experiments" / "sample_opening.json", lex)
    view = game.public_view(0)
    agent = SearchAgent(seed=224, candidates=2, trials=1, rollout_depth=2,
                        rollout_depth_ms_cap=cap, exact_endgame=False,
                        depth2_inner_eval="counter_search")
    move = agent.choose(view)
    assert move.kind == "play"
    assert score_placements(view.board, move.placements, lex).score == move.score
    stats = agent.last_stats
    assert stats.depth2_trials_full + stats.depth2_trials_fallback_depth1 == 2
    if cap == 0:
        assert stats.depth2_cap_hit and stats.depth2_trials_full == 0
    else:
        assert stats.depth2_trials_full > 0


@pytest.mark.parametrize("mode", ["counter_search_expected", "counter_search_expected4", "counter_search_racing"])
def test_expected_counter_search_agent_returns_legal_move(monkeypatch, mode):
    from scrabble_engine.lexicon import load_wordlist, default_lexicon_path
    from scrabble_engine.repo_layout import AI_VAULT_ROOT
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening
    from scrabble_engine.rules import score_placements

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(AI_VAULT_ROOT / "experiments" / "sample_opening.json", lex)
    view = game.public_view(0)
    agent = SearchAgent(seed=507, candidates=2, trials=1, rollout_depth=2,
                        rollout_depth_ms_cap=1200.0, exact_endgame=False,
                        depth2_inner_eval=mode)
    move = agent.choose(view)
    assert move.kind == "play"
    assert score_placements(view.board, move.placements, lex).score == move.score
    stats = agent.last_stats
    assert stats.depth2_trials_full + stats.depth2_trials_fallback_depth1 == 2
    assert stats.depth2_trials_full > 0


def test_native_expected_reply_values_match_fixed_world_exhaustive_reference():
    import scrabble_native

    lex = Lexicon(["AT", "TA", "CAT", "CATS", "AS", "SAT", "RAT", "RATS", "ART", "TAR", "STAR", "TARS", "CAR", "CARS", "SCAR"])
    board = Board()
    for col, letter in enumerate("CAT", 7):
        board.place(7, col, Tile(letter))
    opponent = [Tile(c) for c in "CS"]
    own = [Tile(c) for c in "ART"]
    residual = list("AEINORSTL")
    worlds = [
        residual,
        list(reversed(residual)),
        [residual[index] for index in (3, 0, 6, 2, 8, 1, 7, 4, 5)],
    ]
    _ensure_trie(lex)
    native_values, selected_index = scrabble_native.counter_search_expected_reply_values(
        pack_board_cells(board),
        _rack_counts(opponent),
        _rack_counts(own),
        [(token, 1) for token in residual],
        pack_cross_masks(board, lex),
        worlds,
    )
    world_rows = scrabble_native.counter_search_expected_reply_world_values(
        pack_board_cells(board),
        _rack_counts(opponent),
        _rack_counts(own),
        [(token, 1) for token in residual],
        pack_cross_masks(board, lex),
        worlds,
    )
    assert len(native_values) >= 2
    assert [row[0] for row in world_rows] == [row[0] for row in native_values]
    assert all(len(values) == len(worlds) == len(timings) for _, values, timings in world_rows)
    assert all(math.isfinite(t) and t >= 0 for _, _, timings in world_rows for t in timings)

    def reference_value(reply):
        after = board.copy()
        for placement in reply.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        counter_scores = []
        for order in worlds:
            own_rack = list(own)
            own_need = min(max(0, 7 - len(own)), len(residual))
            own_rack.extend(Tile(token) for token in order[:own_need])
            counter_scores.append(max((move.score for move in generate_plays(after, own_rack, lex)), default=0))
        return sum(counter_scores) / len(worlds) - reply.score, counter_scores

    decoded = []
    observed_world_scores = []
    for (packed, native_value), (world_packed, world_values, _) in zip(native_values, world_rows):
        assert packed == world_packed
        reply = scored_tuple_to_move(packed)
        expected, counter_scores = reference_value(reply)
        assert native_value == pytest.approx(expected, abs=1e-9)
        assert world_values == pytest.approx([score - reply.score for score in counter_scores], abs=1e-9)
        assert statistics.mean(world_values) == pytest.approx(native_value, abs=1e-9)
        decoded.append((reply, expected))
        observed_world_scores.append(counter_scores)
    expected_index = min(range(len(decoded)), key=lambda index: decoded[index][1])
    assert selected_index == expected_index
    assert any(len(set(scores)) > 1 for scores in observed_world_scores)

    raced_values, raced_index = scrabble_native.counter_search_expected_reply_values(
        pack_board_cells(board),
        _rack_counts(opponent),
        _rack_counts(own),
        [(token, 1) for token in residual],
        pack_cross_masks(board, lex),
        worlds,
        racing=True,
    )
    assert 1 <= len(raced_values) <= len(native_values)
    assert raced_index == min(range(len(raced_values)), key=lambda i: raced_values[i][1])
    assert all(packed in [row[0] for row in native_values] for packed, _ in raced_values)
