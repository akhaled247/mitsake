"""Run M698 action-value parity and native SearchAgent feasibility gates."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent, rust_engine_enabled  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402
import scrabble_native.scrabble_native as native  # noqa: E402


def _fixture():
    lexicon = Lexicon(["A" * n for n in range(2, 16)])
    game = Game(lexicon, seed=698)
    game.board.grid = [[None for _ in range(15)] for _ in range(15)]
    for row in range(6):
        game.board.grid[row] = [Tile("A") for _ in range(15)]
    game.board.grid[6][:5] = [Tile("A") for _ in range(5)]
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.board.sync_placed_count()
    game.turn = 0
    game.scores = [20, 18]
    game.racks = [[Tile("A"), Tile("A")], [Tile("A"), Tile("A")]]
    game.bag = [Tile("B")]
    game.assert_tile_invariant()
    return game


def _move_record(move):
    return {
        "kind": move.kind,
        "placements": [
            [item.row, item.col, item.letter, item.is_blank]
            for item in move.placements
        ],
        "score": move.score,
        "exchange": list(move.exchange),
    }


def main() -> None:
    if not rust_engine_enabled():
        raise SystemExit("Tier 1 requires SCRABBLE_ENGINE=rust")
    required = ("search_choose", "search_choose_depth2")
    if not all(hasattr(native, name) for name in required):
        raise SystemExit("loaded native extension lacks required search entry points")

    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_m675_information_set.py",
         "tests/test_m681_root_policy.py", "tests/test_m698_search_audit.py", "-q"],
        cwd=ROOT / "mitsake", capture_output=True, text=True, timeout=180,
    )
    if tests.returncode:
        raise SystemExit(f"M698 focused correctness tests failed:\n{tests.stdout}\n{tests.stderr}")

    game = _fixture()
    view = game.public_view(0)
    legal = set(generate_plays(view.board, view.rack, view.lexicon))
    started = time.monotonic()
    arms = []
    for depth in (1, 2):
        agent = SearchAgent(
            seed=6980001,
            candidates=6,
            trials=4,
            exact_endgame=False,
            reply_eval="max_score",
            rollout_utility="legacy",
            rollout_depth=depth,
            rollout_depth_ms_cap=2500.0,
            candidate_pool="equity",
        )
        move = agent.choose(view)
        if move.kind == "play" and move not in legal:
            raise SystemExit(f"depth-{depth} returned an illegal root action")
        arms.append({"depth": depth, "move": _move_record(move),
                     "wall_seconds": agent.last_stats.wall_seconds,
                     "stats": agent.last_stats.to_dict()})

    result = {
        "experiment": "M698",
        "tier1": "PASS",
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "native_extension_path": str(Path(native.__file__).resolve()),
        "native_extension_sha256": hashlib.sha256(Path(native.__file__).read_bytes()).hexdigest(),
        "rust_engine_enabled": True,
        "smoke_fixture_legal_plays": len(legal),
        "search_arms": arms,
        "focused_pytest_return_code": tests.returncode,
        "focused_pytest_output": tests.stdout.strip(),
        "elapsed_seconds": time.monotonic() - started,
        "note": "synthetic native smoke only; no M698 source seeds or strength outcomes",
    }
    out = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-698_tier1_results.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite Tier 1 record: {out}")
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
