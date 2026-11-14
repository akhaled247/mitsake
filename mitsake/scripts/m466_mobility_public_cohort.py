"""Collect a privacy-preserving M466 bounded two-ply development cohort."""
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

COLLECTION_ID = "M-466"
BATCH_CAP_SECONDS = 3600.0
BATCHES = {
    "validation-01": ("validation", tuple(range(20267765, 20267770))),
    "validation-02": ("validation", tuple(range(20267770, 20267775))),
    "validation-03": ("validation", tuple(range(20267775, 20267780))),
    "validation-04": ("validation", tuple(range(20267780, 20267785))),
    "validation-05": ("validation", tuple(range(20267785, 20267790))),
    "validation-06": ("validation", tuple(range(20267790, 20267795))),
    "validation-07": ("validation", tuple(range(20267795, 20267800))),
    "validation-08": ("validation", tuple(range(20267800, 20267805))),
    "validation-09": ("validation", tuple(range(20267805, 20267810))),
    "validation-10": ("validation", tuple(range(20267810, 20267815))),
    "validation-11": ("validation", tuple(range(20267815, 20267820))),
    "validation-12": ("validation", tuple(range(20267820, 20267825))),
    "validation-13": ("validation", tuple(range(20267825, 20267830))),
    "validation-14": ("validation", tuple(range(20267830, 20267835))),
    "validation-15": ("validation", tuple(range(20267835, 20267840))),
    "validation-16": ("validation", tuple(range(20267840, 20267845))),
    "validation-17": ("validation", tuple(range(20267845, 20267850))),
    "validation-18": ("validation", tuple(range(20267850, 20267855))),
    "validation-19": ("validation", tuple(range(20267855, 20267860))),
    "validation-20": ("validation", tuple(range(20267860, 20267865))),
    "validation-21": ("validation", tuple(range(20267865, 20267870))),
    "validation-22": ("validation", tuple(range(20267870, 20267875))),
    "validation-23": ("validation", tuple(range(20267875, 20267880))),
    "validation-24": ("validation", tuple(range(20267880, 20267885))),
    "validation-25": ("validation", tuple(range(20267885, 20267890))),
    "validation-26": ("validation", tuple(range(20267890, 20267895))),
    "validation-27": ("validation", tuple(range(20267895, 20267900))),
    "validation-28": ("validation", tuple(range(20267900, 20267905))),
    "validation-29": ("validation", tuple(range(20267905, 20267910))),
    "validation-30": ("validation", tuple(range(20267910, 20267915))),
    "validation-31": ("validation", tuple(range(20267915, 20267920))),
    "validation-32": ("validation", tuple(range(20267920, 20267925))),
    "validation-33": ("validation", tuple(range(20267925, 20267930))),
    "validation-34": ("validation", tuple(range(20267930, 20267935))),
    "validation-35": ("validation", tuple(range(20267935, 20267940))),
    "validation-36": ("validation", tuple(range(20267940, 20267945))),
    "validation-37": ("validation", tuple(range(20267945, 20267950))),
    "validation-38": ("validation", tuple(range(20267950, 20267955))),
    "validation-39": ("validation", tuple(range(20267955, 20267960))),
    "validation-40": ("validation", tuple(range(20267960, 20267965))),
    "validation-41": ("validation", tuple(range(20267965, 20267970))),
    "validation-42": ("validation", tuple(range(20267970, 20267975))),
    "validation-43": ("validation", tuple(range(20267975, 20267980))),
    "validation-44": ("validation", tuple(range(20267980, 20267985))),
    "validation-45": ("validation", tuple(range(20267985, 20267990))),
    "validation-46": ("validation", tuple(range(20267990, 20267995))),
    "validation-47": ("validation", tuple(range(20267995, 20268000))),
    "validation-48": ("validation", tuple(range(20268000, 20268005))),
    "validation-49": ("validation", tuple(range(20268005, 20268010))),
    "validation-50": ("validation", tuple(range(20268010, 20268015))),
    "validation-51": ("validation", tuple(range(20268015, 20268020))),
    "validation-52": ("validation", tuple(range(20268020, 20268025))),
    "validation-53": ("validation", tuple(range(20268025, 20268030))),
    "validation-54": ("validation", tuple(range(20268030, 20268035))),
    "validation-55": ("validation", tuple(range(20268035, 20268040))),
    "validation-56": ("validation", tuple(range(20268040, 20268045))),
    "validation-57": ("validation", tuple(range(20268045, 20268050))),
    "validation-58": ("validation", tuple(range(20268050, 20268055))),
    "validation-59": ("validation", tuple(range(20268055, 20268060))),
    "validation-60": ("validation", tuple(range(20268060, 20268065))),
    "validation-61": ("validation", tuple(range(20268065, 20268070))),
    "validation-62": ("validation", tuple(range(20268070, 20268075))),
    "validation-63": ("validation", tuple(range(20268075, 20268080))),
    "validation-64": ("validation", tuple(range(20268080, 20268085))),
    "validation-65": ("validation", tuple(range(20268085, 20268090))),
    "validation-66": ("validation", tuple(range(20268090, 20268095))),
    "validation-67": ("validation", tuple(range(20268095, 20268100))),
    "validation-68": ("validation", tuple(range(20268100, 20268105))),
    "validation-69": ("validation", tuple(range(20268105, 20268110))),
    "validation-70": ("validation", tuple(range(20268110, 20268115))),
    "validation-71": ("validation", tuple(range(20268115, 20268120))),
    "validation-72": ("validation", tuple(range(20268120, 20268125))),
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
        raise ValueError(f"unregistered M466 batch: {batch_id}")
    split, seeds = BATCHES[batch_id]
    trace = output_root / f"M-466_{batch_id}.jsonl"
    manifest_path = VAULT / f"M-466_{batch_id}_manifest.json"
    if trace.exists() or manifest_path.exists():
        raise FileExistsError(f"M466 output already exists: {batch_id}")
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
                        raise CollectionDeadline("M466 batch wall cap reached")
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
