import json
import os
import subprocess
import sys
from pathlib import Path

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import generate_exchanges, generate_plays
from scrabble_engine.tiles import Tile, make_bag

ROOT = Path(__file__).resolve().parents[1]
TINY = ROOT / "tests" / "data" / "tiny.txt"


def test_budgeted_depth1_preserves_complete_search_choice_and_rng_when_uninterrupted():
    lexicon = load_wordlist(TINY)
    game = Game.new(lexicon, seed=1)
    control = SearchAgent(seed=918, candidates=6, trials=4)
    budgeted = SearchAgent(
        seed=918,
        candidates=6,
        trials=4,
        rollout_depth=1,
        total_decision_deadline_ms=10_000.0,
        search_decision_deadline_reserve_ms=15.0,
    )

    control_move = control.choose(game.public_view())
    budgeted_move = budgeted.choose(game.public_view())

    assert (budgeted_move.kind, budgeted_move.placement_key()) == (
        control_move.kind,
        control_move.placement_key(),
    )
    assert budgeted.rng.getstate() == control.rng.getstate()
    assert budgeted.last_stats.simulations == control.last_stats.simulations == 24


def run(*args: str, engine: str = "rust") -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = engine
    installed = Path(sys.executable).with_name("scrabble.exe")
    command = [str(installed), *args] if installed.exists() else [sys.executable, "-m", "scrabble_engine", *args]
    return subprocess.run(command, cwd=ROOT,
                          env=env, text=True, capture_output=True, check=False)


def finished_game() -> Game:
    lexicon = load_wordlist(TINY)
    game = Game(lexicon, seed=0)
    game.board = Board()
    pool = make_bag()

    def consume(tiles):
        for tile in tiles:
            index = next(i for i, candidate in enumerate(pool)
                         if candidate.is_blank == tile.is_blank and candidate.letter == tile.letter)
            pool.pop(index)

    for row, col, letter in ((7, 6, "C"), (7, 7, "A"), (7, 8, "T")):
        tile = Tile(letter)
        game.board.place(row, col, tile)
        consume([tile])
    game.racks = [[Tile("S")], [Tile("E") for _ in range(5)]]
    for rack in game.racks:
        consume(rack)
    row = col = 0
    while pool:
        while game.board.grid[row][col] is not None:
            col += 1
            if col == 15:
                col = 0
                row += 1
        tile = pool.pop()
        if tile.is_blank and tile.letter == "?":
            tile = Tile("E", True)
        game.board.place(row, col, tile)
    game.bag = []
    game.scores = [10, 5]
    game.turn = 0
    game.consecutive_zeros = 0
    game.over = False
    game.assert_tile_invariant()
    return game


def assert_cli_action_legal(game: Game, action: str) -> None:
    lexicon = game.lexicon
    from scrabble_engine.macondo_move import parse_macondo_play_line
    move = parse_macondo_play_line(game.board, action.strip(), lexicon)
    legal = generate_plays(game.board, game.racks[game.turn], lexicon)
    exchanges = generate_exchanges(game.racks[game.turn], len(game.bag))
    key = (move.kind, move.placement_key(), tuple(move.exchange))
    legal_keys = {(candidate.kind, candidate.placement_key(), tuple(candidate.exchange))
                  for candidate in legal + exchanges}
    assert key in legal_keys or move.kind == "pass"
    game.apply(move)


def test_installed_cli_exposes_opt_in_budget_and_preserves_default_path(tmp_path):
    game_path = tmp_path / "opening.json"
    new = run("new", "--lexicon", str(TINY), "--seed", "1", "--out", str(game_path))
    assert new.returncode == 0, new.stderr
    game = Game.load(game_path, load_wordlist(TINY))

    default = run("best", "--game", str(game_path), "--agent", "search", "--seed", "918")
    default_repeat = run("best", "--game", str(game_path), "--agent", "search", "--seed", "918")
    bounded = run("best", "--game", str(game_path), "--agent", "search", "--seed", "918",
                  "--decision-budget-ms", "10000")
    assert default.returncode == 0, default.stderr
    assert default_repeat.returncode == 0, default_repeat.stderr
    assert bounded.returncode == 0, bounded.stderr
    assert default_repeat.stdout == default.stdout
    assert bounded.stdout == default.stdout
    assert_cli_action_legal(Game.load(game_path, load_wordlist(TINY)), default.stdout)
    from scrabble_engine.macondo_move import parse_macondo_play_line
    bounded_move = parse_macondo_play_line(game.board, bounded.stdout.strip(), game.lexicon)
    assert bounded_move.kind in ("play", "exchange", "pass")
    assert_cli_action_legal(game, bounded.stdout)

    rejected = run("best", "--game", str(game_path), "--agent", "greedy",
                   "--decision-budget-ms", "100")
    assert rejected.returncode == 2
    assert "requires --agent search" in rejected.stderr
    too_small = run("best", "--game", str(game_path), "--agent", "search",
                    "--decision-budget-ms", "15")
    assert too_small.returncode == 2
    assert "greater than the 15 ms" in too_small.stderr
    python_engine = run("best", "--game", str(game_path), "--agent", "search",
                        "--decision-budget-ms", "100", engine="python")
    assert python_engine.returncode == 2
    assert "requires SCRABBLE_ENGINE=rust" in python_engine.stderr


def test_installed_cli_budget_keeps_a_play_fallback_at_opening_and_exact_boundary(tmp_path):
    opening_path = tmp_path / "opening.json"
    assert run("new", "--lexicon", str(TINY), "--seed", "1", "--out", str(opening_path)).returncode == 0
    opening = Game.load(opening_path, load_wordlist(TINY))
    assert generate_plays(opening.board, opening.racks[0], opening.lexicon)

    opening_result = run("best", "--game", str(opening_path), "--lexicon", str(TINY),
                          "--agent", "search", "--seed", "267", "--candidates", "6",
                          "--trials", "64", "--decision-budget-ms", "16")
    assert opening_result.returncode == 0, opening_result.stderr
    assert_cli_action_legal(opening, opening_result.stdout)
    assert opening_result.stdout.strip() != "PASS"

    endgame_path = tmp_path / "endgame.json"
    endgame = finished_game()
    endgame.save(endgame_path)
    exact_result = run("best", "--game", str(endgame_path), "--lexicon", str(TINY),
                       "--agent", "search", "--seed", "267", "--decision-budget-ms", "100")
    assert exact_result.returncode == 0, exact_result.stderr
    assert_cli_action_legal(endgame, exact_result.stdout)


def test_analyze_reports_applied_cooperative_budget(tmp_path):
    game_path = tmp_path / "analysis.json"
    assert run("new", "--lexicon", str(TINY), "--seed", "1", "--out", str(game_path)).returncode == 0
    result = run("analyze", "--game", str(game_path), "--seed", "918", "--candidates", "4",
                 "--trials", "2", "--decision-budget-ms", "100")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["decision_budget_ms"] == 100.0
    assert report["decision_deadline_overrun_ms"] >= 0
    assert report["rollout_depth_used"] == 1
    assert 0 <= report["completed_trials"] <= report["candidates"] * report["trials"]
    action = report["choice"]
    assert action
