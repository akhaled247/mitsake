"""Outcome-stratified public/action-only census of audited M1372 losses."""

from __future__ import annotations

import collections
import hashlib
import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL_PATH = EXP / "M1372_main.panel.json"
TURNS_PATH = EXP / "M1372_main.turns.jsonl"


def mean_or_none(values: list[float]) -> float | None:
    return statistics.mean(values) if values else None


def summarize(games: list[dict], turns_by_game: dict[int, list[dict]]) -> dict:
    selected = [t for g in games for t in turns_by_game[g["index"]]]
    bagless_last = []
    for g in games:
        bagless = [t for t in turns_by_game[g["index"]] if t["bag_count_before"] == 0]
        if bagless:
            bagless_last.append((g, bagless[-1], len(bagless)))

    phase = {}
    for label, pred in (
        ("bag_gt_14", lambda t: t["bag_count_before"] > 14),
        ("bag_1_to_14", lambda t: 1 <= t["bag_count_before"] <= 14),
        ("bag_zero", lambda t: t["bag_count_before"] == 0),
    ):
        rows = [t for t in selected if pred(t)]
        bingo_moves = sum(
            any(len(str(w)) >= 7 for w in (t.get("move_words") or [])) for t in rows
        )
        phase[label] = {
            "decisions": len(rows),
            "actions": dict(collections.Counter(t["move_kind"] for t in rows)),
            "bingo_word_moves": bingo_moves,
            "bingo_rate": (bingo_moves / len(rows)) if rows else None,
            "mean_score": mean_or_none([float(t.get("move_score") or 0) for t in rows]),
            "mean_decision_ms": mean_or_none(
                [float(t.get("search_full_decision_wall_ms") or 0) for t in rows]
            ),
            "simulations_positive": sum((t.get("search_completed_simulations") or 0) > 0 for t in rows),
        }

    pre_margin = [float(t["scores_before"][0] - t["scores_before"][1]) for _, t, _ in bagless_last]
    terminal_delta = [float(g["spread_a"] - m) for (g, _, _), m in zip(bagless_last, pre_margin)]
    return {
        "games": len(games),
        "wins_draws_losses": {
            "wins": sum(g["spread_a"] > 0 for g in games),
            "draws": sum(g["spread_a"] == 0 for g in games),
            "losses": sum(g["spread_a"] < 0 for g in games),
        },
        "mean_spread_a": mean_or_none([float(g["spread_a"]) for g in games]),
        "end_reasons": dict(collections.Counter(g["end_reason"] for g in games)),
        "search_decisions": len(selected),
        "action_counts": dict(collections.Counter(t["move_kind"] for t in selected)),
        "bingo_word_moves": sum(
            any(len(str(w)) >= 7 for w in (t.get("move_words") or [])) for t in selected
        ),
        "mean_game_search_ms": mean_or_none(
            [sum(float(t.get("search_full_decision_wall_ms") or 0) for t in turns_by_game[g["index"]]) for g in games]
        ),
        "phase": phase,
        "last_bagless": {
            "games": len(bagless_last),
            "search_turns_at_bag_zero_distribution": dict(collections.Counter(n for _, _, n in bagless_last)),
            "pre_turn_score_margin_lead_tie_trail": {
                "lead": sum(x > 0 for x in pre_margin),
                "tie": sum(x == 0 for x in pre_margin),
                "trail": sum(x < 0 for x in pre_margin),
            },
            "median_pre_turn_margin": statistics.median(pre_margin) if pre_margin else None,
            "median_final_minus_pre_turn_margin": statistics.median(terminal_delta) if terminal_delta else None,
            "mean_final_minus_pre_turn_margin": mean_or_none(terminal_delta),
        },
        "exact_endgame": {
            "solves_total": sum(int(g.get("exact_endgame_solves") or 0) for g in games),
            "games_with_solve": sum((g.get("exact_endgame_solves") or 0) > 0 for g in games),
            "nodes_total": sum(int(g.get("exact_endgame_nodes") or 0) for g in games),
        },
    }


def main() -> None:
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8"))
    turns_by_game: dict[int, list[dict]] = collections.defaultdict(list)
    with TURNS_PATH.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row.get("agent_id") != "search":
                continue
            # Only public/action/timing aggregates are retained. Never inspect public_view,
            # rack strings, fingerprints, or any hidden tile assignment.
            fields = {
                k: row[k]
                for k in (
                    "game_index", "move_kind", "move_score", "move_words",
                    "bag_count_before", "scores_before", "search_full_decision_wall_ms",
                    "search_completed_simulations",
                )
                if k in row
            }
            turns_by_game[int(row["game_index"])].append(fields)

    games = panel["games_detail"]
    groups = {
        "all": games,
        "losses": [g for g in games if g["spread_a"] < 0],
        "losses_1_20": [g for g in games if -20 <= g["spread_a"] < 0],
        "losses_21_50": [g for g in games if -50 <= g["spread_a"] <= -21],
        "losses_over_50": [g for g in games if g["spread_a"] < -50],
        "wins": [g for g in games if g["spread_a"] > 0],
    }
    result = {
        "experiment": "M1427",
        "source_experiment": "M1372",
        "source_stage": "ANALYZED_AFTER_BLIND_AUDIT",
        "audit_integrity_errors": 0,
        "audit_strength_inference_permitted": False,
        "analysis_scope": "retrospective outcome-stratified public/action-only diagnostic; no strength inference",
        "input_sha256": {
            "panel": hashlib.sha256(PANEL_PATH.read_bytes()).hexdigest(),
            "turns": hashlib.sha256(TURNS_PATH.read_bytes()).hexdigest(),
        },
        "groups": {name: summarize(rows, turns_by_game) for name, rows in groups.items()},
    }
    out = EXP / "M1427_results.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["groups"], indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
