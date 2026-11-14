from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter
from pathlib import Path

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import macondo_bot_play


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--json-out", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    macondo_dir = repo / ".tools" / "macondo-v0.13.8"
    helper = repo / ".tools" / "macondo-cgp-bot.exe"
    if args.calls < 1 or not helper.is_file() or not macondo_dir.is_dir():
        raise SystemExit("invalid call count or missing pinned Macondo helper/data")

    game = Game.new(get_cached_lexicon(default_lexicon_path()), seed=3182026)
    cgp = game_to_cgp(game, on_turn=0, lexicon="NWL23", hide_opponent_rack=True)
    cgp_hash = hashlib.sha256(cgp.encode()).hexdigest()
    moves: list[str] = []
    elapsed: list[float] = []
    for _ in range(args.calls):
        started = time.perf_counter()
        result = macondo_bot_play(
            cgp,
            bot_code="SIMMING_BOT",
            cgp_bot_exe=helper,
            macondo_data_dir=macondo_dir,
            timeout=args.timeout,
        )
        elapsed.append(time.perf_counter() - started)
        moves.append(result[0])

    counts = Counter(moves)
    result = {
        "experiment": "M-318",
        "calls_requested": args.calls,
        "calls_completed": len(moves),
        "bot_code": "SIMMING_BOT",
        "cgp_sha256": cgp_hash,
        "cgp": cgp,
        "game_seed": 3182026,
        "macondo_pin": "v0.13.8+14c080b57608",
        "helper_sha256": hashlib.sha256(helper.read_bytes()).hexdigest(),
        "moves": moves,
        "move_counts": dict(sorted(counts.items())),
        "distinct_moves": len(counts),
        "elapsed_seconds": [round(x, 6) for x in elapsed],
        "elapsed_min_seconds": round(min(elapsed), 6),
        "elapsed_max_seconds": round(max(elapsed), 6),
        "decision": "variable" if len(counts) > 1 else "single_move_inconclusive",
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("cgp", "moves", "elapsed_seconds")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
