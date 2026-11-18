from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import pass_move


class _PassAgent:
    def choose(self, view):
        return pass_move()


def test_search_public_snapshot_and_delayed_opponent_rack_are_separate_turn_fields():
    game = Game.new(get_cached_lexicon(default_lexicon_path()), seed=7270401)
    events = []
    play_match(
        game,
        lambda _player: _PassAgent(),
        max_turns=2,
        turn_observer=events.append,
        rack_capture_player=1,
        public_view_capture_player=0,
    )

    assert len(events) == 2
    search_turn, opponent_turn = events
    assert search_turn["player"] == 0
    assert "public_view_before" in search_turn
    assert "move_before" in search_turn
    assert "acting_rack_before" not in search_turn
    assert not ({"rack0", "rack1", "bag", "ordered_bag"} & set(search_turn["move_before"]))
    assert opponent_turn["player"] == 1
    assert "public_view_before" not in opponent_turn
    assert "acting_rack_before" in opponent_turn
    view = search_turn["public_view_before"]
    assert set(view) == {
        "board", "rack", "unseen", "opponent_rack_size", "bag_count", "scores",
        "player", "endgame_mode", "consecutive_zeros",
    }
    assert not ({"actual_rack", "opponent_rack", "hidden_rack", "bag_order"} & set(view))
