"""M531: bounded single-state Macondo bot-code/helper feasibility audit."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = EXP / "M-530_panel.jsonl"
OUTPUT = EXP / "M-531_macondo_bot_inventory_audit.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
BOT_CODES = ("SIMMING_BOT", "SIMMING_INFER_BOT", "FAST_ML_BOT", "SIMMING_WITH_ML_EVAL_BOT")
PER_BOT_TIMEOUT = 15.0
TOTAL_CAP = 90.0


def board_rows(game: Game) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in game.board.grid]


def move_from_row(row: dict) -> Move:
    if row["move_kind"] == "pass":
        return Move(kind="pass")
    if row["move_kind"] == "exchange":
        return Move(kind="exchange", exchange=tuple(row["move_notation"][5:].replace(" ", "")))
    placements = []
    for r, (before, after) in enumerate(zip(row["board_before"], row["board_after"])):
        for c, (old, new) in enumerate(zip(before, after)):
            if old == "." and new != ".":
                placements.append(Placement(r, c, new.upper(), new.islower()))
            elif old != new:
                raise RuntimeError("trace contains an unexpected board change")
    if not placements:
        raise RuntimeError("play trace row has no placements")
    return Move(kind="play", placements=tuple(placements))


def select_position() -> dict:
    records = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line]
    by_game: dict[int, list[dict]] = {}
    for row in records:
        by_game.setdefault(int(row["game_index"]), []).append(row)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    for game_index in sorted(by_game):
        rows = sorted(by_game[game_index], key=lambda row: int(row["turn_index"]))
        game = Game.new(lexicon, seed=int(rows[0]["seed"]))
        search_seat = int(rows[0]["search_seat"])
        search_plays = 0
        for row in rows:
            if row["player"] != game.turn:
                raise RuntimeError("trace/player mismatch during fixed-position reconstruction")
            if (board_rows(game) != row["board_before"] or game.scores != row["scores_before"]
                    or len(game.bag) != int(row["bag_count_before"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_before"]):
                raise RuntimeError("fixed-position replay state differs from the recorded trace")
            if (game.turn != search_seat and len(game.bag) > 0 and search_plays >= 3
                    and row["move_kind"] == "play"):
                cgp = game_to_cgp(game, on_turn=game.turn, lexicon="NWL23", hide_opponent_rack=True)
                return {
                    "game_index": game_index, "seed": int(row["seed"]),
                    "turn_index": int(row["turn_index"]), "search_plays_before": search_plays,
                    "bag_count": len(game.bag), "cgp": cgp,
                    "cgp_sha256": hashlib.sha256(cgp.encode("utf-8")).hexdigest(),
                }
            move = move_from_row(row)
            was_search_play = int(row["player"]) == search_seat and move.kind == "play"
            game.apply(move)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_after"]):
                raise RuntimeError("fixed-position replay after-state differs from recorded trace")
            if was_search_play:
                search_plays += 1
    raise RuntimeError("no state satisfies the preregistered deterministic selector")


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    if not HELPER.is_file() or not (MACONDO_DIR / "macondo.exe").is_file() or not ORT.is_file():
        raise FileNotFoundError("pinned Macondo helper/executable/ONNX Runtime input is missing")
    position = select_position()
    env = os.environ.copy()
    env.update({
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
        "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()),
    })
    for key in ("MACONDO_BOT_SEED", "MACONDO_BOT_MASTER_SEED"):
        env.pop(key, None)
    started = time.monotonic()
    results = []
    for code in BOT_CODES:
        remaining = TOTAL_CAP - (time.monotonic() - started)
        if remaining <= 0:
            results.append({"bot_code": code, "status": "TOTAL_WALL_CAP_EXPIRED"})
            break
        call_started = time.monotonic()
        try:
            play = macondo_bot_play(
                position["cgp"], bot_code=code, cgp_bot_exe=HELPER,
                macondo_data_dir=MACONDO_DIR, timeout=min(PER_BOT_TIMEOUT, remaining),
            )
            results.append({"bot_code": code, "status": "PLAY_RETURNED", "play": play[0],
                            "elapsed_seconds": time.monotonic() - call_started})
        except Exception as exc:  # each candidate is an isolated bounded feasibility probe
            results.append({"bot_code": code, "status": "HELPER_ERROR_OR_TIMEOUT",
                            "error_type": type(exc).__name__, "error": str(exc)[-1000:],
                            "elapsed_seconds": time.monotonic() - call_started})
    result = {
        "experiment_id": "M-531", "classification": "source_and_single_position_feasibility_only",
        "position": {key: value for key, value in position.items() if key != "cgp"},
        "runtime": {"helper": str(HELPER), "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
                    "macondo_version": "v0.13.9", "decision_context_seconds": 3.0,
                    "outer_timeout_per_bot_seconds": PER_BOT_TIMEOUT, "total_cap_seconds": TOTAL_CAP,
                    "sim_threads": 1, "ort": str(ORT),
                    "ort_sha256": hashlib.sha256(ORT.read_bytes()).hexdigest()},
        "elapsed_seconds": time.monotonic() - started, "bot_results": results,
        "strength_inference": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
