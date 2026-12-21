"""Compare 4- and 32-trial root choices on frozen public M1099 positions."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, notation

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
INPUT = EXPERIMENTS / "M1099_turn_progress.jsonl"
PREREG = EXPERIMENTS / "M1181_m1099_root_budget_saturation_preregistration.md"
OUTPUT = EXPERIMENTS / "M1181_m1099_root_budget_saturation_results.json"


def _read_positions() -> list[dict]:
    rows = [json.loads(line) for line in INPUT.read_text(encoding="utf-8").splitlines() if line]
    selected: list[dict] = []
    for cluster in sorted({int(row["cluster_index"]) for row in rows}):
        cluster_rows = [
            row for row in rows
            if int(row["cluster_index"]) == cluster
            and row.get("agent_id") == "search"
            and row.get("event_type") == "completed_decision"
            and isinstance(row.get("public_view_before"), dict)
        ]
        for phase in ("early", "mid"):
            phase_rows = []
            for row in cluster_rows:
                bag = int(row["public_view_before"]["bag_count"])
                if (phase == "early" and bag > 45) or (phase == "mid" and 16 <= bag <= 45):
                    phase_rows.append(row)
            phase_rows.sort(key=lambda row: (int(row["game_index"]), int(row["turn_index"])))
            if not phase_rows:
                raise ValueError(f"M1099 cluster {cluster} has no eligible {phase} public view")
            row = phase_rows[0]
            selected.append({"cluster_index": cluster, "phase": phase, "row": row})
    if len(selected) != 40 or len({(item["cluster_index"], item["phase"]) for item in selected}) != 40:
        raise ValueError("M1181 selection did not produce exactly 20 paired early/mid clusters")
    return selected


def _choose(view, *, seed: int, trials: int, lexicon) -> dict:
    agent = SearchAgent(
        seed=seed,
        candidates=6,
        trials=trials,
        rollout_depth=1,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity",
        reject_score_sacrifice_override=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    legal = generate_plays(view.board, view.rack, lexicon)
    legal_keys = {candidate.placement_key() for candidate in legal}
    if move.kind == "play" and move.placement_key() not in legal_keys:
        raise ValueError("SearchAgent returned a move not present in current public legal generation")
    if move.kind not in ("play", "exchange", "pass"):
        raise ValueError(f"unknown move kind {move.kind}")
    return {
        "action": notation(view.board, move),
        "kind": move.kind,
        "elapsed_ms": elapsed_ms,
        "legal_play_count": len(legal),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite {args.output}")
    input_sha = hashlib.sha256(INPUT.read_bytes()).hexdigest()
    prereg_sha = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    source_path = ROOT / "mitsake" / "scrabble_engine" / "agents.py"
    source_sha = hashlib.sha256(source_path.read_bytes()).hexdigest()
    native_candidates = sorted((ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native").glob("scrabble_native*.pyd"))
    if len(native_candidates) != 1:
        raise RuntimeError(f"expected one local native extension, found {len(native_candidates)}")
    native_path = native_candidates[0]
    native_sha = hashlib.sha256(native_path.read_bytes()).hexdigest()
    rows = _read_positions()
    lexicon = get_cached_lexicon(default_lexicon_path())

    # Warm the native trie outside all measured rows; discard the warmup action.
    first = rows[0]
    warm_view = deserialize_view(first["row"]["public_view_before"], lexicon)
    _choose(warm_view, seed=11810000, trials=4, lexicon=lexicon)

    paired = []
    for item in rows:
        row = item["row"]
        view = deserialize_view(row["public_view_before"], lexicon)
        seed = 11810000 + int(item["cluster_index"]) * 10 + (0 if item["phase"] == "early" else 1)
        control = _choose(view, seed=seed, trials=4, lexicon=lexicon)
        treatment = _choose(view, seed=seed, trials=32, lexicon=lexicon)
        paired.append({
            "cluster_index": int(item["cluster_index"]),
            "phase": item["phase"],
            "game_index": int(row["game_index"]),
            "turn_index": int(row["turn_index"]),
            "source_seed": int(row["seed"]),
            "view_sha256": hashlib.sha256(
                json.dumps(row["public_view_before"], sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest(),
            "diagnostic_seed": seed,
            "control_4_trials": control,
            "treatment_32_trials": treatment,
            "action_changed": control["action"] != treatment["action"],
        })
    phases = {}
    for phase in ("early", "mid"):
        subset = [row for row in paired if row["phase"] == phase]
        phases[phase] = {
            "n": len(subset),
            "changed": sum(row["action_changed"] for row in subset),
            "change_rate": sum(row["action_changed"] for row in subset) / len(subset),
        }
    changed = sum(row["action_changed"] for row in paired)
    result = {
        "experiment_id": "M1181",
        "status": "COMPLETE_DIAGNOSTIC_ONLY",
        "preregistration": str(PREREG.relative_to(ROOT)),
        "preregistration_sha256": prereg_sha,
        "input": str(INPUT.relative_to(ROOT)),
        "input_sha256": input_sha,
        "engine_source": str(source_path.relative_to(ROOT)),
        "engine_source_sha256": source_sha,
        "native_binary": str(native_path.relative_to(ROOT)),
        "native_binary_sha256": native_sha,
        "selected_positions": len(paired),
        "changed_actions": changed,
        "change_rate": changed / len(paired),
        "phase_summary": phases,
        "positions": paired,
        "limits": [
            "No games, Macondo calls, official seed reservations, or outcome fields were used.",
            "Action sensitivity is not action quality, playing strength, or a default-adoption result.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "status", "selected_positions", "changed_actions", "change_rate", "phase_summary",
        "input_sha256", "engine_source_sha256", "native_binary_sha256",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
