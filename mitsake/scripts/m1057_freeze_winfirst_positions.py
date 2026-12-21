"""Freeze disjoint M951 competitive/control views before win-first solver calls."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-951/data"
PREVIOUS = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-1056_frozen_positions.json"
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-1057_frozen_positions.json"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    old = json.loads(PREVIOUS.read_text(encoding="utf-8"))
    used = {item["view_sha256"] for item in old["positions"]}
    competitive, controls = [], []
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
                    or int(view.get("bag_count", -1)) != 0):
                continue
            total = len(view.get("rack", [])) + int(view.get("opponent_rack_size", -1))
            lead = int(view["scores"][view["player"]]) - int(view["scores"][1 - view["player"]])
            key = digest(view)
            if not 7 <= total <= 10 or key in used:
                continue
            item = {
                "source": str(trace.relative_to(ROOT)), "panel": str(panel_path.relative_to(ROOT)),
                "source_line": line_no, "seed": int(row["seed"]),
                "turn_index": int(row["turn_index"]), "player": int(row["player"]),
                "rack_total": total, "public_lead": lead, "view_sha256": key,
                "public_view": view,
            }
            (competitive if abs(lead) <= 60 else controls if lead <= -90 else []).append(item)
    competitive.sort(key=lambda r: (r["seed"], r["turn_index"]))
    controls.sort(key=lambda r: (r["seed"], r["turn_index"]))
    if len(competitive) < 3 or len(controls) < 3:
        raise SystemExit(f"insufficient untouched cohort: competitive={len(competitive)} controls={len(controls)}")
    selected = ([dict(item, stratum="competitive_can_flip") for item in competitive[:3]]
                + [dict(item, stratum="ordinary_losing_control") for item in controls[:3]])
    if len({item["view_sha256"] for item in selected}) != len(selected):
        raise SystemExit("duplicate position key in selected cohort")
    payload = {
        "experiment_id": "M-1057", "status": "POSITIONS_FROZEN_PRE_SOLVER",
        "source_collection": "complete M951 common-world games; public views only",
        "selection": "first three untouched search-seat views with |current lead|<=60, plus first three with lead<=-90; bag empty and 7-10 rack tiles",
        "positions": selected,
        "excluded_m1056_keys": sorted(used),
        "hidden_state_excluded": True,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT), "positions": [
        {k: item[k] for k in ("seed", "turn_index", "rack_total", "public_lead", "stratum", "view_sha256")}
        for item in selected]}, indent=2))


if __name__ == "__main__":
    main()
