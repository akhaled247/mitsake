"""Run frozen M698 depth-1 and depth-2 SearchAgent arms on a frozen public split."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent, rust_engine_enabled  # noqa: E402
from scrabble_engine.lexicon import get_cached_lexicon  # noqa: E402
from scrabble_engine.m675_exact_search import public_state_to_template  # noqa: E402
from scrabble_engine.moves import generate_plays, notation  # noqa: E402

CONFIG = {
    "candidates": 6,
    "trials": 4,
    "exact_endgame": True,
    "exact_endgame_tile_threshold": 6,
    "reply_eval": "max_score",
    "rollout_utility": "legacy",
    "rollout_depth_ms_cap": 2500.0,
    "candidate_pool": "equity",
    "consider_exchanges": False,
    "optional_features": "SearchAgent defaults, all opt-in search features disabled",
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _move_record(move, board) -> dict:
    return {
        "kind": move.kind,
        "notation": notation(board, move),
        "placements": [
            [item.row, item.col, item.letter, bool(item.is_blank)]
            for item in move.placements
        ],
        "score": int(move.score),
        "exchange": list(move.exchange),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), required=True)
    args = parser.parse_args()
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    base_implementation_path = exp / "M-698_implementation_freeze.json"
    amendment_path = exp / "M-698_implementation_freeze_amendment_01.json"
    implementation_path = amendment_path if amendment_path.exists() else base_implementation_path
    cohort_path = exp / f"M-698_{args.split}_cohort_freeze.json"
    out = exp / f"M-698_{args.split}_agent_actions.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite one-shot action record: {out}")
    if not rust_engine_enabled():
        raise SystemExit("M698 action collection requires the frozen Rust engine")

    implementation = json.loads(implementation_path.read_text(encoding="utf-8"))
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            raise SystemExit(f"implementation source changed: {item['path']}")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort["implementation_freeze_sha256"] != _sha(implementation_path):
        raise SystemExit("public cohort belongs to another implementation freeze")
    lexicon = get_cached_lexicon(implementation["lexicon_path"])
    outputs = []
    started = time.monotonic()
    for record in cohort["selected_roots"]:
        row = record["public_root"]
        root_id = hashlib.sha256(
            json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        agent_seed = int(root_id[:16], 16) % (2**31)
        template = public_state_to_template(row, lexicon)
        view = template.public_view(int(row["player"]))
        legal = generate_plays(view.board, view.rack, view.lexicon)
        if len(legal) != int(row["legal_play_count"]):
            raise SystemExit("public root legal support changed after cohort freeze")
        arms = []
        for depth in (1, 2):
            agent = SearchAgent(
                seed=agent_seed,
                candidates=CONFIG["candidates"],
                trials=CONFIG["trials"],
                exact_endgame=CONFIG["exact_endgame"],
                exact_endgame_tile_threshold=CONFIG["exact_endgame_tile_threshold"],
                reply_eval=CONFIG["reply_eval"],
                rollout_utility=CONFIG["rollout_utility"],
                rollout_depth=depth,
                rollout_depth_ms_cap=CONFIG["rollout_depth_ms_cap"],
                candidate_pool=CONFIG["candidate_pool"],
                consider_exchanges=CONFIG["consider_exchanges"],
            )
            # The SearchAgent receives the public view only. The reconstructed
            # hidden world held by `template` is never passed to the agent.
            move = agent.choose(view)
            if move not in legal:
                raise SystemExit(f"depth-{depth} selected an action outside legal support")
            stats = agent.last_stats
            arms.append({
                "depth": depth,
                "action": _move_record(move, view.board),
                "wall_seconds": stats.wall_seconds,
                "native_search_call_ms": stats.native_search_call_ms,
                "depth2_trials_full": stats.depth2_trials_full,
                "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
                "exact_solves": stats.exact_solves,
            })
        outputs.append({
            "root_id_sha256": root_id,
            "source_seed": record["source_seed"],
            "turn_index": record["turn_index"],
            "public_complexity": record["public_complexity"],
            "agent_seed": agent_seed,
            "arms": arms,
        })

    result = {
        "experiment": "M698",
        "split": args.split,
        "status": "BOTH_FROZEN_AGENT_ARMS_COMPLETED_ON_PUBLIC_ROOTS",
        "implementation_freeze_sha256": _sha(implementation_path),
        "cohort_freeze_sha256": _sha(cohort_path),
        "agent_config": CONFIG,
        "hidden_racks_bag_order_or_oracle_values_used": False,
        "elapsed_seconds": time.monotonic() - started,
        "roots": outputs,
    }
    result["actions_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "roots": len(outputs),
                      "elapsed_seconds": result["elapsed_seconds"],
                      "actions": [{"root": root["root_id_sha256"],
                                   "depth1": root["arms"][0]["action"]["notation"],
                                   "depth2": root["arms"][1]["action"]["notation"]}
                                  for root in outputs]}, indent=2))


if __name__ == "__main__":
    main()
