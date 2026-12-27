"""M1479: retrospective descriptive postmortem of the 200 M1476 control games.

Reads only the audited M1476 control panel and turn telemetry. It is
outcome-conditioned descriptive diagnostics (no strength inference, no seed
reservation, no engine/default change) and does not use the candidate arm.
"""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("SCRABBLE_ENGINE", "rust")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL = EXP / "M1476_main_control_panel.json"
TURNS = EXP / "M1476_main_control_turns.jsonl"
OUTPUT = EXP / "M1479_postmortem.json"

PHASES = (("31+", 31, 999), ("15-30", 15, 30), ("7-14", 7, 14), ("1-6", 1, 6), ("0", 0, 0))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def phase(bag: int) -> str:
    for name, low, high in PHASES:
        if low <= bag <= high:
            return name
    return "other"


def mean(values: list[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import _ensure_trie, native_max_play_score

    started = time.perf_counter()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    games = panel["games_detail"]
    assert len(games) == 200
    by_key = {(int(g["seed"]), int(g["index"])): g for g in games}

    turns: list[dict] = []
    with TURNS.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("event_type") == "completed_decision":
                turns.append(row)
    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in turns:
        by_game[(int(row["seed"]), int(row["game_index"]))].append(row)

    groups = {
        "W": [g for g in games if g["outcome_a"] == 1.0],
        "D": [g for g in games if g["outcome_a"] == 0.5],
        "L": [g for g in games if g["outcome_a"] == 0.0],
    }

    result: dict = {
        "experiment": "M1479",
        "stage": "retrospective_descriptive_postmortem",
        "source": "audited M1476 main control arm only (champion defaults, Macondo Zig v1.0.8 SIU go auto)",
        "panel": PANEL.name,
        "panel_sha256": sha256(PANEL),
        "turns": TURNS.name,
        "turns_sha256": sha256(TURNS),
        "outcome_fields_used": True,
        "strength_inference_permitted": False,
        "official_seeds_used": False,
        "games": len(games),
        "turns_total": len(turns),
        "wdl": {name: len(rows) for name, rows in groups.items()},
        "score_a_mean": statistics.fmean(g["score_a"] for g in games),
        "score_b_mean": statistics.fmean(g["score_b"] for g in games),
        "spread_a_mean": statistics.fmean(g["score_a"] - g["score_b"] for g in games),
        "by_outcome": {},
    }

    for name in ("W", "L"):
        gs = groups[name]
        block: dict = {
            "games": len(gs),
            "score_a_mean": mean([g["score_a"] for g in gs]),
            "score_b_mean": mean([g["score_b"] for g in gs]),
            "spread_a_mean": mean([g["score_a"] - g["score_b"] for g in gs]),
            "phases": [],
            "bingos_50plus_per_game": {},
            "kinds": {},
            "mean_search_ms_per_decision": mean([g["mean_search_ms_per_decision"] for g in gs]),
        }
        for pname, low, high in PHASES:
            search_points, macondo_points, search_turns, macondo_turns = [], [], 0, 0
            for g in gs:
                rows = by_game[(g["seed"], g["index"])]
                s_pts = m_pts = 0
                for row in rows:
                    if row.get("bag_count_before") is None:
                        continue
                    if phase(int(row["bag_count_before"])) != pname:
                        continue
                    if row.get("agent_id") == "search":
                        search_turns += 1
                        s_pts += int(row.get("move_score") or 0)
                    else:
                        macondo_turns += 1
                        m_pts += int(row.get("move_score") or 0)
                search_points.append(s_pts)
                macondo_points.append(m_pts)
            block["phases"].append({
                "phase": pname,
                "search_points_mean": mean(search_points),
                "macondo_points_mean": mean(macondo_points),
                "net_mean": mean(search_points) - mean(macondo_points),
                "search_turns": search_turns,
                "macondo_turns": macondo_turns,
            })
        for actor in ("search", "macondo"):
            bingos = sum(
                1 for g in gs for row in by_game[(g["seed"], g["index"])]
                if (row.get("agent_id") == "search") == (actor == "search")
                and int(row.get("move_score") or 0) >= 50
            )
            block["bingos_50plus_per_game"][actor] = bingos / len(gs)
        block["kinds"]["search"] = dict(Counter(
            row.get("move_kind") for g in gs for row in by_game[(g["seed"], g["index"])]
            if row.get("agent_id") == "search"
        ))
        block["kinds"]["macondo"] = dict(Counter(
            row.get("move_kind") for g in gs for row in by_game[(g["seed"], g["index"])]
            if row.get("agent_id") != "search"
        ))
        result["by_outcome"][name] = block

    # Native raw max-score regret and opportunity counts on Search public views.
    regret_rows: list[dict] = []
    for row in turns:
        if row.get("agent_id") != "search":
            continue
        key = (int(row["seed"]), int(row["game_index"]))
        game = by_key[key]
        if game["outcome_a"] not in (0.0, 1.0):
            continue
        view = deserialize_view(row["public_view_before"], lexicon)
        max_score = int(native_max_play_score(view.board, view.rack, lexicon).max_score)
        if row.get("move_kind") == "play":
            # move_score includes the endgame rack-out bonus when the actor
            # empties; the notation's trailing integer is the play score itself.
            chosen_score = int(str(row.get("move_notation", "")).split()[-1])
        else:
            chosen_score = 0
        regret_rows.append({
            "key": key,
            "out": game["outcome_a"],
            "phase": phase(int(row["bag_count_before"])),
            "chosen": chosen_score,
            "max": max_score,
            "regret": max_score - chosen_score,
            "bag": int(row["bag_count_before"]),
        })
    regret_summary: dict = {"turns": len(regret_rows)}
    for label, selector in (
        ("overall", lambda r: True),
        ("W", lambda r: r["out"] == 1.0),
        ("L", lambda r: r["out"] == 0.0),
    ):
        rows = [r for r in regret_rows if selector(r)]
        item: dict = {
            "turns": len(rows),
            "max_score_mean": mean([r["max"] for r in rows]),
            "chosen_score_mean": mean([r["chosen"] for r in rows]),
            "regret_mean": mean([r["regret"] for r in rows]),
            "regret_median": statistics.median([r["regret"] for r in rows]),
            "regret_gt0": sum(r["regret"] > 0 for r in rows),
            "regret_ge5": sum(r["regret"] >= 5 for r in rows),
            "regret_ge15": sum(r["regret"] >= 15 for r in rows),
            "available_50plus": sum(r["max"] >= 50 for r in rows),
            "missed_50plus": sum(r["max"] >= 50 and r["chosen"] < 50 for r in rows),
            "phases": {},
        }
        for pname, _, _ in PHASES:
            pr = [r for r in rows if r["phase"] == pname]
            item["phases"][pname] = {
                "turns": len(pr),
                "regret_mean": mean([r["regret"] for r in pr]),
                "regret_p90": sorted(r["regret"] for r in pr)[int(0.9 * (len(pr) - 1))] if pr else None,
                "regret_max": max((r["regret"] for r in pr), default=None),
            }
        regret_summary[label] = item
    result["max_score_regret"] = regret_summary

    low = [r for r in regret_rows if r["max"] <= 20 and r["bag"] >= 7]
    result["low_max_score_turns"] = {
        "definition": "Search play turns with native max_play_score <= 20 and bag_count_before >= 7",
        "turns": len(low),
        "low_turns_in_wins": sum(r["out"] == 1.0 for r in low),
        "low_turns_in_losses": sum(r["out"] == 0.0 for r in low),
        "games_with_low_turn": len({r["key"] for r in low}),
        "games_with_low_turn_in_wins": len({r["key"] for r in low if r["out"] == 1.0}),
        "games_with_low_turn_in_losses": len({r["key"] for r in low if r["out"] == 0.0}),
    }
    result["elapsed_seconds"] = round(time.perf_counter() - started, 3)

    OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    compact = {k: v for k, v in result.items() if k not in ("by_outcome", "max_score_regret", "low_max_score_turns", "phases")}
    print(json.dumps(compact, indent=2))
    print(json.dumps({"wdl": result["wdl"], "low": result["low_max_score_turns"],
                      "regret_overall": result["max_score_regret"]["overall"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
