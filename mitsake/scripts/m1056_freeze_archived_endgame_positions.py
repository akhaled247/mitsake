"""Freeze untouched M951 public endgame views before solver evaluation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-951/data"
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-1056_frozen_positions.json"


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    eligible = []
    for trace in sorted(SOURCE.glob("*/common_world_sampling/turns.jsonl")):
        panel_path = trace.with_name("panel.json")
        panel = json.loads(panel_path.read_text(encoding="utf-8"))
        details = panel.get("games_detail", [])
        if panel.get("truncated_games") != 0 or not details or any(g.get("truncated") for g in details):
            continue
        for line_no, line in enumerate(trace.read_text(encoding="utf-8").splitlines(), 1):
            row = json.loads(line)
            view = row.get("public_view_before")
            if (row.get("search_seat") != 0 or not view or row.get("game_over")
                    or row.get("bag_count_before") != 0
                    or view.get("bag_count") != 0
                    or not 7 <= len(view.get("rack", [])) + int(view.get("opponent_rack_size", -1)) <= 10
                    or int(view.get("player", -1)) != int(row.get("player", -2))
                    or sum(map(int, view.get("unseen", {}).values())) != int(view.get("opponent_rack_size", -1))):
                continue
            eligible.append({
                "source": str(trace.relative_to(ROOT)), "panel": str(panel_path.relative_to(ROOT)),
                "source_line": line_no, "seed": int(row["seed"]),
                "turn_index": int(row["turn_index"]), "player": int(row["player"]),
                "rack_total": len(view["rack"]) + int(view["opponent_rack_size"]),
                "view_sha256": digest(view), "public_view": view,
            })
    eligible.sort(key=lambda r: (r["seed"], r["turn_index"], r["player"]))
    unique = []
    seen = set()
    for row in eligible:
        if row["view_sha256"] not in seen:
            seen.add(row["view_sha256"])
            unique.append(row)
    if len(unique) < 3:
        raise SystemExit(f"only {len(unique)} eligible unique views; no evaluation invoked")
    chosen = unique[:3]
    payload = {
        "experiment_id": "M-1056", "status": "POSITIONS_FROZEN_PRE_SOLVER",
        "source_collection": "M-951 complete common-world Macondo games; archive used only for untouched late decisions",
        "selection": "first three unique search-seat public views by seed/turn with bag empty and 7-10 combined rack tiles",
        "candidate_count": len(unique), "positions": chosen,
        "hidden_state_excluded": True,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT), "candidate_count": len(unique),
                      "selected": [{k: row[k] for k in ("seed", "turn_index", "player", "rack_total", "view_sha256")} for row in chosen]}, indent=2))


if __name__ == "__main__":
    main()
