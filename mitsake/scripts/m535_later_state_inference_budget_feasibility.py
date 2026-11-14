"""M535: probe bounded inference on the first eligible later M530 state."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scripts.m531_macondo_bot_inventory_audit import board_rows, move_from_row

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = EXP / "M-530_panel.jsonl"
OUTPUT = EXP / "M-535_later_state_inference_budget_feasibility.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-instrumented.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
BUDGETS = (50, 100, 200)
REPEATS = 3
SEED = hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()
METRICS = re.compile(r"^METRICS: elapsed_ns=(\d+) ctx_err=(.*?) inferred=(-?\d+) details=(.*)$", re.M)


def select_position() -> dict:
    records = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line]
    grouped: dict[tuple[int, int], list[dict]] = {}
    for row in records:
        grouped.setdefault((int(row["seed"]), int(row["game_index"])), []).append(row)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    for (_, game_index), rows in sorted(grouped.items()):
        rows.sort(key=lambda row: int(row["turn_index"]))
        game = Game.new(lexicon, seed=int(rows[0]["seed"]))
        seat = int(rows[0]["search_seat"])
        search_plays = 0
        previous = None
        for row in rows:
            if (row["player"] != game.turn or board_rows(game) != row["board_before"]
                    or game.scores != row["scores_before"] or len(game.bag) != int(row["bag_count_before"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_before"]):
                raise RuntimeError("trace replay diverged before M535 selection")
            preceding_tiles = 0
            if previous is not None:
                preceding_tiles = sum(1 for a, b in zip(previous["board_before"], previous["board_after"])
                                      for x, y in zip(a, b) if x == "." and y != ".")
            if (row["player"] != seat and search_plays >= 5 and len(game.bag) >= 15
                    and previous is not None and previous["player"] == seat
                    and previous["move_kind"] == "play" and 1 <= preceding_tiles <= 6
                    and row["move_kind"] == "play"):
                cgp = game_to_cgp(game, on_turn=game.turn, lexicon="NWL23", hide_opponent_rack=True)
                return {"seed": int(row["seed"]), "game_index": game_index,
                        "turn_index": int(row["turn_index"]), "search_plays_before": search_plays,
                        "previous_search_tiles": preceding_tiles, "bag_count": len(game.bag),
                        "cgp": cgp, "cgp_sha256": hashlib.sha256(cgp.encode()).hexdigest()}
            move = move_from_row(row)
            if row["player"] == seat and move.kind == "play":
                search_plays += 1
            game.apply(move)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_after"]):
                raise RuntimeError("trace replay diverged after M535 selection move")
            previous = row
    raise RuntimeError("no M535 state met the frozen public-state selector")


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    position = select_position()
    env = os.environ.copy()
    env.update({"MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
                "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()), "MACONDO_BOT_SEED": SEED})
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    rows = []
    started = time.monotonic()
    for budget in BUDGETS:
        for repeat in range(REPEATS):
            call_env = dict(env, MACONDO_BOT_INFERENCE_BUDGET=str(budget))
            with tempfile.NamedTemporaryFile("w", suffix=".cgp", encoding="utf-8", delete=False) as f:
                f.write(position["cgp"])
                cgp_path = Path(f.name)
            t0 = time.monotonic()
            try:
                proc = subprocess.run([str(HELPER), str(cgp_path), "SIMMING_INFER_BOT"], cwd=MACONDO_DIR,
                                      env=call_env, capture_output=True, text=True, timeout=15)
                output = proc.stdout + "\n" + proc.stderr
                match = METRICS.search(output)
                play = next((line.split("PLAY:", 1)[1].strip() for line in proc.stdout.splitlines()
                             if line.startswith("PLAY:")), None)
                row = {"budget": budget, "repeat": repeat, "return_code": proc.returncode,
                       "process_wall_seconds": time.monotonic() - t0, "play": play,
                       "stdout_tail": proc.stdout[-3000:], "stderr_tail": proc.stderr[-3000:]}
                if match:
                    row.update({"bestplay_seconds": int(match.group(1)) / 1e9, "context_error": match.group(2),
                                "inferred_racks": int(match.group(3)), "bestplay_details": match.group(4)})
                else:
                    row["metrics_missing"] = True
                rows.append(row)
            except subprocess.TimeoutExpired as exc:
                rows.append({"budget": budget, "repeat": repeat, "timeout": True,
                             "process_wall_seconds": time.monotonic() - t0,
                             "stdout_tail": str(exc.stdout)[-3000:], "stderr_tail": str(exc.stderr)[-3000:]})
            finally:
                cgp_path.unlink(missing_ok=True)
        if time.monotonic() - started > 240:
            break
    result = {"experiment_id": "M-535", "classification": "opened-trace fixed-state inference feasibility only",
              "position": {k: v for k, v in position.items() if k != "cgp"},
              "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
              "budgets": BUDGETS, "repeats": REPEATS, "seed": SEED, "rows": rows,
              "elapsed_seconds": time.monotonic() - started}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-535", "position": result["position"], "calls": len(rows),
                      "nonzero_posteriors": sum(x.get("inferred_racks", 0) > 0 for x in rows),
                      "output": str(OUTPUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
