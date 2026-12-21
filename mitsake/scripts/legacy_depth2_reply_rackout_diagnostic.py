"""Asset-free legacy depth-2 opponent rack-out fidelity diagnostic.

Frozen protocol:
ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-legacy-depth2-reply-rackout-preregistration.md

Read-only: synthetic in-memory lexicon, one Game-invariant bagless fixture,
one hidden opponent rack, diagnostic RNG 0. Does not load NWL23, reserve
official seeds, play matches, or edit engine/tests/champion defaults.

The native diagnostic is invoked once, after the fixture and oracles are
recorded. The fixture is not adjusted after that call.
"""
from __future__ import annotations

import hashlib
import json
import platform
import random
import sys
from copy import deepcopy
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))

from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, Game
from scrabble_engine.rules import IllegalMove
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    _ensure_trie,
    _rack_counts,
    native_best_play,
    native_diagnostic_depth2_trial_value,
    native_game_apply,
    native_list_plays,
    pack_board_cells,
)
from scrabble_engine.tiles import LETTERS, Tile, make_bag

CHECKPOINT_DIR = REPO / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints"
PREREG = CHECKPOINT_DIR / "2026-12-10-legacy-depth2-reply-rackout-preregistration.md"
JSON_OUT = CHECKPOINT_DIR / "2026-12-10-legacy-depth2-reply-rackout-profile.json"

WORDS = ("CAT", "CATS", "QI")
INTENTIONAL_BOARD = ((7, 6, "C"), (7, 7, "A"), (7, 8, "T"), (10, 7, "Q"))
ROOT_RACK = ("S", "X")
OPPONENT_RACK = ("I",)
PLAY_LETTERS = frozenset("ACIQSTX")
DUMP_ROWS = 6
CORNER_DUMP = ((14, 0), (14, 1), (14, 2))
DIAGNOSTIC_RNG = 0
BLANK_DESIGNATION = "J"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def native_extension_path():
    import scrabble_native

    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    return Path(module.__file__).resolve()


def consume(pool: list[Tile], needed: list[Tile]) -> None:
    for tile in needed:
        for index, candidate in enumerate(pool):
            if candidate.is_blank == tile.is_blank and candidate.letter == tile.letter:
                pool.pop(index)
                break
        else:
            raise RuntimeError(f"missing tile {tile.token()}")


def designate_board_blank(tile: Tile) -> Tile:
    if tile.is_blank and tile.letter == "?":
        return Tile(BLANK_DESIGNATION, True)
    return tile


def dump_is_dead(tile: Tile) -> bool:
    letter = BLANK_DESIGNATION if tile.is_blank else tile.letter
    return letter not in PLAY_LETTERS


def placement_record(move, rack_size: int) -> dict:
    return {
        "kind": move.kind,
        "score": int(move.score),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": int(move.row),
        "col": int(move.col),
        "placements": [
            {
                "row": int(item.row),
                "col": int(item.col),
                "letter": item.letter,
                "is_blank": bool(item.is_blank),
            }
            for item in move.placements
        ],
        "outplay": len(move.placements) == rack_size,
    }


def native_key(move) -> list[tuple[int, int, int, bool]]:
    return [
        (item.row, item.col, LETTERS.index(item.letter), bool(item.is_blank))
        for item in move.placements
    ]


def game_snapshot(game: Game) -> dict:
    payload = game.to_dict()
    return {
        "endgame_mode": game.endgame_mode,
        "turn": game.turn,
        "scores": tuple(game.scores),
        "consecutive_zeros": game.consecutive_zeros,
        "over": game.over,
        "end_reason": game.end_reason,
        "rack0": [tile.token() for tile in game.racks[0]],
        "rack1": [tile.token() for tile in game.racks[1]],
        "bag": [tile.token() for tile in game.bag],
        "board": pack_board_cells(game.board),
        "rng_state": payload["rng_state"],
    }


def clone_game(game: Game) -> Game:
    return Game.from_dict(deepcopy(game.to_dict()), game.lexicon)


def build_fixture() -> tuple[Game, Lexicon]:
    lexicon = Lexicon(list(WORDS), name="legacy-depth2-reply-rackout-memory")
    pool = make_bag()
    game = Game(lexicon, seed=0, endgame_mode=ENDGAME_DOUBLE)
    game.board = Board()
    intentional = [Tile(letter) for _, _, letter in INTENTIONAL_BOARD]
    consume(pool, intentional)
    for row, col, letter in INTENTIONAL_BOARD:
        game.board.place(row, col, Tile(letter))
    racks = [
        [Tile(letter) for letter in ROOT_RACK],
        [Tile(letter) for letter in OPPONENT_RACK],
    ]
    for rack in racks:
        consume(pool, rack)
    leftovers = [designate_board_blank(tile) for tile in pool]
    dump_cells = [(row, col) for row in range(DUMP_ROWS) for col in range(15)]
    dump_cells.extend(CORNER_DUMP)
    if len(leftovers) != len(dump_cells):
        raise RuntimeError(
            f"dump size {len(leftovers)} != prepared cells {len(dump_cells)}"
        )
    edge = [(row, col) for row, col in dump_cells if row == DUMP_ROWS - 1]
    interior = [(row, col) for row, col in dump_cells if row != DUMP_ROWS - 1]
    dead = [tile for tile in leftovers if dump_is_dead(tile)]
    live = [tile for tile in leftovers if not dump_is_dead(tile)]
    if len(dead) < len(edge):
        raise RuntimeError("not enough dead-edge leftover tiles")
    ordered = dead[: len(edge)] + live + dead[len(edge) :]
    for (row, col), tile in zip(edge + interior, ordered):
        if game.board.grid[row][col] is not None:
            raise RuntimeError(f"dump collision at {(row, col)}")
        game.board.place(row, col, tile)
    game.racks = racks
    game.bag = []
    game.scores = [0, 0]
    game.turn = 0
    game.consecutive_zeros = 0
    game.over = False
    game.end_reason = None
    game.assert_tile_invariant()
    if game.bag:
        raise RuntimeError("fixture bag is not empty")
    return game, lexicon


def occupied_cells(board: Board) -> list[dict]:
    cells = []
    for row in range(15):
        for col in range(15):
            tile = board.grid[row][col]
            if tile is None:
                continue
            cells.append(
                {
                    "row": row,
                    "col": col,
                    "token": tile.token(),
                    "letter": tile.letter,
                    "is_blank": bool(tile.is_blank),
                    "intentional": (row, col, tile.letter) in INTENTIONAL_BOARD
                    and not tile.is_blank,
                }
            )
    return cells


def main() -> int:
    if not PREREG.is_file():
        raise FileNotFoundError(PREREG)
    if JSON_OUT.exists():
        raise FileExistsError(JSON_OUT)

    game, lexicon = build_fixture()
    import scrabble_native

    _ensure_trie(lexicon)
    native_path = native_extension_path()
    native_hash = sha256_file(native_path)

    py_roots = generate_plays(game.board, game.racks[0], lexicon)
    native_roots = native_list_plays(game.board, game.racks[0], lexicon)
    if not py_roots:
        raise RuntimeError("python generator found no root plays")
    py_keys = {move.placement_key() for move in py_roots}
    native_keys = {move.placement_key() for move in native_roots}
    if py_keys != native_keys:
        raise RuntimeError("python/native root play sets differ")
    if any(len(move.placements) == len(game.racks[0]) for move in native_roots):
        raise RuntimeError("a legal root play empties the root rack")
    if len(native_roots) != 1:
        raise RuntimeError(f"expected one legal root play, found {len(native_roots)}")
    root = native_roots[0]
    if root.main_word != "CATS" or len(root.placements) != 1:
        raise RuntimeError(f"unexpected root play {placement_record(root, len(game.racks[0]))}")
    remaining_root = [tile for tile in game.racks[0] if tile.letter != "S"]
    remaining_face = sum(tile.value for tile in remaining_root)
    if remaining_face <= 0:
        raise RuntimeError("remaining root rack face value is not positive")

    after_root_board = game.board.copy()
    for item in root.placements:
        after_root_board.place(item.row, item.col, Tile(item.letter, item.is_blank))
    py_replies = generate_plays(after_root_board, game.racks[1], lexicon)
    native_replies = native_list_plays(after_root_board, game.racks[1], lexicon)
    if {move.placement_key() for move in py_replies} != {
        move.placement_key() for move in native_replies
    }:
        raise RuntimeError("python/native reply sets differ")
    if not native_replies:
        raise RuntimeError("no legal opponent replies")
    if any(len(move.placements) != len(game.racks[1]) for move in native_replies):
        raise RuntimeError("a legal opponent reply does not empty the opponent rack")
    best_score = max(move.score for move in native_replies)
    best_replies = [move for move in native_replies if move.score == best_score]
    native_best = native_best_play(after_root_board, game.racks[1], lexicon).best
    if native_best is None:
        raise RuntimeError("native best_play returned no reply")
    if native_best.placement_key() not in {move.placement_key() for move in best_replies}:
        raise RuntimeError("native best reply is not in the exhaustive best-score set")
    chosen_reply = next(
        move
        for move in native_replies
        if move.placement_key() == native_best.placement_key()
    )

    analytic = float(root.score - chosen_reply.score - 2 * remaining_face)

    python_game = clone_game(game)
    python_game.apply(root)
    if python_game.over:
        raise RuntimeError("Game ended on the non-outplay root")
    python_game.apply(chosen_reply)
    python_spread = float(python_game.scores[0] - python_game.scores[1])
    post_settlement_illegal = None
    try:
        python_game.apply(root)
        post_settlement_illegal = False
    except IllegalMove as exc:
        post_settlement_illegal = True
        post_settlement_reason = str(exc)
    else:
        post_settlement_reason = "apply succeeded after settlement"
    if not python_game.over or python_game.end_reason != "playout":
        raise RuntimeError("Game did not settle as a playout after the reply")
    if not post_settlement_illegal:
        raise RuntimeError("a legal turn existed after settlement")

    rust_first = native_game_apply(game_snapshot(game), root, lexicon=lexicon)
    rust_first["endgame_mode"] = game.endgame_mode
    rust_second = native_game_apply(rust_first, chosen_reply, lexicon=lexicon)
    rust_spread = float(rust_second["scores"][0] - rust_second["scores"][1])
    legal_state_value = native_diagnostic_depth2_trial_value(
        game.public_view(),
        root,
        [tile.token() for tile in game.racks[1]],
        seed=DIAGNOSTIC_RNG,
        transition="legal_state",
        reply_model="max_score",
    )

    fixture = {
        "lexicon_words": list(WORDS),
        "endgame_mode": ENDGAME_DOUBLE,
        "intentional_board": [
            {"row": row, "col": col, "letter": letter}
            for row, col, letter in INTENTIONAL_BOARD
        ],
        "dump_rows": DUMP_ROWS,
        "corner_dump": [{"row": row, "col": col} for row, col in CORNER_DUMP],
        "blank_designation": BLANK_DESIGNATION,
        "root_rack": list(ROOT_RACK),
        "opponent_rack": list(OPPONENT_RACK),
        "bag": [],
        "bag_count": 0,
        "scores_before": list(game.scores),
        "player_to_move": 0,
        "occupied_cell_count": game.board.tile_count(),
        "tile_total": game.tile_total(),
        "blank_total": game.blank_total(),
        "root_play": placement_record(root, len(ROOT_RACK)),
        "root_play_native_key": native_key(root),
        "root_is_outplay": False,
        "legal_root_play_count": len(native_roots),
        "remaining_root_tiles": [tile.token() for tile in remaining_root],
        "remaining_root_face_value": remaining_face,
        "legal_replies": [placement_record(move, len(OPPONENT_RACK)) for move in native_replies],
        "all_legal_replies_outplay": True,
        "best_reply_score": best_score,
        "best_replies": [placement_record(move, len(OPPONENT_RACK)) for move in best_replies],
        "chosen_reply": placement_record(chosen_reply, len(OPPONENT_RACK)),
        "chosen_reply_native_key": native_key(chosen_reply),
        "diagnostic_rng": DIAGNOSTIC_RNG,
        "expected_settled_spread_formula": "root_score - reply_score - 2 * remaining_root_face",
        "analytic_settled_spread": analytic,
        "python_game_spread": python_spread,
        "native_game_apply_spread": rust_spread,
        "native_legal_state_trial_value": float(legal_state_value),
        "python_game_over": python_game.over,
        "python_end_reason": python_game.end_reason,
        "python_adjustment": python_game.adjustment,
        "python_scores_after": list(python_game.scores),
        "native_game_apply_over": bool(rust_second["over"]),
        "native_game_apply_end_reason": rust_second["end_reason"],
        "native_game_apply_scores_after": list(rust_second["scores"]),
        "no_legal_turn_after_settlement": post_settlement_illegal,
        "post_settlement_apply_error": post_settlement_reason,
        "oracles_agree": analytic == python_spread == rust_spread == float(legal_state_value),
    }
    if not fixture["oracles_agree"]:
        raise RuntimeError(f"oracles disagree before native diagnostic: {fixture}")

    import scrabble_native as native_mod

    worlds = [[tile.token() for tile in game.racks[1]]]
    rng_states = [random.Random(DIAGNOSTIC_RNG).getstate()]
    unseen = sorted(
        (token, int(count))
        for token, count in game.public_view().unseen.items()
        if count
    )
    native_matrix = native_mod.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(game.board),
        _rack_counts(game.racks[0]),
        unseen,
        worlds,
        [native_key(root)],
        rng_states,
        True,
    )
    native_value = float(native_matrix[0][0])
    mismatch = native_value != analytic
    result = {
        "experiment_id": "legacy-depth2-reply-rackout",
        "preregistration": str(PREREG.relative_to(REPO)).replace("\\", "/"),
        "head_expected": "cf6cd80f",
        "status": "CONFIRMED_MISMATCH" if mismatch else "INCONCLUSIVE_MATCH",
        "terminal_outplay_exact": True,
        "native_extension_path": str(native_path),
        "native_extension_sha256": native_hash,
        "script_sha256": sha256_file(Path(__file__).resolve()),
        "prereg_sha256": sha256_file(PREREG),
        "python": sys.version,
        "platform": platform.platform(),
        "nwl23_loaded": False,
        "official_seed_used": False,
        "fixture_frozen_before_native_diagnostic": True,
        "fixture": fixture,
        "native_legacy_depth2_matrix": native_matrix,
        "native_legacy_depth2_value": native_value,
        "native_minus_analytic": native_value - analytic,
        "values_match_settled_spread": not mismatch,
        "limitation": None,
        "cannot_claim": [
            "prevalence",
            "strength",
            "performance",
            "engine edit authorization beyond the preregistered follow-up if confirmed",
        ],
    }
    JSON_OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary = {
        "status": result["status"],
        "native_legacy_depth2_value": native_value,
        "analytic_settled_spread": analytic,
        "native_extension_sha256": native_hash,
        "output": str(JSON_OUT),
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
