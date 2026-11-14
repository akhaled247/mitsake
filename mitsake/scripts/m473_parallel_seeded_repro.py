"""Check same-CGP helper repeatability at Macondo's default sim thread count."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import derive_macondo_bot_seed, macondo_bot_play

MASTER_SEED = "4d34373200000000000000000000000000000000000000000000000000000000"


def run(seed: int, helper: Path, macondo_dir: Path, out: Path) -> dict:
    helper = helper.resolve()
    macondo_dir = macondo_dir.resolve()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=seed)
    cgp = game_to_cgp(game, on_turn=game.turn, lexicon="NWL23")
    derived_seed = derive_macondo_bot_seed(MASTER_SEED, cgp)
    os.environ["MACONDO_CGP_BOT_EXE"] = str(helper)
    os.environ["MACONDO_BOT_MASTER_SEED"] = MASTER_SEED
    os.environ.pop("MACONDO_BOT_SEED", None)
    os.environ.pop("MACONDO_BOT_SIM_THREADS", None)
    os.environ["MACONDO_BOT_TIMEOUT_SEC"] = "2"

    outputs = []
    errors = []
    for repetition in range(3):
        started = time.perf_counter()
        try:
            plays = macondo_bot_play(
                cgp,
                bot_code="SIMMING_BOT",
                cgp_bot_exe=helper,
                macondo_data_dir=macondo_dir,
                timeout=2.0,
            )
            outputs.append(
                {
                    "repetition": repetition,
                    "play": plays[0],
                    "elapsed_ms": (time.perf_counter() - started) * 1000.0,
                }
            )
        except Exception as exc:
            errors.append(
                {
                    "repetition": repetition,
                    "error": repr(exc),
                    "elapsed_ms": (time.perf_counter() - started) * 1000.0,
                }
            )

    result = {
        "experiment": "M-473",
        "seed": seed,
        "helper": str(helper),
        "master_seed": MASTER_SEED,
        "derived_helper_seed": derived_seed,
        "sim_threads_setting": "unset (Macondo default)",
        "python_cpu_count": os.cpu_count(),
        "helper_timeout_seconds": 2,
        "canonical_cgp_sha256": hashlib.sha256(cgp.strip().encode("utf-8")).hexdigest(),
        "outputs": outputs,
        "errors": errors,
        "plays_identical": len(outputs) == 3 and len({row["play"] for row in outputs}) == 1,
        "all_calls_complete": len(outputs) == 3 and not errors,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20268142)
    parser.add_argument("--helper", type=Path, required=True)
    parser.add_argument("--macondo-dir", type=Path, required=True)
    parser.add_argument("--json-out", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.seed, args.helper, args.macondo_dir, args.json_out)
    print(json.dumps({"plays_identical": result["plays_identical"], "all_calls_complete": result["all_calls_complete"], "out": str(args.json_out)}))
