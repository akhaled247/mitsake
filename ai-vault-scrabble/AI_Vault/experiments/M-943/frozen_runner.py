"""Paired M936 terminal-branch diagnostic through production legacy depth 2."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))

import scrabble_native
from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.tiles import LETTERS, Tile

SEEDS = tuple(range(9431001, 9431101))
MAX_PLIES = 160
CAP_SECONDS = 1800.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def move_id(move) -> str:
    payload = [move.direction, sorted(
        (p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements
    )]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()[:20]


def state_id(seed: int, game: Game, view) -> str:
    board = [[cell.token() if cell else None for cell in row] for row in view.board.grid]
    payload = [seed, game.turn, game.scores, board, sorted(t.token() for t in view.rack), game.consecutive_zeros]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def extension_path() -> Path:
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    return Path(module.__file__).resolve()


def evaluate_modes(view, plays, actual_opponent_rack: list[str], *, seed: int):
    _ensure_trie(view.lexicon)
    root_placements = [[
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in play.placements
    ] for play in plays]
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    worlds = [[actual_opponent_rack]]
    rng_states = [random.Random(seed).getstate()]
    base = (
        pack_board_cells(view.board), _rack_counts(view.rack), unseen,
        worlds, root_placements, rng_states,
    )
    started = time.perf_counter()
    old = scrabble_native.diagnostic_legacy_depth2_trial_values(*base, False)
    old_wall = time.perf_counter() - started
    started = time.perf_counter()
    corrected = scrabble_native.diagnostic_legacy_depth2_trial_values(*base, True)
    corrected_wall = time.perf_counter() - started
    return [x[0] for x in old], [x[0] for x in corrected], old_wall, corrected_wall


def collect(output: Path) -> dict:
    actual_extension = extension_path()
    actual_hash = sha256(actual_extension)
    expected_hash = os.environ.get("M943_EXPECTED_NATIVE_SHA256")
    if not expected_hash or actual_hash != expected_hash:
        raise RuntimeError(f"loaded native extension mismatch: {actual_hash} != {expected_hash}")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    greedy = GreedyAgent()
    started = time.perf_counter()
    deadline = started + CAP_SECONDS
    games_complete = turns = eligible = states_with_outplay = 0
    incomplete: list[int] = []
    rows: list[dict] = []
    control_eval_wall = treatment_eval_wall = 0.0
    cap_hit = False
    for seed in SEEDS:
        if time.perf_counter() >= deadline:
            incomplete.extend(SEEDS[games_complete:])
            cap_hit = True
            break
        game = Game.new(lexicon, seed=seed)
        plies = 0
        while not game.over and plies < MAX_PLIES:
            if time.perf_counter() >= deadline:
                incomplete.append(seed)
                cap_hit = True
                break
            view = game.public_view()
            turns += 1
            if view.bag_count == 0 and len(view.rack) + view.opponent_rack_size > 6:
                eligible += 1
                plays = generate_plays(view.board, view.rack, lexicon)
                is_outplay = [len(play.placements) == len(view.rack) for play in plays]
                if any(is_outplay):
                    states_with_outplay += 1
                    opponent_rack = sorted(
                        token for token, count in view.unseen.items() for _ in range(count)
                    )
                    old, corrected, old_wall, corrected_wall = evaluate_modes(
                        view, plays, opponent_rack, seed=seed * 100000 + plies,
                    )
                    control_eval_wall += old_wall
                    treatment_eval_wall += corrected_wall
                    old_best = max(range(len(plays)), key=old.__getitem__)
                    new_best = max(range(len(plays)), key=corrected.__getitem__)
                    rows.append({
                        "seed": seed,
                        "state_id": state_id(seed, game, view),
                        "action_ids": [move_id(play) for play in plays],
                        "scores": [play.score for play in plays],
                        "outplay": is_outplay,
                        "control_values": old,
                        "treatment_values": corrected,
                        "best_control_action_id": move_id(plays[old_best]),
                        "best_treatment_action_id": move_id(plays[new_best]),
                        "control_best_is_outplay": is_outplay[old_best],
                        "treatment_best_is_outplay": is_outplay[new_best],
                        "opponent_rack_face_value": sum(
                            Tile(token, is_blank=(token == "?")).value for token in opponent_rack
                        ),
                        "legal_move_count": len(plays),
                        "outplay_count": sum(is_outplay),
                    })
            game.apply(greedy.choose(view))
            plies += 1
        if cap_hit:
            break
        if game.over:
            games_complete += 1
        else:
            incomplete.append(seed)
    result = {
        "experiment_id": "M-943", "status": "complete" if not incomplete else "incomplete",
        "seeds": list(SEEDS), "games_complete": games_complete, "incomplete_seeds": incomplete,
        "cap_seconds": CAP_SECONDS, "max_plies_per_game": MAX_PLIES, "stopped_for_cap": cap_hit,
        "turns": turns, "eligible_states": eligible,
        "states_with_legal_outplay": states_with_outplay, "states": rows,
        "elapsed_seconds": time.perf_counter() - started,
        "control_legacy_eval_wall_seconds": control_eval_wall,
        "treatment_legacy_eval_wall_seconds": treatment_eval_wall,
        "python": sys.version, "platform": platform.platform(),
        "lexicon_sha256": sha256(lexicon_path),
        "native_extension_path": str(actual_extension),
        "native_extension_sha256": actual_hash,
        "script_sha256": sha256(Path(__file__).resolve()),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    output.write_text(json.dumps(result, sort_keys=True) + "\n", encoding="utf-8")
    return {k: result[k] for k in ("experiment_id", "status", "games_complete",
                                   "eligible_states", "states_with_legal_outplay",
                                   "elapsed_seconds")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(collect(args.output)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
