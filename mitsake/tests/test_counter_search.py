"""Independent move-generation oracle for EX-224 reply lookahead."""

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays, _rack_counts
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, scored_tuple_to_move
from scrabble_engine.tiles import Tile


def test_counter_search_rejects_unsupported_courts(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    for kwargs in ({"rollout_depth": 1}, {"rollout_depth": 4},
                   {"rollout_depth": 2, "depth2_reply_topk": 2}):
        with pytest.raises(ValueError):
            SearchAgent(depth2_inner_eval="counter_search", **kwargs)
    assert SearchAgent(rollout_depth=2, depth2_inner_eval="counter_search")._rust_rollout_eligible()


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
