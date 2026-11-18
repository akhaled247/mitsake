"""Collect and exact-label legal NWL23 near-endgame positions for M669."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import _fallback_exchange  # noqa: E402
from scrabble_engine.endgame import _legal_actions, _clone_for_search, _utility, solve_exact  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist  # noqa: E402
from scrabble_engine.moves import generate_plays_best, notation, pass_move  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXP / "M-669_data"
FREEZE = EXP / "M-669_label_source_freeze.json"
SEEDS = (66910201, 66910400)


class FastScoreAgent:
    """Native maximum-score play; tie breaking is the native deterministic tie key."""

    def choose(self, view):
        result = generate_plays_best(view.board, view.rack, view.lexicon)
        return result.best if result.best is not None else _fallback_exchange(view)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json_write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")), encoding="utf-8")


def _verify_source_freeze() -> None:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["source_sha256"].items():
        actual = _sha(ROOT / relative)
        if actual != expected:
            raise RuntimeError(f"M669 frozen source changed: {relative}")


def collect() -> None:
    _verify_source_freeze()
    started = time.monotonic()
    lexicon_path = default_lexicon_path()
    lexicon = load_wordlist(lexicon_path)
    rows = []
    for index, seed in enumerate(range(SEEDS[0], SEEDS[1] + 1)):
        game = Game.new(lexicon, seed=seed)
        agents = (FastScoreAgent(), FastScoreAgent())
        position = None
        while not game.over:
            if (
                position is None
                and not game.bag
                and 2 <= len(game.racks[0]) + len(game.racks[1]) <= 6
            ):
                position = game.to_dict()
                position["history"] = []
            move = agents[game.turn].choose(game.public_view())
            game.apply(move)
        if position is not None:
            split = "development" if index < 100 else "heldout"
            rows.append({"seed": seed, "split": split, "state": position})
        if (index + 1) % 10 == 0:
            print(
                f"M669 collection progress: {index + 1}/200 games, "
                f"{len(rows)} eligible positions, {time.monotonic() - started:.1f}s",
                file=sys.stderr,
                flush=True,
            )
        if time.monotonic() - started > 600:
            raise TimeoutError("M669 collection exceeded 600 seconds")

    for split in ("development", "heldout"):
        selected = [row for row in rows if row["split"] == split]
        _json_write(DATA / f"{split}_positions.json", selected)
    manifest = {
        "experiment": "M669",
        "games_requested": 200,
        "seed_range": list(SEEDS),
        "development_seeds": [SEEDS[0], SEEDS[0] + 99],
        "heldout_seeds": [SEEDS[0] + 100, SEEDS[1]],
        "positions": len(rows),
        "development_games": sum(row["split"] == "development" for row in rows),
        "heldout_games": sum(row["split"] == "heldout" for row in rows),
        "lexicon_path": str(lexicon_path.relative_to(ROOT)),
        "lexicon_sha256": _sha(lexicon_path),
        "elapsed_seconds": time.monotonic() - started,
    }
    for split in ("development", "heldout"):
        path = DATA / f"{split}_positions.json"
        manifest[f"{split}_positions_sha256"] = _sha(path)
    _json_write(DATA / "collection_manifest.json", manifest)
    print(json.dumps(manifest, indent=2))


def label(split: str) -> None:
    _verify_source_freeze()
    if split not in ("development", "heldout"):
        raise ValueError(split)
    if split == "heldout" and not (DATA / "program_freeze.json").is_file():
        raise RuntimeError("held-out labels remain sealed until program_freeze.json exists")
    started = time.monotonic()
    lexicon = load_wordlist(default_lexicon_path())
    source = DATA / f"{split}_positions.json"
    manifest = json.loads((DATA / "collection_manifest.json").read_text(encoding="utf-8"))
    if _sha(source) != manifest[f"{split}_positions_sha256"]:
        raise RuntimeError(f"M669 frozen {split} position file hash mismatch")
    if split == "heldout":
        program_freeze = json.loads((DATA / "program_freeze.json").read_text(encoding="utf-8"))
        recorded_program_sha = program_freeze.pop("program_freeze_sha256", None)
        canonical_program = json.dumps(
            program_freeze, sort_keys=True, separators=(",", ":")
        ).encode()
        if recorded_program_sha != hashlib.sha256(canonical_program).hexdigest():
            raise RuntimeError("M669 held-out labels require the hashed selected-program freeze")
    positions = json.loads(source.read_text(encoding="utf-8"))
    from scrabble_engine.native_bridge import native_solve_exact

    output = []
    crosscheck_rows = []
    for position_index, row in enumerate(positions):
        game = Game.from_dict(row["state"], lexicon)
        game.assert_tile_invariant()
        if game.bag or len(game.racks[0]) + len(game.racks[1]) > 6:
            raise ValueError("frozen position is outside the exact-label scope")
        root = game.turn
        from scrabble_engine.native_bridge import native_list_plays

        actions = native_list_plays(game.board, game.racks[game.turn], game.lexicon)
        actions.append(pass_move())
        values = []
        nodes = 0
        for move in actions:
            child = _clone_for_search(game)
            child.apply(move)
            if child.over:
                value = _utility(child, root)
            else:
                result = native_solve_exact(
                    child, root_player=root, max_rack_tiles=6
                )
                value = result.score_diff
                nodes += result.nodes
            values.append(value)
        best = max(values)
        output.append(
            {
                "seed": row["seed"],
                "actions": [
                    {
                        "id": index,
                        "notation": notation(game.board, move),
                        "kind": move.kind,
                        "features": _features(game, move),
                        "exact_value": value,
                    }
                    for index, (move, value) in enumerate(zip(actions, values))
                ],
                "best_value": best,
                "exact_regret_by_action": [best - value for value in values],
                "native_exact_nodes": nodes,
            }
        )
        if split == "development" and len(crosscheck_rows) < 10:
            crosscheck_rows.append((row["seed"], game, actions, values))
        if time.monotonic() - started > 600:
            raise TimeoutError(f"M669 {split} labeling exceeded 600 seconds")

    checked_seeds = []
    if split == "development":
        for seed, game, actions, values in crosscheck_rows:
            from scrabble_engine.native_bridge import native_list_plays

            native_actions = native_list_plays(game.board, game.racks[game.turn], game.lexicon)
            native_actions.append(pass_move())
            python_actions = _legal_actions(game)
            native_keys = {(move.kind, move.placements) for move in native_actions}
            python_keys = {(move.kind, move.placements) for move in python_actions}
            if native_keys != python_keys:
                raise AssertionError(f"native/Python legal-action mismatch at seed {seed}")
            reference = solve_exact(game, root_player=game.turn, tile_threshold=6)
            if reference.score_diff != max(values):
                raise AssertionError(f"independent exact-search value mismatch at seed {seed}")
            if not any(
                reference.move.kind == move.kind
                and reference.move.placements == move.placements
                and value == reference.score_diff
                for move, value in zip(actions, values)
            ):
                raise AssertionError(f"independent exact-search action mismatch at seed {seed}")
            checked_seeds.append(seed)

    out_path = DATA / f"{split}_labels.json"
    _json_write(out_path, output)
    print(json.dumps({
        "split": split,
        "positions": len(output),
        "path": str(out_path),
        "sha256": _sha(out_path),
        "independent_oracle_crosschecks": checked_seeds,
        "elapsed_seconds": time.monotonic() - started,
    }, indent=2, default=str))


def _features(game: Game, move) -> dict[str, float]:
    from scrabble_engine.board import ORTHOGONAL, PREMIUMS, in_bounds
    from scrabble_engine.evaluate import equity, leave_value, remaining_letters
    from scrabble_engine.tiles import Tile

    player = game.turn
    opponent = 1 - player
    leave = remaining_letters(game.racks[player], move.placements) if move.kind == "play" else [
        "?" if tile.is_blank else tile.letter for tile in game.racks[player]
    ]
    leave_score = leave_value(leave, lexicon_name=game.lexicon.name)
    leave_points = sum(0 if token == "?" else Tile(token).value for token in leave)
    vowels = sum(token in "AEIOU" for token in leave if token != "?")
    consonants = sum(token not in "AEIOU?" for token in leave)
    board_after = game.board.copy()
    if move.kind == "play":
        for placement in move.placements:
            board_after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    new_squares = {(p.row, p.col) for p in move.placements} if move.kind == "play" else set()
    opened_tw = {
        (p.row + dr, p.col + dc)
        for p in move.placements if move.kind == "play"
        for dr, dc in ORTHOGONAL
        if in_bounds(p.row + dr, p.col + dc)
        and (p.row + dr, p.col + dc) not in new_squares
        and game.board.grid[p.row + dr][p.col + dc] is None
        and PREMIUMS[p.row + dr][p.col + dc] == "TW"
    }
    move_score = float(move.score) if move.kind == "play" else 0.0
    equity_value = equity(game.board, game.racks[player], move, lexicon_name=game.lexicon.name) if move.kind == "play" else 0.0
    score_diff = game.scores[player] - game.scores[opponent] + move_score
    return {
        "move_score": move_score / 50.0,
        "score_diff_after_move": score_diff / 100.0,
        "leave_value": leave_score / 30.0,
        "leave_tile_points": leave_points / 50.0,
        "leave_count": len(leave) / 7.0,
        "vowel_consonant_imbalance": (vowels - consonants) / 7.0,
        "board_occupancy": board_after.tile_count() / 225.0,
        "opened_triple_word_count": len(opened_tw) / 4.0,
        "opponent_rack_points": sum(tile.value for tile in game.racks[opponent]) / 50.0,
        "equity": equity_value / 100.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("collect", "label-development", "label-heldout"))
    args = parser.parse_args()
    if args.command == "collect":
        collect()
    else:
        label(args.command.removeprefix("label-"))


if __name__ == "__main__":
    main()
