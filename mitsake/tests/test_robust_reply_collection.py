from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.robust_reply_collection import assign_profile_splits, select_game_position


def _opening_event(seed: int, profile: str = "macondo-hasty") -> dict:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=seed)
    view = game.public_view()
    return {
        "seed": seed,
        "game_index": 0,
        "turn_index": 0,
        "player": 0,
        "agent_id": "search",
        "move_score": 0,
        "move_kind": "play",
        "game_over": False,
        "acting_rack_before": "".join(tile.token() for tile in view.rack),
        "rack_sizes_before": [7, 7],
        "bag_count_before": len(game.bag),
        "scores_before": [0, 0],
        "board_before": ["." * 15 for _ in range(15)],
        "profile": profile,
    }


def test_position_extraction_reconstructs_public_unseen_tiles_without_hidden_rack() -> None:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    event = _opening_event(31)
    game = Game.new(lexicon, seed=31)
    assert len(generate_plays(game.board, game.racks[0], lexicon)) >= 12
    row = select_game_position([event], profile="macondo-hasty", seed=31, lexicon=lexicon)
    assert row is not None
    assert row["state"]["rack"] == list(event["acting_rack_before"])
    assert sum(row["state"]["unseen"].values()) == row["state"]["bag_count"] + 7
    assert "opponent_rack" not in row["state"]
    assert row["state"]["consecutive_zeros"] == 0


def test_profile_split_is_deterministic_and_balanced() -> None:
    positions = [
        {"profile": "macondo-simming", "seed": seed}
        for seed in range(100, 110)
    ]
    assign_profile_splits(positions)
    first = {row["seed"]: row["split"] for row in positions}
    assign_profile_splits(positions)
    assert first == {row["seed"]: row["split"] for row in positions}
    assert sum(row["split"] == "development" for row in positions) == 5
    assert sum(row["split"] == "heldout" for row in positions) == 5
