"""M614 frozen A/B bounded exact-search treatment runner."""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.native_bridge import native_solve_exact_bounded_diagnostic

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXPERIMENTS / "M-614_position_cohort.json"
OUT = EXPERIMENTS / "M-614_development_results.json"
ARMS = {"A": False, "B": True}


def persist(payload: dict) -> None:
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)


def action_key(move) -> dict:
    if move is None:
        return {"kind": "pass"}
    return {
        "kind": move.kind,
        "placements": sorted(
            (p.row, p.col, p.letter, p.is_blank) for p in move.placements
        ),
        "exchange": sorted(move.exchange),
    }


def main() -> None:
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    states = cohort["development"]
    if len(states) != 8:
        raise RuntimeError("frozen development cohort does not contain eight states")
    rows = []
    payload = {
        "experiment_id": "M-614",
        "stage": "development",
        "status": "RUNNING",
        "cohort_sha256": __import__("hashlib").sha256(COHORT.read_bytes()).hexdigest(),
        "arms": {"A": "baseline, value/bound TT", "B": "TT best-action ordering"},
        "time_budget_ms": 6000,
        "repetitions_per_state_arm": 2,
        "states_expected": 8,
        "states": [],
        "rows": rows,
        "python": sys.version,
        "platform": platform.platform(),
    }
    persist(payload)
    total = len(states) * 4
    for state_index, item in enumerate(states):
        for repetition in range(2):
            order = ["A", "B"] if (state_index + repetition) % 2 == 0 else ["B", "A"]
            for arm in order:
                game = Game.from_dict(item["state"], lex)
                started = time.perf_counter()
                result, complete, elapsed_ms, stats = native_solve_exact_bounded_diagnostic(
                    game,
                    time_budget_ms=6000,
                    root_player=game.turn,
                    max_rack_tiles=12,
                    preserve_completed_root_action=False,
                    root_order=0,
                    internal_order=0,
                    streaming=False,
                    tt_action_ordering=ARMS[arm],
                )
                row = {
                    "state_id": item["state_id"],
                    "state_index": state_index,
                    "repetition": repetition,
                    "arm": arm,
                    "arm_order": order,
                    "complete": bool(complete),
                    "score_diff": result.score_diff if complete else None,
                    "best_action": action_key(result.move) if complete else None,
                    "nodes": result.nodes,
                    "elapsed_ms": float(elapsed_ms),
                    "wall_ms": (time.perf_counter() - started) * 1000.0,
                    **stats,
                }
                rows.append(row)
                payload["completed_calls"] = len(rows)
                payload["last_row"] = row
                persist(payload)
                print(
                    f"[{len(rows)}/{total}] {item['state_id']} rep={repetition} arm={arm} "
                    f"complete={complete} elapsed={elapsed_ms:.1f}ms nodes={result.nodes} "
                    f"promotions={stats['tt_action_promotions']}",
                    flush=True,
                )
    payload["status"] = "COMPLETE" if len(rows) == total else "INCOMPLETE"
    payload.pop("last_row", None)
    persist(payload)


if __name__ == "__main__":
    main()
