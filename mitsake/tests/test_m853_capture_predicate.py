from types import SimpleNamespace

from scripts.m853_ismcts_transfer_worker import root_eligible


def test_capture_turn_filter_uses_ply_not_player_id():
    game = SimpleNamespace(
        over=False,
        turn=0,
        bag=[object() for _ in range(20)],
        racks=[[object() for _ in range(7)], [object() for _ in range(7)]],
    )
    assert root_eligible(game, object(), play_count=12, ply=4)
    assert not root_eligible(game, object(), play_count=12, ply=3)


def test_capture_predicate_preserves_other_registered_bounds():
    game = SimpleNamespace(
        over=False,
        turn=1,
        bag=[object() for _ in range(7)],
        racks=[[object() for _ in range(7)], [object() for _ in range(7)]],
    )
    assert not root_eligible(game, object(), play_count=12, ply=4)
    game.bag.append(object())
    assert not root_eligible(game, object(), play_count=11, ply=4)
