"""Tiny-lexicon tactical witnesses; no strength seeds or hidden game state."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mitsake"))

import scrabble_native
from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import _rack_counts, generate_plays
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, scored_tuple_to_move
from scrabble_engine.tiles import Tile

lex = Lexicon(["AT", "TA", "CAT", "CATS", "AS", "SAT", "RAT", "RATS", "ART", "TAR", "STAR", "TARS", "CAR", "CARS", "SCAR", "SCARS", "START", "STARTS"])
_ensure_trie(lex)
witnesses = []
for word in ("CAT", "AT", "RAT", "CAR"):
    for opponent_text in ("CS", "AST", "ART", "CARS"):
        for own_text in ("ART", "AST", "SCAR", "CAT"):
            board = Board()
            for col, letter in enumerate(word, 7):
                board.place(7, col, Tile(letter))
            opponent = [Tile(c) for c in opponent_text]
            own = [Tile(c) for c in own_text]
            reply, counter = scrabble_native.counter_search_reply(
                pack_board_cells(board), _rack_counts(opponent), _rack_counts(own), pack_cross_masks(board, lex)
            )
            if reply is None:
                continue
            reply = scored_tuple_to_move(reply)
            max_score = max(m.score for m in generate_plays(board, opponent, lex))
            if reply.score < max_score:
                witnesses.append(dict(board_word=word, opponent=opponent_text, own=own_text,
                                      max_reply_score=max_score, selected_reply=reply.main_word,
                                      selected_reply_score=reply.score,
                                      counter_score=counter[0] if counter else 0))
out = Path(__file__).with_suffix(".json")
out.write_text(json.dumps(dict(kind="mechanism_only", witnesses=witnesses), indent=2) + "\n", encoding="utf-8")
print(json.dumps(dict(witness_count=len(witnesses), first=witnesses[:3])))
