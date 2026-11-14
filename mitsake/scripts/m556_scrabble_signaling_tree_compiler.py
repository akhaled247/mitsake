"""M556: reconstruct source rack worlds and Scrabble information sets."""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.tiles import Tile, make_bag
from m554_signaling_mix_reproduction import TRANSCRIPT, apply_to_board


OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-556_scrabble_signaling_tree.json"
ROOT_RACKS = [prefix + "".join(subset) + "Z"
              for prefix in "MD"
              for subset in itertools.combinations("EKNOSY", 5)]
OPPONENT_RACK = "FJLLLQW"
ROOT_ACTIONS = (("8K", "N8"), ("H11", "H14"))
REPLIES = (("N2", "JELL"), ("14B", "JELL"))


def tile_key(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def counts(tiles) -> Counter:
    return Counter(tile_key(tile) for tile in tiles)


def build_game(board: Board, lex, root_rack: str, bag_letters: list[str]) -> Game:
    game = Game(lex, seed=0, endgame_mode="wespa_double")
    game.board = board.copy()
    game.scores = [344, 476]
    game.turn = 0
    game.racks = [[Tile(c) for c in root_rack], [Tile(c) for c in OPPONENT_RACK]]
    game.bag = [Tile(c) for c in bag_letters]
    game.assert_tile_invariant()
    return game


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    score_checks = []
    for pos, word, expected in TRANSCRIPT:
        move = parse_macondo_play_line(board, f"{pos} {word}", lex)
        if move.score != expected:
            raise AssertionError(("transcript_score", pos, word, move.score, expected))
        score_checks.append(move.score)
        apply_to_board(board, move, lex)
    if board.tile_count() != 84:
        raise AssertionError(("board_tiles", board.tile_count()))

    physical = counts(make_bag())
    board_counts = counts(cell for row in board.grid for cell in row if cell is not None)
    if sum(board_counts.values()) != 84 or board_counts["?"] != 2:
        raise AssertionError(("board_inventory", board_counts))

    rack_records = []
    branch_records = []
    for root_rack in ROOT_RACKS:
        remaining = physical - board_counts - counts(Tile(c) for c in root_rack) - counts(Tile(c) for c in OPPONENT_RACK)
        if any(v < 0 for v in remaining.values()) or sum(remaining.values()) != 2:
            raise AssertionError(("invalid_rack_world", root_rack, dict(remaining)))
        bag_letters = sorted(letter for letter, count in remaining.items() for _ in range(count))
        if len(bag_letters) != 2:
            raise AssertionError(("bag_size", root_rack, bag_letters))
        game = build_game(board, lex, root_rack, bag_letters)
        root_results = []
        for notation, expected_square in ROOT_ACTIONS:
            root_move = parse_macondo_play_line(game.board, f"{notation} .ITZ", lex)
            if root_move.score != 14 or len(root_move.placements) != 1:
                raise AssertionError(("root_move", root_rack, notation, root_move.score))
            placed = root_move.placements[0]
            actual_square = f"{chr(placed.col + ord('A'))}{placed.row + 1}"
            if actual_square != expected_square:
                raise AssertionError(("root_square", root_rack, notation, actual_square, expected_square))

            draw_records = []
            # Enumerate physical copies by tile face; identical copies share one branch with exact mass.
            bag_counts = Counter(bag_letters)
            for drawn, multiplicity in sorted(bag_counts.items()):
                after_root = build_game(board, lex, root_rack, bag_letters)
                after_root.bag.remove(Tile(drawn))
                after_root.bag.append(Tile(drawn))
                after_root.apply(root_move)
                if len(after_root.bag) != 1 or drawn not in [tile_key(t) for t in after_root.racks[0]]:
                    raise AssertionError(("root_draw", root_rack, notation, drawn))
                reply_records = []
                for reply_pos, reply_word in REPLIES:
                    reply = parse_macondo_play_line(after_root.board, f"{reply_pos} {reply_word}", lex)
                    reply_game = Game.from_dict(after_root.to_dict(), lex)
                    reply_game.apply(reply)
                    reply_records.append({
                        "reply": f"{reply_pos} {reply_word}",
                        "score": reply.score,
                        "remaining_bag_count": len(reply_game.bag),
                        "root_rack_after": "".join(tile_key(t) for t in reply_game.racks[0]),
                        "opponent_rack_after": "".join(tile_key(t) for t in reply_game.racks[1]),
                        "root_private_continuation_key": f"{root_rack}|draw={drawn}|reply={reply_pos}",
                        "opponent_information_set_key": f"opp={OPPONENT_RACK}|public_root={notation}",
                    })
                draw_records.append({
                    "draw": drawn,
                    "physical_multiplicity": multiplicity,
                    "probability": multiplicity / len(bag_letters),
                    "opponent_information_set_key": f"opp={OPPONENT_RACK}|public_root={notation}",
                    "replies": reply_records,
                })
            if sum(x["probability"] for x in draw_records) != 1.0:
                raise AssertionError(("chance_mass", root_rack, notation, draw_records))
            root_results.append({
                "move": notation,
                "score": root_move.score,
                "square": expected_square,
                "draws": draw_records,
            })
        rack_records.append({
            "root_rack": root_rack,
            "rack_type": "M" if root_rack.startswith("M") else "D",
            "bag": bag_letters,
            "opponent_rack": OPPONENT_RACK,
            "root_actions": root_results,
        })

    # Every draw branch under an observed root move must be assigned the same opponent information set.
    for rec in rack_records:
        for action in rec["root_actions"]:
            keys = {d["opponent_information_set_key"] for d in action["draws"]}
            if len(keys) != 1:
                raise AssertionError(("opponent_info_set_split", rec["root_rack"], action["move"], keys))
            draw_keys = [
                reply["root_private_continuation_key"]
                for draw in action["draws"] for reply in draw["replies"]
            ]
            if len(set(draw_keys)) != len(draw_keys):
                raise AssertionError(("root_private_keys_collide", rec["root_rack"], action["move"]))

    result = {
        "experiment_id": "M-556",
        "status": "PASS_PHYSICAL_RACK_AND_INFORMATION_SET_COMPILATION",
        "lexicon": "NWL23",
        "transcript_score_checks": len(score_checks),
        "board_tiles": board.tile_count(),
        "board_blank_count": board_counts["?"],
        "rack_worlds": len(rack_records),
        "root_placements_checked": len(rack_records) * len(ROOT_ACTIONS),
        "opponent_information_sets_checked": len(rack_records) * len(ROOT_ACTIONS),
        "hidden_draw_branches": sum(len(a["draws"]) for r in rack_records for a in r["root_actions"]),
        "legal_reply_nodes": sum(len(d["replies"]) for r in rack_records for a in r["root_actions"] for d in a["draws"]),
        "source_payoff_matrix_used": False,
        "rack_worlds_detail": rack_records,
        "interpretation": "chance and observation compiler diagnostic only; no equilibrium solve or strength evidence",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rack_worlds_detail"}, indent=2))


if __name__ == "__main__":
    main()
