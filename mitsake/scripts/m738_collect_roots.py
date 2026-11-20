"""One-shot, label-blind public-root source collector for M738."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import importlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FRAME = range(7380201, 7381401)
QUOTA_PER_BAG = 40
ROOT_QUOTA = 80
TOTAL_CAP_SECONDS = 14_400.0
MAX_TURNS = 120
OUT = EXP / "M-738_public_cohort.json"
EVENTS = EXP / "M-738_source_collection_events.jsonl"
FREEZE = EXP / "M-738_implementation_freeze_v05.json"
RESERVATION = EXP / "M-738_source_reservation.json"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def _verify_freeze_and_reservation() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    claimed = frozen.get("freeze_sha256")
    body = {key: value for key, value in frozen.items() if key != "freeze_sha256"}
    if frozen.get("status") != "IMPLEMENTATION_FROZEN_PRE_SOURCE" or claimed != _canonical(body):
        raise ValueError("M738 implementation freeze status/hash verification failed")
    for relative, digest in frozen["source_files"].items():
        path = REPO / Path(relative)
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            raise ValueError(f"M738 frozen source changed: {relative}")
    native = importlib.import_module("scrabble_native")
    native_path = next(Path(native.__file__).resolve().parent.glob("scrabble_native*.pyd"))
    if hashlib.sha256(native_path.read_bytes()).hexdigest() != frozen["native_extension_sha256"]:
        raise ValueError("M738 loaded native extension differs from implementation freeze")
    champion_path = REPO / "ai-vault-scrabble" / "AI_Vault" / "CHAMPION_REGISTRY.md"
    lexicon_path = REPO / frozen["lexicon"]
    if hashlib.sha256(champion_path.read_bytes()).hexdigest() != frozen["champion_registry_sha256"]:
        raise ValueError("M738 champion registry differs from implementation freeze")
    if hashlib.sha256(lexicon_path.read_bytes()).hexdigest() != frozen["lexicon_sha256"]:
        raise ValueError("M738 lexicon differs from implementation freeze")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    if (reservation.get("status") != "RESERVED"
            or reservation.get("frame") != [FRAME.start, FRAME.stop - 1]
            or reservation.get("freeze_sha256") != claimed):
        raise ValueError("M738 source reservation does not match frozen frame/runtime")
    return reservation


def _board_lines(board) -> list[str]:
    return ["".join("." if cell is None else cell.token() for cell in row)
            for row in board.grid]


def _root_row(game, view, seed: int, legal_count: int, hidden_world_count: int) -> dict:
    player = int(view.player)
    rack_sizes = [0, 0]
    rack_sizes[player] = len(view.rack)
    rack_sizes[1 - player] = int(view.opponent_rack_size)
    return {
        "seed": int(seed), "game_index": 0, "turn_index": len(game.history),
        "player": player, "scores_before": list(view.scores),
        "consecutive_zeros_before": int(game.consecutive_zeros),
        "board_before": _board_lines(game.board),
        "acting_rack_before": sorted(tile.token() for tile in view.rack),
        "rack_sizes_before": rack_sizes, "bag_count_before": int(view.bag_count),
        "legal_move_count": int(legal_count), "legal_play_count": int(legal_count),
        "hidden_world_count": int(hidden_world_count),
        "board_occupancy": int(view.board.tile_count()),
        "unseen_before": {str(k): int(v) for k, v in sorted(view.unseen.items()) if int(v)},
        "opponent_rack_size": int(view.opponent_rack_size),
        "public_history": [
            {"player": int(h["player"]), "notation": str(h["notation"]),
             "score": int(h["score"]), "scores": list(h["scores"])}
            for h in game.history
        ],
    }


class _CaptureAgent:
    def __init__(self, game, delegate, seed: int, bag_target: int, rows: list[dict]):
        self.game, self.delegate, self.seed = game, delegate, int(seed)
        self.bag_target, self.rows = int(bag_target), rows

    def choose(self, view):
        if (not self.rows and len(view.rack) == 7
                and int(view.opponent_rack_size) == 7
                and int(view.bag_count) == self.bag_target):
            from scrabble_engine.m675_information_set import enumerate_hidden_worlds
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 12 <= len(plays) <= 120:
                worlds = enumerate_hidden_worlds(
                    view.unseen, opponent_rack_size=view.opponent_rack_size,
                    bag_count=view.bag_count,
                )
                if 2 <= len(worlds) <= 32:
                    self.game.assert_tile_invariant()
                    self.rows.append(_root_row(
                        self.game, view, self.seed, len(plays), len(worlds)
                    ))
        return self.delegate.choose(view)


def _append_event(event: dict) -> None:
    with EVENTS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def collect() -> dict:
    if OUT.exists() or EVENTS.exists():
        raise FileExistsError("M738 source artifacts exist; one-shot frame cannot be rerun")
    reservation = _verify_freeze_and_reservation()
    reservation["status"] = "INVOKED"
    reservation["invoked_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    RESERVATION.write_text(json.dumps(reservation, sort_keys=True, indent=2) + "\n",
                           encoding="utf-8")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    started = time.monotonic()
    lexicon = get_cached_lexicon(default_lexicon_path())
    roots: list[dict] = []
    counts = {1: 0, 2: 0}
    games: list[dict] = []
    for offset, seed in enumerate(FRAME):
        if time.monotonic() - started >= TOTAL_CAP_SECONDS:
            raise TimeoutError("M738 14,400-second source cap reached; retire full frame")
        target = 1 if offset % 2 == 0 else 2
        game, captured = Game.new(lexicon, seed=seed), []
        agents = [
            _CaptureAgent(game, RandomAgent(seed=seed * 2 + seat, mode="plays"),
                          seed, target, captured) for seat in range(2)
        ]
        try:
            play_match(game, lambda player: agents[player], max_turns=MAX_TURNS)
            if not game.over:
                raise RuntimeError(f"M738 source game {seed} did not terminate")
            game.assert_tile_invariant()
            if captured:
                row = captured[0]
                if row["bag_count_before"] != target:
                    raise AssertionError("M738 captured root outside assigned exact bag stratum")
                roots.append(row)
                counts[target] += 1
            event = {"seed": seed, "target_bag_count": target,
                     "eligible": bool(captured), "game_terminal": True,
                     "elapsed_seconds": time.monotonic() - started}
            games.append(event)
            _append_event(event)
        except BaseException as exc:
            _append_event({"seed": seed, "target_bag_count": target,
                           "status": "FAILED", "error": f"{type(exc).__name__}: {exc}"})
            raise
        if counts == {1: QUOTA_PER_BAG, 2: QUOTA_PER_BAG}:
            break
    if counts != {1: QUOTA_PER_BAG, 2: QUOTA_PER_BAG} or len(roots) != ROOT_QUOTA:
        raise RuntimeError(f"M738 exact-bag source quota failed: {counts}; retire entire frame")
    payload = {
        "experiment": "M738", "status": "PUBLIC_COHORT_FROZEN",
        "source_frame": [7380201, 7381400], "games_attempted": len(games),
        "root_count": len(roots), "bag_counts": counts,
        "generator": "balanced exact-bag strata; two RandomAgent(mode=plays) seats",
        "elapsed_seconds": time.monotonic() - started,
        "roots": roots, "games": games,
    }
    payload["cohort_sha256"] = _canonical(payload)
    tmp = OUT.with_name(OUT.name + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, OUT)
    reservation.update({"status": "COMPLETE", "cohort_sha256": payload["cohort_sha256"],
                        "root_count": len(roots), "games_attempted": len(games)})
    RESERVATION.write_text(json.dumps(reservation, sort_keys=True, indent=2) + "\n",
                           encoding="utf-8")
    return {key: value for key, value in payload.items() if key not in {"roots", "games"}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if not args.run:
        parser.error("choose --run")
    print(json.dumps(collect(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
