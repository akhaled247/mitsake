"""Compare the serial and parallel Rust depth evaluators on real fixed worlds."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import _rack_counts, generate_plays
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells

import importlib.util

import scrabble_native

M792_SCRIPT = Path(__file__).with_name("m792_seedless_pilot.py")
SPEC = importlib.util.spec_from_file_location("m792_seedless_pilot", M792_SCRIPT)
M792 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M792)

OUT = Path(__file__).with_name("M-793_fixed_world_parity.json")


def root_key(move):
    return [
        (p.row, p.col, ord(p.letter) - ord("A"), bool(p.is_blank))
        for p in move.placements
    ]


def run():
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    lexicon = load_wordlist(ENGINE / "lexicons" / "nwl23.txt")
    _ensure_trie(lexicon)
    positions, source_seeds = M792.collect_positions(lexicon)
    rows = []
    for label, view in positions:
        if not label.startswith("late_bag_"):
            continue
        tokens = [
            token
            for token, count in sorted(view.unseen.items())
            for _ in range(int(count))
        ]
        nonblanks = [token for token in tokens if token != "?"]
        blanks = [token for token in tokens if token == "?"]
        sampled = (nonblanks + blanks)[: view.opponent_rack_size]
        residual = list(tokens)
        for token in sampled:
            residual.remove(token)
        draw_order = sorted(residual, key=lambda token: (token != "?", token))
        move = generate_plays(view.board, view.rack, view.lexicon)[0]
        packed_board = pack_board_cells(view.board)
        initial_tile_count = (
            view.board.tile_count()
            + len(view.rack)
            + sum(int(count) for count in view.unseen.values())
        )
        if initial_tile_count != 100:
            raise AssertionError(f"public tile count is {initial_tile_count} in {label}")
        unseen = sorted(
            (str(token), int(count))
            for token, count in view.unseen.items()
            if count
        )
        result = scrabble_native.diagnostic_parallel_depth_parity(
            packed_board,
            _rack_counts(view.rack),
            unseen,
            sampled,
            draw_order,
            root_key(move),
            4,
        )
        serial, parallel = result
        if parallel is None or abs(serial - parallel) > 1e-12:
            raise AssertionError(
                f"serial/parallel mismatch on {label}: {serial} vs {parallel}"
            )
        rows.append(
            {
                "label": label,
                "bag_count": view.bag_count,
                "tiles_unseen": view.bag_count + view.opponent_rack_size,
                "public_tile_count": initial_tile_count,
                "root_move": move.main_word,
                "sampled_blanks": sampled.count("?"),
                "residual_blanks": draw_order.count("?"),
                "blank_draw_first": bool(draw_order and draw_order[0] == "?"),
                "serial_value": serial,
                "parallel_value": parallel,
                "exact_parity": serial == parallel,
            }
        )
    if len(rows) != 6 or sorted(row["bag_count"] for row in rows) != list(range(2, 8)):
        raise AssertionError("late-game fixture coverage must include bag counts 2 through 7")
    artifact = {
        "experiment": "M793 fixed-world serial/parallel evaluator parity",
        "source_seeds": source_seeds,
        "lexicon_sha256": hashlib.sha256(
            (ENGINE / "lexicons" / "nwl23.txt").read_bytes()
        ).hexdigest(),
        "fixture_count": len(rows),
        "all_exact_parity": all(row["exact_parity"] for row in rows),
        "bag_coverage": sorted(row["bag_count"] for row in rows),
        "fixtures_with_residual_blank": sum(row["residual_blanks"] > 0 for row in rows),
        "fixtures_with_blank_first_draw": sum(row["blank_draw_first"] for row in rows),
        "rows": rows,
    }
    OUT.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in artifact.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    run()
