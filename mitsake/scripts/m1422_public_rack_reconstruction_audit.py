"""Audit whether M1373 unseen-count features expose the bag-empty opponent rack."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
import m1422_endgame_label_alignment as m1422  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.tiles import DISTRIBUTION  # noqa: E402
from m1243_spatial_value import _rack_and_unseen  # noqa: E402

START, GAMES = 142200001, 200
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M1422_public_rack_reconstruction_audit.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    m1422.LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                        name="NWL23", path=default_lexicon_path())
    progress_path = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M1422_progress.jsonl"
    seeds = [int(json.loads(line)["seed"]) for line in progress_path.read_text(
        encoding="utf-8-sig").splitlines() if line.strip()]
    roots = 0
    mismatches = []
    for seed in seeds:
        game, tiles, _ = m1422.first_root(seed, START)
        if game is None or not (7 <= tiles <= 14):
            continue
        roots += 1
        player = game.turn
        view = game.public_view(player)
        board = "".join("." if tile is None else tile.token()
                        for row in view.board.grid for tile in row)
        rack = [tile.token() for tile in view.rack]
        _, unseen = _rack_and_unseen(board, rack)
        inferred = {letter: int(round(float(count) * 100))
                    for letter, count in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ?", unseen)}
        actual = Counter(tile.token().upper() for tile in game.racks[1 - player])
        expected = {letter: int(DISTRIBUTION[letter]) - sum(
            1 for char in board if ("?" if char.islower() else char) == letter)
            - sum(1 for token in rack if token.upper() == letter)
                    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"}
        if inferred != expected or any(inferred[key] != actual.get(key, 0) for key in inferred):
            mismatches.append(seed)
    if roots != GAMES:
        raise RuntimeError(f"expected 200 eligible roots, replay produced {roots}")
    result = {"experiment": "M1422", "audit": "public_bagless_rack_reconstruction",
        "roots_checked": roots, "exact_unseen_count_matches_hidden_opponent_rack": len(mismatches) == 0,
        "mismatch_count": len(mismatches), "mismatch_seeds": mismatches,
        "meaning": "At bag zero, public board plus acting rack and standard tile inventory uniquely determine the opponent rack; M1373 unseen-count features contain that exact multiset.",
        "m1422_progress_sha256": sha(progress_path),
        "m1373_source_sha256": sha(ROOT / "training/m1373_spatial_outcome.py"),
        "runner_sha256": sha(Path(__file__))}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if mismatches:
        raise RuntimeError("public rack reconstruction did not match the hidden rack")


if __name__ == "__main__":
    main()
