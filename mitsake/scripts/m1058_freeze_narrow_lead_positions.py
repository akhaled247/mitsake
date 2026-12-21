"""Freeze the complete M955 narrow-lead endgame pool before outcome searches."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-955/data"
PREVIOUS = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = PREVIOUS / "M-1058_frozen_positions.json"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    excluded = set()
    for name in ("M-1056_frozen_positions.json", "M-1057_frozen_positions.json"):
        prior = json.loads((PREVIOUS / name).read_text(encoding="utf-8"))
        excluded.update(item["view_sha256"] for item in prior["positions"])

    selected = []
    for trace in sorted(SOURCE.glob("*/independent_sampling/turns.jsonl")):
        panel_path = trace.with_name("panel.json")
        panel = json.loads(panel_path.read_text(encoding="utf-8"))
        details = panel.get("games_detail", [])
        if panel.get("truncated_games") != 0 or not details or any(g.get("truncated") for g in details):
            continue
        for line_no, line in enumerate(trace.read_text(encoding="utf-8").splitlines(), 1):
            row = json.loads(line)
            view = row.get("public_view_before")
            if (row.get("search_seat") != 0 or not view or row.get("game_over")
                    or int(view.get("bag_count", -1)) != 0):
                continue
            rack_total = len(view.get("rack", [])) + int(view.get("opponent_rack_size", -1))
            lead = int(view["scores"][view["player"]]) - int(view["scores"][1 - view["player"]])
            key = digest(view)
            if not 7 <= rack_total <= 10 or abs(lead) > 35 or key in excluded:
                continue
            selected.append({
                "source": str(trace.relative_to(ROOT)), "panel": str(panel_path.relative_to(ROOT)),
                "source_line": line_no, "seed": int(row["seed"]),
                "turn_index": int(row["turn_index"]), "player": int(row["player"]),
                "rack_total": rack_total, "public_lead": lead,
                "view_sha256": key, "public_view": view,
            })
    selected.sort(key=lambda r: (r["seed"], r["turn_index"], r["player"]))
    deduped = []
    seen = set()
    for row in selected:
        if row["view_sha256"] not in seen:
            seen.add(row["view_sha256"])
            deduped.append(row)
    if len(deduped) != 8:
        raise SystemExit(f"frozen M955 pool expected 8 unique rows, found {len(deduped)}")
    payload = {
        "experiment_id": "M-1058", "status": "POSITIONS_FROZEN_PRE_SEARCH",
        "source_collection": "M955 independent_sampling complete archived games",
        "selection": "entire eligible pool, chronological seed/turn; search-seat public views, bag empty, 7-10 combined rack tiles, absolute public lead <=35",
        "previous_position_keys_excluded": sorted(excluded),
        "positions": deduped, "hidden_state_excluded": True,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT), "n": len(deduped), "positions": [
        {k: r[k] for k in ("seed", "turn_index", "rack_total", "public_lead", "view_sha256")}
        for r in deduped]}, indent=2))


if __name__ == "__main__":
    main()
