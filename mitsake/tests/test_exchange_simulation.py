from dataclasses import replace
import pytest
from scrabble_engine.exchange_simulation import simulate_public_action
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, pass_move
from test_endgame import _hook_cats_position


def test_terminal_play_uses_real_settlement_and_preserves_view():
    game = _hook_cats_position()
    view = game.public_view()
    before = game.to_dict()
    action = next(m for m in generate_plays(view.board, view.rack, view.lexicon) if m.main_word == 'CATS')
    actual = simulate_public_action(view, action, world_seed=1)
    expected = _hook_cats_position()
    expected.apply(action)
    assert actual.complete and actual.turns == 1
    assert actual.final_spread == expected.scores[0] - expected.scores[1]
    assert game.to_dict() == before


def test_capped_trajectory_has_no_scored_result():
    game = Game.new(Lexicon([]), seed=4)
    result = simulate_public_action(game.public_view(), pass_move(), world_seed=5,
                                    continuation=lambda _:pass_move(), max_turns=1)
    assert not result.complete and result.final_spread is None
    assert result.reason == 'turn_cap'


def test_exchange_and_continuation_receive_public_views_with_legal_inventory():
    game = Game.new(Lexicon([]), seed=7)
    view = game.public_view()
    token = '?' if view.rack[0].is_blank else view.rack[0].letter
    observed = []
    def policy(public):
        assert sum(public.unseen.values()) == public.bag_count + public.opponent_rack_size
        observed.append((public.player, public.bag_count, public.scores))
        return pass_move()
    result = simulate_public_action(view, Move(kind='exchange',exchange=(token,)),
                                    world_seed=12, continuation=policy)
    assert result.complete and result.reason == 'six_zeros'
    assert observed[0][0] == 1-view.player
    assert observed[0][1] == view.bag_count


def test_same_public_world_is_repeatable_independent_of_unseen_mapping_order():
    view = Game.new(Lexicon([]), seed=2).public_view()
    kwargs = dict(world_seed=88, continuation=lambda _:pass_move())
    first = simulate_public_action(view, pass_move(), **kwargs)
    second = simulate_public_action(replace(view, unseen=dict(reversed(list(view.unseen.items())))), pass_move(), **kwargs)
    assert (first.complete,first.final_spread,first.turns,first.reason) == (second.complete,second.final_spread,second.turns,second.reason)


def test_rejects_public_inventory_mismatch():
    view = Game.new(Lexicon([])).public_view()
    with pytest.raises(ValueError):
        simulate_public_action(replace(view,bag_count=view.bag_count+1),pass_move(),world_seed=0)
