from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def main() -> None:
    arms: dict[str, object] = {}
    for arm in ("control", "treatment"):
        path = EXP / f"M-598_{arm}_panel.json"
        panel = json.loads(path.read_text(encoding="utf-8"))
        games = panel["games_detail"]
        full_wall = [float(value) for game in games for value in game["full_decision_wall_ms_by_decision"]]
        native = [float(value) for game in games for value in game["native_search_call_ms_by_decision"]]
        arms[arm] = {
            "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "search_decisions": sum(int(game["search_decisions"]) for game in games),
            "depth2_trials_full": sum(int(game["depth2_trials_full"]) for game in games),
            "full_trials_per_decision": sum(int(game["depth2_trials_full"]) for game in games)
            / sum(int(game["search_decisions"]) for game in games),
            "search_rollout_elapsed_ms": sum(float(game["search_rollout_elapsed_ms"]) for game in games),
            "mean_rollout_ms_per_decision": sum(float(game["search_rollout_elapsed_ms"]) for game in games)
            / sum(int(game["search_decisions"]) for game in games),
            "native_search_call_ms_mean": statistics.mean(native),
            "native_search_call_ms_max": max(native),
            "native_calls_over_1200ms": sum(value > 1200 for value in native),
            "exact_endgame_seconds": sum(float(game.get("exact_endgame_seconds", 0)) for game in games),
            "exact_endgame_solves": sum(int(game.get("exact_endgame_solves", 0)) for game in games),
            "exact_endgame_nodes": sum(int(game.get("exact_endgame_nodes", 0)) for game in games),
            "full_decision_wall_ms_mean": statistics.mean(full_wall),
            "full_decision_wall_ms_max": max(full_wall),
            "full_decisions_over_1200ms": sum(value > 1200 for value in full_wall),
        }
    result = {
        "experiment_id": "M-598",
        "scope": "descriptive compute/timing audit; no strength inference",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "arms": arms,
    }
    (EXP / "M-598_resource_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
