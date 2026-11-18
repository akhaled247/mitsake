"""Run M683 focused correctness gates and archive tiny-oracle parity."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-683_tier1_results.json"
LOG = EXP / "M-683_tier1_pytest_v2.log"


def atom(value) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def main() -> None:
    if OUT.exists() or LOG.exists():
        raise FileExistsError("refusing to overwrite M683 Tier 1 artifacts")
    command = [
        sys.executable, "-m", "pytest",
        "--override-ini", "addopts=",
        "tests/test_m683_information_mcts.py",
        "tests/test_m683_runtime.py", "-q",
    ]
    test = subprocess.run(
        command, cwd=ENGINE, capture_output=True, text=True, timeout=180, check=False
    )
    log_text = test.stdout + test.stderr
    LOG.write_text(log_text, encoding="utf-8")
    match = re.search(r"(\d+) passed", log_text)
    if test.returncode or not match:
        raise SystemExit(f"M683 focused correctness tests failed; inspect {LOG}")

    sys.path.insert(0, str(ENGINE))
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.m675_exact_search import SearchBudget
    from scrabble_engine.m683_exact import (
        multiset_root_value,
        physical_index_clairvoyant_root_value,
        physical_index_root_value,
    )
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.tiles import Tile

    lex = Lexicon(["A" * n for n in range(2, 16)])
    game = Game(lex, seed=0)
    game.board.grid = [[None for _ in range(15)] for _ in range(15)]
    for row in range(6):
        game.board.grid[row] = [Tile("A") for _ in range(15)]
    game.board.grid[6][:5] = [Tile("A") for _ in range(5)]
    game.board.grid[6][4] = None
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.board.sync_placed_count()
    game.turn = 0
    game.scores = [20, 18]
    game.racks = [[Tile("A"), Tile("A")], [Tile("A"), Tile("A")]]
    game.bag = [Tile("B"), Tile("C")]
    game.assert_tile_invariant()
    actions = generate_plays(game.board, game.racks[0], lex)
    first_action = actions[0]

    physical_budget = SearchBudget()
    physical = physical_index_root_value(
        game, root_player=0, first_action=first_action, budget=physical_budget
    )
    multiset_budget = SearchBudget()
    multiset = multiset_root_value(
        game, root_player=0, first_action=first_action, budget=multiset_budget
    )
    clairvoyant_budget = SearchBudget()
    clairvoyant = physical_index_clairvoyant_root_value(
        game, root_player=0, first_action=first_action, budget=clairvoyant_budget
    )
    if physical != multiset or physical > clairvoyant:
        raise AssertionError("M683 exact information-set oracle parity failed")

    payload = {
        "experiment": "M683",
        "status": "PASS",
        "focused_test_command": "python -m pytest tests/test_m683_information_mcts.py tests/test_m683_runtime.py -q",
        "focused_test_count": int(match.group(1)),
        "focused_test_output_sha256": hashlib.sha256(log_text.encode()).hexdigest(),
        "fixture": "deterministic full-inventory A-word board, two hidden bag tiles",
        "fixture_seed": 0,
        "legal_first_action_count": len(actions),
        "physical_index_value": atom(physical),
        "multiset_value": atom(multiset),
        "clairvoyant_upper_bound": atom(clairvoyant),
        "physical_index_expansions": physical_budget.expansions,
        "multiset_expansions": multiset_budget.expansions,
        "clairvoyant_expansions": clairvoyant_budget.expansions,
        "physical_equals_multiset": physical == multiset,
        "public_value_le_clairvoyant": physical <= clairvoyant,
        "cohort_seeds_used": False,
        "heldout_values_opened": False,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
