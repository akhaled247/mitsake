"""M558: enumerate and settle all immediate root go-out actions."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m554_signaling_mix_reproduction import TRANSCRIPT, apply_to_board
from m556_scrabble_signaling_tree_compiler import ROOT_ACTIONS, build_game, tile_key
from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays, notation

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-558_exact_terminal_leaf_audit.json"


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    for pos, word, expected in TRANSCRIPT:
        move = parse_macondo_play_line(board, f"{pos} {word}", lex)
        if move.score != expected:
            raise AssertionError(("transcript", pos, word, move.score, expected))
        apply_to_board(board, move, lex)
    source_data = json.loads((ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-556_scrabble_signaling_tree.json").read_text(encoding="utf-8"))
    states = []
    for rack_world in source_data["rack_worlds_detail"]:
        root_rack = rack_world["root_rack"]
        bag = rack_world["bag"]
        bag_counts = Counter(bag)
        for root_pos, _ in ROOT_ACTIONS:
            for drawn, multiplicity in sorted(bag_counts.items()):
                remaining = list(bag)
                remaining.remove(drawn)
                ordered_bag = remaining + [drawn]
                for reply_pos in ("N2", "14B"):
                    game = build_game(board, lex, root_rack, ordered_bag)
                    root_move = parse_macondo_play_line(game.board, f"{root_pos} .ITZ", lex)
                    game.apply(root_move)
                    if drawn not in [tile_key(t) for t in game.racks[0]]:
                        raise AssertionError(("draw_missing", root_rack, root_pos, drawn))
                    reply = parse_macondo_play_line(game.board, f"{reply_pos} JELL", lex)
                    game.apply(reply)
                    if game.bag or game.tile_total() != 100:
                        raise AssertionError(("post_reply_invariant", root_rack, root_pos, drawn, reply_pos))
                    root_rack_tiles = len(game.racks[game.turn])
                    legal = generate_plays(game.board, tuple(game.racks[game.turn]), lex)
                    terminal_leaves = []
                    for candidate in legal:
                        if len(candidate.placements) != root_rack_tiles:
                            continue
                        final = Game.from_dict(game.to_dict(), lex)
                        final.apply(candidate)
                        if not final.over or final.end_reason != "playout":
                            raise AssertionError(("whole_rack_not_terminal", root_rack, root_pos, drawn, reply_pos, candidate))
                        terminal_leaves.append({
                            "notation": notation(game.board, candidate),
                            "move_score": candidate.score,
                            "placements": [[p.row, p.col, p.letter, p.is_blank] for p in candidate.placements],
                            "settled_scores": list(final.scores),
                            "root_final_spread": final.scores[0] - final.scores[1],
                            "end_reason": final.end_reason,
                        })
                    states.append({
                        "root_rack": root_rack,
                        "rack_type": rack_world["rack_type"],
                        "bag_before_root": bag,
                        "root_action": root_pos,
                        "root_draw": drawn,
                        "draw_probability": multiplicity / len(bag),
                        "opponent_reply": reply_pos,
                        "scores_before_root_continuation": list(game.scores),
                        "root_rack_before_continuation": "".join(tile_key(t) for t in game.racks[game.turn]),
                        "legal_root_actions": len(legal),
                        "immediate_go_out_count": len(terminal_leaves),
                        "terminal_leaves": terminal_leaves,
                        "classification": "exact_terminal_actions_available" if terminal_leaves else "no_immediate_go_out",
                    })

    if len(states) != 96:
        raise AssertionError(("state_count", len(states)))
    result = {
        "experiment_id": "M-558",
        "status": "PASS_EXACT_TERMINAL_LEAF_EXTRACTION",
        "states_expected": 96,
        "states_reconstructed": len(states),
        "states_with_immediate_go_out": sum(bool(s["terminal_leaves"]) for s in states),
        "terminal_actions_verified": sum(len(s["terminal_leaves"]) for s in states),
        "source_payoff_values_used": False,
        "states": states,
        "interpretation": "exact terminal leaves only; nonterminal continuation values unknown; no equilibrium or strength claim",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "states"}, indent=2))


if __name__ == "__main__":
    main()
