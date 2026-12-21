import pytest
from scripts import m961_m752_16vs4_clone_memo_profile as m961
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move


def test_fixture_seeds_are_twenty_and_disjoint_from_prior_cohorts():
    assert len(m961.FIXTURE_SEEDS) == 20
    assert m961.FIXTURE_SEEDS == tuple(range(96100101, 96100121))
    assert set(m961.FIXTURE_SEEDS).isdisjoint(range(7520001, 7520005))
    assert set(m961.FIXTURE_SEEDS).isdisjoint(range(91700101, 91700113))
    assert set(m961.FIXTURE_SEEDS).isdisjoint(range(96000101, 96000121))
    assert 20299175 not in m961.FIXTURE_SEEDS
    assert m961.seed_exclusion_errors() == []


def test_cli_refuses_without_flags():
    assert m961.main([]) == 2


def test_cli_refuses_execute_when_validate_only_also_set():
    assert m961.main(["--validate-only", "--execute"]) == 2


@pytest.mark.parametrize("preexist_sentinel", [False, True])
def test_validate_only_does_not_call_choose(monkeypatch, tmp_path, preexist_sentinel):
    calls: list[str] = []

    def boom(*_args, **_kwargs):
        calls.append("choose")
        raise AssertionError("choose must not run during validate-only")

    jsonl = tmp_path / "m961-validate-only.jsonl"
    json_out = tmp_path / "m961-validate-only.json"
    sentinel = b"m961-validate-only-sentinel-do-not-overwrite\n"
    if preexist_sentinel:
        jsonl.write_bytes(sentinel)
        json_out.write_bytes(sentinel)

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent.choose", boom)
    monkeypatch.setattr("scrabble_engine.agents.GreedyAgent.choose", boom)
    monkeypatch.setattr(m961, "JSONL_OUT", jsonl)
    monkeypatch.setattr(m961, "JSON_OUT", json_out)
    payload = m961.validate_only()
    assert calls == []
    assert payload["validate_only"] is True
    assert payload["choose_invoked"] is False
    assert payload["wrote_artifacts"] is False
    assert payload["official_seed_20299175_used"] is False
    if preexist_sentinel:
        assert jsonl.read_bytes() == sentinel
        assert json_out.read_bytes() == sentinel
    else:
        assert not jsonl.exists()
        assert not json_out.exists()


def test_clone_game_shares_lexicon_and_leaves_original_mutable_state():
    lexicon = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT"])
    game = Game.new(lexicon, seed=1)
    bag0 = [tile.token() for tile in game.bag]
    racks0 = [[tile.token() for tile in rack] for rack in game.racks]
    scores0 = list(game.scores)
    turn0 = game.turn
    zeros0 = game.consecutive_zeros
    grid0 = [
        [cell.token() if cell is not None else None for cell in row]
        for row in game.board.grid
    ]
    history0 = list(game.history)

    clone = m961.clone_game(game)
    assert clone is not game
    assert clone.lexicon is game.lexicon
    assert clone.board is not game.board
    assert clone.bag is not game.bag
    assert clone.racks is not game.racks
    assert clone.scores is not game.scores
    clone.apply(Move(kind="pass"))

    assert game.lexicon is lexicon
    assert [tile.token() for tile in game.bag] == bag0
    assert [[tile.token() for tile in rack] for rack in game.racks] == racks0
    assert list(game.scores) == scores0
    assert game.turn == turn0
    assert game.consecutive_zeros == zeros0
    assert [
        [cell.token() if cell is not None else None for cell in row]
        for row in game.board.grid
    ] == grid0
    assert list(game.history) == history0
    assert clone.turn != turn0 or clone.consecutive_zeros != zeros0
    assert m961.legal_move(game, Move(kind="pass")) is True
    assert game.turn == turn0
    assert list(game.history) == history0
