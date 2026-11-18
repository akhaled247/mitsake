"""Freeze raw M629 collection artifacts before offline scoring."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("development", "confirmation"):
        raise SystemExit("usage: m629_freeze_collection.py development|confirmation")
    stage = sys.argv[1]
    start, stop = (20270733, 20270752) if stage == "development" else (20270753, 20270772)
    prefix = f"M-629_action_conditioned_{stage}_{start}_{stop}"
    prefreeze = EXPERIMENTS / f"M-629_{stage}_freeze.json"
    panel = EXPERIMENTS / "bench-external" / f"{prefix}.json"
    turns = EXPERIMENTS / "bench-external" / f"{prefix}_turns.jsonl"
    target = EXPERIMENTS / f"M-629_{stage}_collection_freeze.json"
    if target.exists():
        raise FileExistsError(target)
    if not prefreeze.is_file() or not panel.is_file() or not turns.is_file():
        raise FileNotFoundError("M629 prefreeze and complete raw collection files are required")
    frozen_inputs = json.loads(prefreeze.read_text(encoding="utf-8"))
    if frozen_inputs.get("status") != "FROZEN_PRE_COLLECTION_AND_SCORING":
        raise RuntimeError("precollection freeze status is invalid")
    data = json.loads(panel.read_text(encoding="utf-8"))
    if data.get("experiment_id") != "M-629" or data.get("scheduled_games") != 20:
        raise RuntimeError("panel identity or scheduled game count mismatch")
    if data.get("truncated_games") != 0:
        raise RuntimeError("panel includes truncated games")
    expected = list(range(start, stop + 1))
    if [item.get("seed") for item in data.get("games_detail", [])] != expected:
        raise RuntimeError("panel game seed list differs from the preregistered block")
    groups: dict[int, list[dict]] = {}
    for line in turns.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            groups.setdefault(int(row["game_index"]), []).append(row)
    if sorted(groups) != list(range(20)):
        raise RuntimeError("turn telemetry does not contain all 20 game groups")
    for index, seed in enumerate(expected):
        rows = groups[index]
        if any(int(row["seed"]) != seed for row in rows):
            raise RuntimeError("turn stream seed differs from the registered game index")
        if not rows[-1].get("game_over"):
            raise RuntimeError("game group has no terminal turn")
        if any("acting_rack_before" in row for row in rows if row["agent_id"] != "macondo-simming"):
            raise RuntimeError("search-side rack leaked into telemetry")
    result = {
        "experiment_id": "M-629",
        "stage": stage,
        "status": "RAW_COLLECTION_FROZEN_BEFORE_SCORING",
        "seed_range": [start, stop],
        "prefreeze_sha256": digest(prefreeze),
        "panel_sha256": digest(panel),
        "turn_stream_sha256": digest(turns),
        "panel_bytes": panel.stat().st_size,
        "turn_stream_bytes": turns.stat().st_size,
        "turn_row_count": sum(len(rows) for rows in groups.values()),
        "game_group_count": len(groups),
        "truncated_games": data["truncated_games"],
        "per_game_turn_counts": {str(i): len(groups[i]) for i in sorted(groups)},
        "telemetry_label_boundary": "Macondo acting rack only; no search-side rack captured",
    }
    target.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "stage": stage,
                      "collection_freeze_sha256": digest(target),
                      "turn_rows": result["turn_row_count"]}, sort_keys=True))


if __name__ == "__main__":
    main()
