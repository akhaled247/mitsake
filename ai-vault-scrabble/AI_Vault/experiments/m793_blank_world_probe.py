"""Find a legal late position whose prepared draw world includes a blank."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
os.environ["SCRABBLE_ENGINE"] = "rust"

import scrabble_native
from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import _rack_counts, generate_plays
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells

OUT = Path(__file__).with_name("M-793_blank_world_probe.json")


def run():
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    lexicon_path = ENGINE / "lexicons" / "nwl23.txt"
    lexicon = load_wordlist(lexicon_path)
    _ensure_trie(lexicon)
    selected = None
    policy = GreedyAgent()
    for seed in range(792008, 792108):
        game = Game.new(lexicon, seed=seed)
        for _ in range(300):
            if game.over:
                break
            view = game.public_view()
            unseen_total = view.bag_count + view.opponent_rack_size
            if (
                2 <= view.bag_count <= 7
                and 9 <= unseen_total <= 14
                and int(view.unseen.get("?", 0)) > 0
            ):
                selected = (seed, view)
                break
            game.apply(policy.choose(view))
            game.assert_tile_invariant()
        if selected is not None:
            break
    if selected is None:
        raise RuntimeError("no eligible late-game state with an unseen blank in the seed range")

    seed, view = selected
    tokens = [
        token
        for token, count in sorted(view.unseen.items())
        for _ in range(int(count))
    ]
    sampled = [token for token in tokens if token != "?"][: view.opponent_rack_size]
    residual = list(tokens)
    for token in sampled:
        residual.remove(token)
    if "?" not in residual:
        raise RuntimeError("failed to retain a blank in the residual draw bag")
    draw_order = sorted(residual, key=lambda token: (token != "?", token))
    move = generate_plays(view.board, view.rack, view.lexicon)[0]
    root = [
        (p.row, p.col, ord(p.letter) - ord("A"), bool(p.is_blank))
        for p in move.placements
    ]
    unseen = sorted(
        (str(token), int(count))
        for token, count in view.unseen.items()
        if count
    )
    serial, parallel = scrabble_native.diagnostic_parallel_depth_parity(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        sampled,
        draw_order,
        root,
        4,
    )
    result = {
        "seed": seed,
        "bag_count": view.bag_count,
        "tiles_unseen": view.bag_count + view.opponent_rack_size,
        "unseen_blank_count": int(view.unseen.get("?", 0)),
        "residual_blank_count": draw_order.count("?"),
        "blank_first_draw": draw_order[0] == "?",
        "serial_value": serial,
        "parallel_value": parallel,
        "exact_parity": parallel is not None and serial == parallel,
        "lexicon_sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
    }
    if not result["exact_parity"]:
        raise AssertionError(f"blank-world parity failed: {result}")
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    run()
