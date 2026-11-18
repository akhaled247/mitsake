"""One-shot 200-game M685 state-directed cohort-size feasibility run."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-685_implementation_freeze.json"
OUT = EXP / "M-685_public_cohort.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if data.get("status") != "FROZEN_PRE_COLLECTION" or recorded != actual:
        raise SystemExit("M685 freeze missing or checksum-invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M685 frozen source changed: {item['path']}")
    return data


def collect() -> None:
    frozen = verify_freeze()
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M685 public cohort: {OUT}")
    from m684_generation_feasibility import GeneratorAgent
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon
    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    rows, games = [], []
    started = time.monotonic()
    for index, seed in enumerate(range(6850001, 6850201)):
        game = Game.new(lexicon, seed=seed)
        captured = [False]
        agents = [GeneratorAgent(
            game, RandomAgent(seed=seed * 2 + player), seed,
            "state_directed", captured, rows,
        ) for player in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M685 source game incomplete at seed {seed}; retire all seeds")
        games.append({"seed": seed, "terminal": True, "end_reason": game.end_reason,
                      "plies": len(game.history), "eligible": captured[0]})
        if (index + 1) % 20 == 0:
            dev = sum(r["source_seed"] <= 6850100 for r in rows)
            held = len(rows) - dev
            print(f"M685 {index+1}/200; development={dev}; heldout={held}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M685", "kind": "state-directed public cohort feasibility only",
        "implementation_freeze_sha256": digest(FREEZE),
        "seed_range": [6850001, 6850200],
        "split": {"development": [6850001, 6850100],
                  "heldout": [6850101, 6850200]},
        "generator": "frozen M684 state-directed policy; no changes",
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "games": games, "rows": rows,
        "eligible_counts": {
            "development": sum(r["source_seed"] <= 6850100 for r in rows),
            "heldout": sum(r["source_seed"] > 6850100 for r in rows),
        },
    }
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({k: v for k, v in payload.items() if k not in {"rows", "games"}}, indent=2))


if __name__ == "__main__":
    collect()
