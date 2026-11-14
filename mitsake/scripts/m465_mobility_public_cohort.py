"""Collect a privacy-preserving M465 bounded two-ply development cohort."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE_ROOT = VAULT / "traces"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent, _rank_search_candidates
from scrabble_engine.evaluate import equity, remaining_letters
from scrabble_engine.game import Game, PublicView, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.native_bridge import native_max_play_score
from scrabble_engine.tiles import Tile

COLLECTION_ID = "M-465"
BATCH_CAP_SECONDS = 3600.0
BATCHES = {
    "validation-01": ("validation", tuple(range(20267705, 20267710))),
    "validation-02": ("validation", tuple(range(20267710, 20267715))),
    "validation-03": ("validation", tuple(range(20267715, 20267720))),
    "validation-04": ("validation", tuple(range(20267720, 20267725))),
    "validation-05": ("validation", tuple(range(20267725, 20267730))),
    "validation-06": ("validation", tuple(range(20267730, 20267735))),
    "validation-07": ("validation", tuple(range(20267735, 20267740))),
    "validation-08": ("validation", tuple(range(20267740, 20267745))),
    "validation-09": ("validation", tuple(range(20267745, 20267750))),
    "validation-10": ("validation", tuple(range(20267750, 20267755))),
    "validation-11": ("validation", tuple(range(20267755, 20267760))),
    "validation-12": ("validation", tuple(range(20267760, 20267765))),
}


class CollectionDeadline(RuntimeError):
    pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _rack(text: str) -> list[Tile]:
    return [Tile("?", True) if char == "?" else Tile(char) for char in text]


def _apply(board, move: Move):
    result = board.copy()
    for placement in move.placements:
        result.place(placement.row, placement.col,
                     Tile(placement.letter, bool(placement.is_blank)))
    return result


def _board_rows(view: PublicView) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in view.board.grid]


def _public_state(view: PublicView) -> dict:
    return {
        "board": _board_rows(view),
        "own_rack": sorted(tile.token() for tile in view.rack),
        "unseen_counts": dict(sorted((str(k), int(v)) for k, v in view.unseen.items() if v)),
        "opponent_rack_size": int(view.opponent_rack_size),
        "bag_count": int(view.bag_count),
        "scores": [int(view.scores[0]), int(view.scores[1])],
        "player": int(view.player),
        "endgame_mode": view.endgame_mode,
        "consecutive_zeros": int(view.consecutive_zeros),
        "lexicon": view.lexicon.name,
    }


def _mobility_choice(view: PublicView, plays: list[Move], slate: list[Move]) -> Move:
    if not slate:
        return GreedyAgent().choose(view)
    scored = []
    for move in slate:
        leave = _rack("".join(remaining_letters(view.rack, move.placements)))
        count = native_max_play_score(_apply(view.board, move), leave, view.lexicon).count
        static_equity = equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
        scored.append((move, count, static_equity))
    return max(scored, key=lambda row: (row[1], row[2], row[0].score, tie_key(row[0])))[0]


def collect_batch(batch_id: str, output_root: Path = TRACE_ROOT) -> dict:
    if batch_id not in BATCHES:
        raise ValueError(f"unregistered M465 batch: {batch_id}")
    split, seeds = BATCHES[batch_id]
    trace = output_root / f"M-465_{batch_id}.jsonl"
    manifest_path = VAULT / f"M-465_{batch_id}_manifest.json"
    if trace.exists() or manifest_path.exists():
        raise FileExistsError(f"M465 output already exists: {batch_id}")
    output_root.mkdir(parents=True, exist_ok=True)
    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.perf_counter()
    deadline = started + BATCH_CAP_SECONDS
    games_completed = rows_written = 0
    game_status = []
    with trace.open("w", encoding="utf-8", newline="\n") as stream:
        for game_index, seed in enumerate(seeds):
            game = Game.new(lexicon, seed=seed)
            turn_index = [0]

            class CapturingMobility:
                def choose(self, view: PublicView) -> Move:
                    if time.perf_counter() >= deadline:
                        raise CollectionDeadline("M465 batch wall cap reached")
                    plays = generate_plays(view.board, view.rack, view.lexicon)
                    slate = _rank_search_candidates(
                        plays, view, candidates=12, candidate_pool="equity_score_union")
                    record = {
                        "collection_id": COLLECTION_ID,
                        "data_split": split,
                        "batch_id": batch_id,
                        "seed": seed,
                        "game_index": game_index,
                        "turn_index": turn_index[0],
                        "public_state": _public_state(view),
                        "candidate_slate_size": len(slate),
                    }
                    stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
                    stream.flush()
                    turn_index[0] += 1
                    return _mobility_choice(view, plays, slate)

            agents = [CapturingMobility(), CapturingMobility()]
            status = "complete"
            try:
                play_match(game, lambda player: agents[player], max_turns=160)
                if not game.over or game.end_reason == "turn_limit":
                    status = "incomplete"
            except CollectionDeadline:
                status = "timeout"
            rows_written += turn_index[0]
            if status == "complete":
                games_completed += 1
            game_status.append({"seed": seed, "status": status, "decision_rows": turn_index[0]})
            if status != "complete":
                break
    manifest = {
        "collection_id": COLLECTION_ID, "batch_id": batch_id, "split": split,
        "seeds": list(seeds), "games_requested": len(seeds),
        "games_completed": games_completed, "decision_rows": rows_written,
        "status": "complete" if games_completed == len(seeds) else "incomplete",
        "batch_cap_seconds": BATCH_CAP_SECONDS,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "trace_path": str(trace.resolve()), "trace_sha256": _sha256(trace),
        "collector_sha256": _sha256(Path(__file__).resolve()),
        "games": game_status,
        "stored_fields": "public states and candidate slate widths only; no actions, values, outcomes, or private fields",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-id", choices=tuple(BATCHES), required=True)
    parser.add_argument("--output-root", type=Path, default=TRACE_ROOT)
    args = parser.parse_args(argv)
    os.environ["SCRABBLE_ENGINE"] = "rust"
    result = collect_batch(args.batch_id, args.output_root)
    print(json.dumps({key: result[key] for key in ("batch_id", "status", "games_completed", "decision_rows", "elapsed_seconds")}, sort_keys=True))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
