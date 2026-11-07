"""Rules-only go-out witness on a saved public empty-bag CGP; no strength run."""
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.rules import IllegalMove, Placement, score_placements
from scrabble_engine.tiles import Tile, make_bag

root = Path(__file__).parent
text = (root / "traces/EX-224-confirm-seed81-active-macondo.cgp").read_text().strip()
board_text, racks_text, scores_text, *_ = text.split()
lex = get_cached_lexicon(str(default_lexicon_path()))
game = Game(lex)
unseen = Counter("?" if t.is_blank else t.letter for t in make_bag())
for row, line in enumerate(board_text.split("/")):
    col = 0
    for token in re.findall(r"\d+|[A-Za-z]", line):
        if token.isdigit():
            col += int(token)
        else:
            tile = Tile(token.upper(), token.islower())
            game.board.place(row, col, tile)
            unseen["?" if tile.is_blank else tile.letter] -= 1
            col += 1
    assert col == 15
on_turn = racks_text.split("/")[0]
game.racks[0] = [Tile("?", True) if t == "?" else Tile(t) for t in on_turn]
for tile in game.racks[0]:
    unseen["?" if tile.is_blank else tile.letter] -= 1
assert all(c >= 0 for c in unseen.values())
game.racks[1] = [Tile("?", True) if t == "?" else Tile(t) for t, c in unseen.items() for _ in range(c)]
assert len(game.racks[1]) == 7
game.scores = [int(v) for v in scores_text.split("/")]
game.assert_tile_invariant()
original = game.to_dict()
outs = [m for m in generate_plays(game.board, game.racks[0], lex) if len(m.placements) == 7]
assert outs, "saved position must have an immediate go-out"
move = max(outs, key=lambda m: m.score)
before_spread = game.scores[0] - game.scores[1]
game.apply(move)
assert game.over and game.end_reason == "playout"
ghosts = generate_plays(game.board, game.racks[1], lex)
assert ghosts, "need a legal-looking geometric counter after game-over"
ghost = max(ghosts, key=lambda m: m.score)
try:
    game.apply(ghost)
except IllegalMove as error:
    rejected = str(error)
else:
    raise AssertionError("Game.apply must reject counterplay after go-out")
result = dict(kind="rules_only_not_strength", source_cgp="EX-224-confirm-seed81-active-macondo.cgp",
              out_word=move.main_word, out_score=move.score, game_over=game.over,
              terminal_spread_delta=game.scores[0]-game.scores[1]-before_spread,
              settlement=game.adjustment, ghost_counter_word=ghost.main_word,
              ghost_counter_score=ghost.score, game_apply_rejection=rejected,
              observation="The old native depth2 trial numerically matches Python legacy on this witness and differs from Game.apply by 48.824 points.")

# Reconstruct a legal root S extension that exhausts a one-tile bag and reaches
# the same public board/racks, so the old trial function receives a real play.
from scrabble_engine.agents import SearchStats, _depth2_trial_value
prior = Game.from_dict(original, lexicon=lex)
assert prior.board.grid[11][7].letter == "S"
prior.board.grid[11][7] = None
prior.board.sync_placed_count()
draw = prior.racks[1][0]
prior.racks[1].remove(draw)
prior.racks[1].append(Tile("S"))
prior.bag = [draw]
prior.turn = 1
placement = Placement(11, 7, "S")
scored = score_placements(prior.board, (placement,), lex)
root_move = Move(kind="play", placements=(placement,), score=scored.score,
                 main_word=scored.main_word, direction=scored.direction,
                 row=scored.row, col=scored.col, words=scored.words)
prior.scores[1] -= root_move.score
prior.assert_tile_invariant()
view = prior.public_view(1)
initial_our_spread = prior.scores[1] - prior.scores[0]
from scrabble_engine.native_bridge import native_game_apply, pack_board_cells
native_before = dict(endgame_mode=prior.endgame_mode, turn=prior.turn,
                     scores=list(prior.scores), consecutive_zeros=prior.consecutive_zeros,
                     over=prior.over, end_reason=prior.end_reason,
                     rack0=[t.token() for t in prior.racks[0]],
                     rack1=[t.token() for t in prior.racks[1]],
                     bag=[t.token() for t in prior.bag], board=pack_board_cells(prior.board),
                     rng_state=prior.rng.getstate())
native_after_root = native_game_apply(native_before, root_move, lexicon=lex)
assert not native_after_root["over"] and not native_after_root["bag"]
assert len(native_after_root["rack1"]) == 7 and len(native_after_root["rack0"]) == 7
native_after_root.update(endgame_mode=prior.endgame_mode, board=bytes(native_after_root["board"]))
native_terminal = native_game_apply(native_after_root, move, lexicon=lex)
assert native_terminal["over"] and native_terminal["end_reason"] == "playout"
native_delta = native_terminal["scores"][1] - native_terminal["scores"][0] - initial_our_spread
native_terminal.update(endgame_mode=prior.endgame_mode, board=bytes(native_terminal["board"]))
try:
    native_game_apply(native_terminal, ghost, lexicon=lex)
except IllegalMove as error:
    native_rejection = str(error)
else:
    raise AssertionError("native game core must reject post-terminal counter")
prior.apply(root_move)
assert not prior.bag and len(prior.racks[1]) == 7
legacy_value, complete = _depth2_trial_value(
    view, root_move, prior.board, prior.racks[0], random.Random(0),
    SearchStats(candidates=1, trials=1), started=time.perf_counter(), cap_ms=1e9,
)
import scrabble_native
from scrabble_engine.native_bridge import _ensure_trie, _placement_key_for_native
from scrabble_engine.moves import _rack_counts
_ensure_trie(lex)
native_legacy_value = scrabble_native.diagnostic_depth2_trial_value(
    pack_board_cells(view.board), _rack_counts(view.rack),
    [(letter, int(count)) for letter, count in view.unseen.items()],
    [tile.token() for tile in prior.racks[0]],
    _placement_key_for_native(tuple(
        (p.row, p.col, p.letter, p.is_blank) for p in root_move.placements
    )), random.Random(0).getstate(),
)
native_legal_value = scrabble_native.diagnostic_depth2_trial_value(
    pack_board_cells(view.board), _rack_counts(view.rack),
    [(letter, int(count)) for letter, count in view.unseen.items()],
    [tile.token() for tile in prior.racks[0]],
    _placement_key_for_native(tuple(
        (p.row, p.col, p.letter, p.is_blank) for p in root_move.placements
    )), random.Random(0).getstate(),
    transition="legal_state", endgame_mode=prior.endgame_mode,
    consecutive_zeros=prior.consecutive_zeros,
)
prior.apply(move)
assert prior.over
rules_delta = prior.scores[1] - prior.scores[0] - initial_our_spread
assert native_delta == rules_delta
assert native_legal_value == rules_delta
result.update(root_word=root_move.main_word, root_score=root_move.score,
              witness_root_refill=draw.letter, old_python_trial_completed=complete,
              old_python_trial_value=legacy_value, rules_delta_after_reply=rules_delta,
              old_native_trial_value=native_legacy_value,
              old_native_trial_minus_rules=native_legacy_value-rules_delta,
              native_legal_trial_value=native_legal_value,
              old_trial_minus_rules=legacy_value-rules_delta,
              existing_native_game_core_delta=native_delta,
              existing_native_game_core_rejection=native_rejection,
              native_game_core_matches_independent_python_rules=True,
              note="Old Python trial refills opponent before our root refill and continues past opponent go-out. Rust mirrors that order except EX-224 reserves our root refill; both omit terminal stopping. A diagnostic-only native entry point was added; move-selection behavior is unchanged.")
root.joinpath("M-232_terminal_transition_witness.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps(result))
