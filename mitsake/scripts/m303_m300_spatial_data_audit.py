"""Audit whether M-300 train/validation logs support spatial evaluator labels.

This intentionally never opens M-300 test traces or manifests. It does not fit
models or evaluate playing strength.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BATCHES = {
    "training": ["training-01", "training-02", "training-03", "training-04"],
    "validation": ["validation-01", "validation-02"],
}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def board_cells(board):
    if not isinstance(board, list) or len(board) != 15 or any(not isinstance(r, str) or len(r) != 15 for r in board):
        raise ValueError("unexpected board schema")
    return {(r, c): board[r][c] for r in range(15) for c in range(15)}


def main():
    rows_by_split = defaultdict(list)
    games_by_split = defaultdict(dict)
    batch_audits = []
    for split, batches in BATCHES.items():
        for batch in batches:
            manifest_path = VAULT / f"M-300_{batch}_manifest.json"
            manifest = read_json(manifest_path)
            trace_path = VAULT / "traces" / f"M-300_{batch}.jsonl"
            for game in manifest["games"]:
                games_by_split[split][(game["seed"], game["game_index"])] = game
            line_count = 0
            with trace_path.open(encoding="utf-8") as f:
                for line in f:
                    row = json.loads(line)
                    line_count += 1
                    rows_by_split[split].append(row)
            batch_audits.append({
                "split": split,
                "batch": batch,
                "manifest_games": len(manifest["games"]),
                "manifest_complete_games": sum(g["complete"] for g in manifest["games"]),
                "manifest_decision_rows": manifest["decision_rows"],
                "trace_rows": line_count,
                "trace_sha256": manifest["data_sha256"],
            })

    output = {
        "schema_version": 1,
        "experiment_id": "M-303-DATA-AUDIT",
        "scope": "M-300 training and validation only; test data was not opened",
        "model_fitting": False,
        "strength_evaluation": False,
        "batches": batch_audits,
        "splits": {},
    }
    for split, rows in rows_by_split.items():
        rows.sort(key=lambda x: (x["seed"], x["game_index"], x["search_seat"], x["turn_index"]))
        groups = defaultdict(list)
        for row in rows:
            groups[(row["seed"], row["game_index"], row["search_seat"])].append(row)

        bad_teacher = 0
        out_of_pool_teacher = 0
        bad_placement = 0
        placement_cells = 0
        nonplay_labels = 0
        next_turn_pairs = 0
        valid_opponent_added = 0
        opponent_added_cells = 0
        invalid_transitions = 0
        transition_types = defaultdict(int)
        for group in groups.values():
            for i, row in enumerate(group):
                action_id = row.get("teacher_action_id", "")
                if action_id.startswith("pass:"):
                    nonplay_labels += 1
                chosen = [c for c in row["candidates"] if c.get("teacher_chosen")]
                if not row.get("teacher_action_in_pool", False):
                    out_of_pool_teacher += 1
                    continue
                if len(chosen) != 1 or chosen[0]["candidate_id"] != row["teacher_action_id"]:
                    bad_teacher += 1
                    continue
                cand = chosen[0]
                places = cand.get("placements", [])
                if not places and not action_id.startswith("pass:"):
                    nonplay_labels += 1
                else:
                    base = board_cells(row["public_state"]["board"])
                    ok = True
                    for p in places:
                        cell = (p["row"], p["column"])
                        if cell not in base or base[cell] != ".":
                            ok = False
                            break
                        base[cell] = p["letter"].lower() if p.get("blank") else p["letter"]
                    if ok:
                        placement_cells += len(places)
                    else:
                        bad_placement += 1

                if i + 1 >= len(group):
                    continue
                nxt = group[i + 1]
                if not places or len(nxt["public_state"]["board"]) != 15:
                    continue
                next_turn_pairs += 1
                post = board_cells(row["public_state"]["board"])
                for p in places:
                    post[(p["row"], p["column"])] = p["letter"].lower() if p.get("blank") else p["letter"]
                after = board_cells(nxt["public_state"]["board"])
                added, removed, changed = [], [], []
                for cell, before in post.items():
                    now = after[cell]
                    if before == "." and now != ".":
                        added.append(cell)
                    elif before != "." and now == ".":
                        removed.append(cell)
                    elif before != "." and now != before:
                        changed.append(cell)
                if removed or changed:
                    invalid_transitions += 1
                    transition_types["nonmonotone_board"] += 1
                    continue
                valid_opponent_added += 1
                opponent_added_cells += len(added)
                transition_types["opponent_play_added_cells" if added else "opponent_pass_or_exchange"] += 1

        outcome_rows = 0
        outcome_missing = 0
        outcome_game_spreads = {}
        spread_sum = 0
        for row in rows:
            game = games_by_split[split].get((row["seed"], row["game_index"]))
            if not game or not game.get("complete"):
                outcome_missing += 1
                continue
            spread = game["score_search"] - game["score_macondo"]
            outcome_rows += 1
            outcome_game_spreads[(row["seed"], row["game_index"])] = spread
            spread_sum += spread

        output["splits"][split] = {
            "complete_games": sum(g.get("complete", False) for g in games_by_split[split].values()),
            "decision_rows": len(rows),
            "unique_game_groups": len(games_by_split[split]),
            "unique_search_seat_sequences": len(groups),
            "in_pool_teacher_action_alignment_failures": bad_teacher,
            "teacher_action_out_of_candidate_pool": out_of_pool_teacher,
            "nonplay_teacher_actions": nonplay_labels,
            "teacher_placement_cells_reconstructable": placement_cells,
            "teacher_placement_reconstruction_failures": bad_placement,
            "adjacent_same_seat_transition_pairs": next_turn_pairs,
            "valid_opponent_spatial_targets": valid_opponent_added,
            "opponent_added_cells": opponent_added_cells,
            "invalid_nonmonotone_transitions": invalid_transitions,
            "transition_types": dict(transition_types),
            "terminal_outcome_labeled_rows": outcome_rows,
            "outcome_missing_rows": outcome_missing,
            "decision_weighted_terminal_spread_mean": spread_sum / outcome_rows if outcome_rows else None,
            "terminal_spread_positive_games": sum(value > 0 for value in outcome_game_spreads.values()),
            "terminal_spread_labeled_games": len(outcome_game_spreads),
            "limitations": [
                "Small grouped corpus; validation has only eight game groups.",
                "Same-game rows share the same terminal outcome and are not independent samples.",
                "Outcome is against Macondo simming and is not an unbiased state value.",
                "Spatial opponent targets omit the intervening hidden rack and draw identities.",
            ],
        }

    dest = VAULT / "M-303_M300_spatial_target_data_audit.json"
    dest.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))
    print(f"Wrote {dest}")


if __name__ == "__main__":
    main()
