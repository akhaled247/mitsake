"""Whitelist-only integrity audit for M-417 training and validation data.

This program has no code path that opens M-417 test traces or manifests.
It performs no fitting, model selection, or strength evaluation.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = VAULT / "M-417_implementation_freeze.json"
COLLECTOR_SHA256 = "e7ea62d2b107400fb43f3574c2788a7c2a78ac5e683e510c4a4a12b61ee690a9"
COLLECTION_WALL_SECONDS = 18120.265  # final stdout from the registered --all run
EXPECTED = {
    "training": [
        (f"training-{i:02d}", list(range(20267165 + (i - 1) * 5, 20267170 + (i - 1) * 5)))
        for i in range(1, 13)
    ],
    "validation": [
        (f"validation-{i:02d}", list(range(20267225 + (i - 1) * 5, 20267230 + (i - 1) * 5)))
        for i in range(1, 4)
    ],
}
EXPECTED_TEACHER = {
    "engine": "rust",
    "search_candidate_pool": "equity_score_union",
    "search_candidates": 12,
    "search_cooperative_movegen_deadline": True,
    "search_decision_deadline_reserve_ms": 250.0,
    "search_depth2_objective": "spread",
    "search_exact_endgame": True,
    "search_exact_endgame_tile_threshold": 6,
    "search_opponent_rack_model": "uniform",
    "search_reply_eval": "max_score",
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 5750.0,
    "search_rollout_utility": "legacy",
    "search_total_decision_deadline_ms": 6000.0,
    "search_trials": 8,
}
ROW_KEYS = {
    "schema_version", "collection_id", "data_split", "batch_id", "seed", "game_index",
    "search_seat", "turn_index", "public_state", "candidates", "teacher_action_id",
    "teacher_action_in_pool", "teacher_config", "decision_elapsed_ms", "search_diagnostics",
}
FORBIDDEN_KEY = re.compile(
    r"(^|_)(opponent|opp|hidden|private|future|drawn|draw_tiles|bag_tiles|bag_contents|rack_tiles)(_|$)",
    re.IGNORECASE,
)
PUBLIC_KEY_ALLOWLIST = {"opponent_rack_size", "search_opponent_rack_model"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fail(message: str) -> None:
    raise ValueError(message)


def board_cells(board):
    if not isinstance(board, list) or len(board) != 15 or any(not isinstance(row, str) or len(row) != 15 for row in board):
        fail("unexpected 15x15 board encoding")
    return {(r, c): board[r][c] for r in range(15) for c in range(15)}


def forbidden_paths(value, prefix="$", found=None):
    if found is None:
        found = []
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}"
            if str(key).lower() not in PUBLIC_KEY_ALLOWLIST and FORBIDDEN_KEY.search(str(key)):
                found.append(path)
            forbidden_paths(child, path, found)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            forbidden_paths(child, f"{prefix}[{index}]", found)
    return found


def verify_source_provenance(freeze):
    checks = []
    for entry in [*freeze["files"], *freeze["runtime_inputs"]]:
        path = Path(entry["path"])
        if not path.is_absolute():
            path = ROOT / path
        data = path.read_bytes()
        digest = sha256_bytes(data)
        if digest != entry["sha256"] or len(data) != entry["bytes"]:
            fail(f"frozen source/runtime provenance mismatch: {entry['path']}")
        checks.append({"path": entry["path"], "sha256": digest, "bytes": len(data)})
    return checks


def apply_placements(board, placements, rack):
    available = Counter(rack)
    cells = board_cells(board)
    for placement in placements:
        r, c = placement["row"], placement["column"]
        if not (0 <= r < 15 and 0 <= c < 15) or cells[(r, c)] != ".":
            fail("teacher placement overwrites or exceeds the board")
        letter = placement["letter"]
        if placement.get("blank"):
            if available["?"] <= 0:
                fail("teacher blank placement has no blank in own rack")
            available["?"] -= 1
            cells[(r, c)] = letter.lower()
        else:
            if available[letter] <= 0:
                fail("teacher placement letter absent from own rack")
            available[letter] -= 1
            cells[(r, c)] = letter
    return cells


def audit_batch(split, batch_id, expected_seeds, frozen, rows_by_split, games_by_split):
    # These names are assembled solely from the explicit train/validation whitelist.
    manifest_path = VAULT / f"M-417_{batch_id}_manifest.json"
    trace_path = VAULT / "traces" / f"M-417_{batch_id}.jsonl"
    manifest = read_json(manifest_path)
    raw = trace_path.read_bytes()
    digest = sha256_bytes(raw)
    if digest != manifest.get("data_sha256"):
        fail(f"trace hash does not match collection manifest: {batch_id}")
    if manifest.get("collector_sha256") != COLLECTOR_SHA256:
        fail(f"collector hash mismatch: {batch_id}")
    if manifest.get("status") != "complete" or manifest.get("abort_reason") is not None:
        fail(f"batch incomplete or aborted: {batch_id}")
    if manifest.get("collection_id") != "M-417" or manifest.get("batch_id") != batch_id:
        fail(f"batch identity mismatch: {batch_id}")
    if manifest.get("split") != split or manifest.get("teacher_config") != EXPECTED_TEACHER:
        fail(f"split/teacher config mismatch: {batch_id}")
    if manifest.get("games_requested") != 5 or manifest.get("games_completed") != 5:
        fail(f"game count mismatch: {batch_id}")
    manifest_seeds = [game["seed"] for game in manifest["games"]]
    if manifest_seeds != expected_seeds or manifest.get("seeds") != expected_seeds:
        fail(f"seed list mismatch: {batch_id}")
    if any(not game.get("complete") or game.get("end_reason") == "turn_limit" for game in manifest["games"]):
        fail(f"incomplete game in batch: {batch_id}")
    for game in manifest["games"]:
        key = (game["seed"], game["game_index"])
        if key in games_by_split[split]:
            fail(f"duplicate game group: {key}")
        games_by_split[split][key] = game

    line_count = 0
    for line_number, line in enumerate(raw.splitlines(), 1):
        try:
            row = json.loads(line)
        except Exception as exc:
            fail(f"invalid JSON at {batch_id}:{line_number}: {exc}")
        line_count += 1
        if not isinstance(row, dict) or set(row) != ROW_KEYS:
            fail(f"row schema key mismatch at {batch_id}:{line_number}")
        if (row["collection_id"], row["data_split"], row["batch_id"]) != ("M-417", split, batch_id):
            fail(f"row provenance mismatch at {batch_id}:{line_number}")
        expected_game_index = expected_seeds.index(row["seed"]) if row["seed"] in expected_seeds else None
        if row["game_index"] != expected_game_index:
            fail(f"row outside registered seed/game group at {batch_id}:{line_number}")
        if row["schema_version"] != 1 or row["teacher_config"] != EXPECTED_TEACHER:
            fail(f"row schema/config mismatch at {batch_id}:{line_number}")
        if forbidden_paths(row):
            fail(f"private/future information field found at {batch_id}:{line_number}")
        state = row["public_state"]
        required_public = {
            "board", "bag_count", "consecutive_zeros", "endgame_mode", "lexicon",
            "opponent_rack_size", "own_rack", "player", "scores", "unseen_counts",
        }
        if set(state) != required_public:
            fail(f"public state schema mismatch at {batch_id}:{line_number}")
        if state["lexicon"] != "nwl23" or len(state["own_rack"]) != 7 and state["bag_count"] > 0:
            fail(f"public state value mismatch at {batch_id}:{line_number}")
        if not isinstance(row["candidates"], list):
            fail(f"candidate slate is not a list at {batch_id}:{line_number}")
        if row["teacher_action_in_pool"] and not row["candidates"]:
            fail(f"in-pool action has empty candidate slate at {batch_id}:{line_number}")
        ids = [candidate["candidate_id"] for candidate in row["candidates"]]
        if len(ids) != len(set(ids)):
            fail(f"duplicate candidate id at {batch_id}:{line_number}")
        chosen = [candidate for candidate in row["candidates"] if candidate.get("teacher_chosen")]
        action_id = row["teacher_action_id"]
        if row["teacher_action_in_pool"]:
            if len(chosen) != 1 or chosen[0]["candidate_id"] != action_id:
                fail(f"teacher action alignment failure at {batch_id}:{line_number}")
        elif chosen:
            fail(f"out-of-pool teacher action marked chosen at {batch_id}:{line_number}")
        if action_id.startswith("pass:") and row["teacher_action_in_pool"] and chosen[0].get("placements"):
            fail(f"pass action has placements at {batch_id}:{line_number}")
        if row["teacher_action_in_pool"]:
            selected = chosen[0]
            placements = selected.get("placements", [])
            if placements:
                apply_placements(state["board"], placements, state["own_rack"])
                split_counts[split]["teacher_placement_cells_reconstructable"] += len(placements)
            else:
                split_counts[split]["nonplacement_teacher_actions"] += 1
            split_counts[split]["in_pool_teacher_action_alignment"] += 1
        else:
            placements = []
            split_counts[split]["teacher_action_out_of_pool"] += 1
        diagnostics = row["search_diagnostics"]
        split_counts[split]["depth2_cap_hit_decisions"] += bool(diagnostics["depth2_cap_hit"])
        split_counts[split]["depth2_fallback_trials"] += diagnostics["depth2_trials_fallback_depth1"]
        split_counts[split]["decision_deadline_overrun_decisions"] += diagnostics["decision_deadline_overrun_ms"] > 0
        split_counts[split]["decision_rows"] += 1
        split_counts[split]["candidate_actions"] += len(row["candidates"])
        split_counts[split]["decision_latencies_ms"].append(row["decision_elapsed_ms"])
        if diagnostics["decision_deadline_overrun_ms"] > 0 or row["decision_elapsed_ms"] > 6000:
            split_counts[split]["latency_overrun_rows"].append({
                "batch_id": batch_id,
                "line_number": line_number,
                "seed": row["seed"],
                "game_index": row["game_index"],
                "search_seat": row["search_seat"],
                "turn_index": row["turn_index"],
                "decision_elapsed_ms": row["decision_elapsed_ms"],
                "reported_overrun_ms": diagnostics["decision_deadline_overrun_ms"],
                "depth2_cap_hit": diagnostics["depth2_cap_hit"],
                "depth2_fallback_trials": diagnostics["depth2_trials_fallback_depth1"],
                "depth2_trials_full": diagnostics["depth2_trials_full"],
                "candidate_count": len(row["candidates"]),
                "teacher_action_in_pool": row["teacher_action_in_pool"],
            })
        split_counts[split]["search_seat_sequences"].add((row["seed"], row["game_index"], row["search_seat"]))
        split_counts[split]["row_groups"].add((row["seed"], row["game_index"]))
        split_counts[split]["forbidden_field_paths"].extend(forbidden_paths(row))
        rows_by_split[split].append(row)

    if line_count != manifest.get("decision_rows"):
        fail(f"manifest/trace decision row count mismatch: {batch_id}")
    return {
        "split": split,
        "batch_id": batch_id,
        "games": len(manifest["games"]),
        "decision_rows": line_count,
        "elapsed_seconds": manifest["elapsed_seconds"],
        "trace_sha256": digest,
        "manifest_sha256": sha256_bytes(manifest_path.read_bytes()),
        "teacher_config": manifest["teacher_config"],
        "status": manifest["status"],
    }


def new_split_counts():
    return {
        "in_pool_teacher_action_alignment": 0,
        "teacher_action_out_of_pool": 0,
        "nonplacement_teacher_actions": 0,
        "teacher_placement_cells_reconstructable": 0,
        "depth2_cap_hit_decisions": 0,
        "depth2_fallback_trials": 0,
        "decision_deadline_overrun_decisions": 0,
        "decision_rows": 0,
        "candidate_actions": 0,
        "decision_latencies_ms": [],
        "latency_overrun_rows": [],
        "search_seat_sequences": set(),
        "row_groups": set(),
        "forbidden_field_paths": [],
    }


split_counts = defaultdict(new_split_counts)


def main():
    freeze = read_json(FREEZE)
    if freeze.get("status") != "FROZEN_BEFORE_COLLECTION" or freeze.get("experiment_id") != "M-417":
        fail("implementation freeze status/identity mismatch")
    collector = ROOT / "mitsake" / "scripts" / "m417_teacher_data_corpus.py"
    if sha256_bytes(collector.read_bytes()) != COLLECTOR_SHA256:
        fail("collector changed after freeze")

    rows_by_split = defaultdict(list)
    games_by_split = defaultdict(dict)
    batch_results = []
    split_group_sets = {}
    for split, batches in EXPECTED.items():
        for batch_id, seeds in batches:
            batch_results.append(audit_batch(split, batch_id, seeds, freeze, rows_by_split, games_by_split))
        expected_all = [seed for _, seeds in batches for seed in seeds]
        actual_all = sorted({seed for seed, _game_index in games_by_split[split]})
        if actual_all != expected_all:
            fail(f"{split} seed groups do not equal the registered block")
        split_group_sets[split] = set(games_by_split[split])
    if split_group_sets["training"] & split_group_sets["validation"]:
        fail("train/validation game group overlap")

    transition_counts = defaultdict(Counter)
    for split, rows in rows_by_split.items():
        groups = defaultdict(list)
        for row in rows:
            groups[(row["seed"], row["game_index"], row["search_seat"])].append(row)
        for group in groups.values():
            group.sort(key=lambda row: row["turn_index"])
            for current, nxt in zip(group, group[1:]):
                transition_counts[split]["adjacent_same_seat_transition_pairs"] += 1
                action = current["teacher_action_id"]
                if not current["teacher_action_in_pool"] or action.startswith("pass:"):
                    continue
                selected = next(c for c in current["candidates"] if c.get("teacher_chosen"))
                placements = selected.get("placements", [])
                if not placements:
                    continue
                post = apply_placements(current["public_state"]["board"], placements, current["public_state"]["own_rack"])
                after = board_cells(nxt["public_state"]["board"])
                added = sum(before == "." and after[cell] != "." for cell, before in post.items())
                removed_or_changed = any(before != "." and after[cell] != before for cell, before in post.items())
                if removed_or_changed:
                    transition_counts[split]["invalid_nonmonotone_transitions"] += 1
                    continue
                transition_counts[split]["valid_spatial_transitions"] += 1
                transition_counts[split]["opponent_added_cells"] += added
                transition_counts[split]["opponent_play_added_cells" if added else "opponent_pass_or_exchange"] += 1

    split_reports = {}
    for split in ("training", "validation"):
        counts = split_counts[split]
        latencies = sorted(counts["decision_latencies_ms"])
        def percentile(p):
            return latencies[min(len(latencies) - 1, int((len(latencies) - 1) * p))] if latencies else None
        split_reports[split] = {
            "games": len(games_by_split[split]),
            "rows": counts["decision_rows"],
            "candidate_actions": counts["candidate_actions"],
            "unique_search_seat_sequences": len(counts["search_seat_sequences"]),
            "in_pool_teacher_action_alignment": counts["in_pool_teacher_action_alignment"],
            "teacher_action_out_of_pool": counts["teacher_action_out_of_pool"],
            "nonplacement_teacher_actions": counts["nonplacement_teacher_actions"],
            "teacher_placement_cells_reconstructable": counts["teacher_placement_cells_reconstructable"],
            "depth2_cap_hit_decisions": counts["depth2_cap_hit_decisions"],
            "depth2_fallback_trials": counts["depth2_fallback_trials"],
            "decision_deadline_overrun_decisions": counts["decision_deadline_overrun_decisions"],
            "decision_latency_ms": {
                "p50": percentile(0.50), "p99": percentile(0.99), "max": max(latencies) if latencies else None,
            },
            "decisions_over_6000ms": len(counts["latency_overrun_rows"]),
            "latency_overrun_rows": counts["latency_overrun_rows"],
            "spatial_transitions": dict(transition_counts[split]),
            "recursive_private_future_field_paths": counts["forbidden_field_paths"],
        }

    source_checks = verify_source_provenance(freeze)
    result = {
        "schema_version": 1,
        "experiment_id": "M-417-DATA-AUDIT",
        "status": "PASS",
        "scope": "training and validation whitelist only",
        "test_paths_opened": False,
        "model_fitting": False,
        "strength_evaluation": False,
        "registered_games": 90,
        "collected_games_audited": sum(report["games"] for report in split_reports.values()),
        "collection_wall_seconds_from_final_stdout": COLLECTION_WALL_SECONDS,
        "whole_collection_cap_seconds": freeze["whole_run_cap_seconds"],
        "collection_within_cap": COLLECTION_WALL_SECONDS <= freeze["whole_run_cap_seconds"],
        "seed_group_disjointness": True,
        "source_runtime_provenance_checks": source_checks,
        "auditor_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "batches": batch_results,
        "splits": split_reports,
        "interpretation": "Corpus feasibility and public spatial-label integrity only; no learned-signal or playing-strength claim.",
    }
    if not result["collection_within_cap"]:
        fail("whole collection exceeded frozen 8-hour cap")
    dest = VAULT / "M-417_train_validation_audit.json"
    dest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    print(f"Wrote {dest}")


if __name__ == "__main__":
    main()
