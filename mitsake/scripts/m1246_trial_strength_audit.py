"""Independent integrity and cluster-bootstrap audit for M1246."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

BASE_SEED = 20302511
CLUSTERS = 100
GAMES = 2 * CLUSTERS
BOOTSTRAPS = 20_000
BOOTSTRAP_SEED = 124603001
DECISION_LIMIT_MS = 1_100.0
CLOCK_RECONCILIATION_TOLERANCE_MS = 0.5
NWL23_KLV2_SHA256 = "c9526d6e2e4bd7735e9542dc257a337064ee776048c81773625c4bbfb18cb02a"
OPPONENT_VERSION = (
    "MacondoZig-v1.0.8;exe-sha256=3bd4846d97021063702eb89135e17825afddbf712d29bd9d8c8f3943decf4b28;"
    "nwl23-kwg-sha256=3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba;"
    "SIU-0.3;go-auto;threads=1;movetime-ms=1000;hard-stop-ms=1000;stop-reserve-ms=20"
)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            records.append(value)
    return records


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _bootstrap(values: np.ndarray) -> list[float]:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = rng.integers(0, len(values), size=(BOOTSTRAPS, len(values)))
    means = values[draws].mean(axis=1)
    return [float(x) for x in np.quantile(means, [0.025, 0.975], method="linear")]


def audit_records(
    panel: dict[str, Any],
    progress: list[dict[str, Any]],
    turns: list[dict[str, Any]],
    *,
    expected_trials: int = 4,
    clock_tolerance_ms: float = CLOCK_RECONCILIATION_TOLERANCE_MS,
) -> dict[str, Any]:
    errors: list[str] = []
    expected_seeds = [BASE_SEED + i // 2 for i in range(GAMES)]
    starts = [r for r in progress if r.get("record_type") == "game_start"]
    completions = [r for r in progress if r.get("record_type") == "game_complete"]
    failures = [r for r in progress if r.get("record_type") == "game_error"]
    headers = [r for r in progress if r.get("record_type") == "panel_start"]
    schedules = [r for r in progress if r.get("record_type") == "panel_seed_schedule"]

    if len(headers) != 1 or headers[0].get("experiment_id") != "M1246":
        errors.append("missing or incorrect unique panel_start")
    elif headers[0].get("base_seed") != BASE_SEED or headers[0].get("games") != GAMES:
        errors.append("panel_start seed/game count mismatch")
    if len(schedules) != 1 or schedules[0].get("game_seeds") != expected_seeds:
        errors.append("durable seed schedule mismatch")
    if failures:
        errors.append(f"panel recorded {len(failures)} game_error event(s)")
    if len(starts) != GAMES or len(completions) != GAMES:
        errors.append(f"expected {GAMES} starts/completions; got {len(starts)}/{len(completions)}")
    if panel.get("experiment_id") != "M1246" or panel.get("scheduled_games") != GAMES:
        errors.append("panel summary experiment/game count mismatch")
    if panel.get("opponent_bot") != "macondo-zig-auto" or panel.get("macondo_oracle") != "siu":
        errors.append("panel summary opponent mismatch")
    if panel.get("opponent_version") != OPPONENT_VERSION:
        errors.append("panel summary opponent fingerprint mismatch")
    if panel.get("search_total_decision_deadline_ms") != 1000.0 or panel.get("siu_movetime_ms") != 1000:
        errors.append("per-decision clock mismatch")
    if (panel.get("siu_hard_wall_deadline_ms") != 1000.0
            or panel.get("siu_external_stop_reserve_ms") != 20.0
            or panel.get("siu_external_stop_grace_ms") != 100.0):
        errors.append("SIU external hard-stop metadata mismatch")
    if panel.get("search_workers") != 1 or panel.get("siu_threads") != 1:
        errors.append("worker-count mismatch")
    if panel.get("search_cooperative_movegen_deadline") is not True:
        errors.append("cooperative SearchAgent deadline enforcement missing")
    if panel.get("seat_swap_pairs") is not True or panel.get("preserve_agent_racks") is not True:
        errors.append("seat-swap/rack-preservation metadata missing")
    if panel.get("turn_telemetry_includes_search_rack") is not False or panel.get("turn_telemetry_includes_macondo_rack") is not False:
        errors.append("turn telemetry includes a hidden rack")
    if (panel.get("candidates") != 6 or panel.get("trials") != expected_trials
            or panel.get("search_rollout_depth") != 1
            or panel.get("search_rollout_utility") != "legacy"
            or panel.get("search_reply_eval") != "max_score"
            or str(panel.get("lexicon", "")).upper() != "NWL23"):
        errors.append("champion policy or lexicon mismatch")
    if panel.get("search_nwl23_klv2_loaded") is not True:
        errors.append("NWL23 KLV2 leave table was not confirmed loaded in native search")
    if panel.get("search_nwl23_klv2_sha256") != NWL23_KLV2_SHA256:
        errors.append("NWL23 KLV2 leave table hash mismatch")

    starts_by_index: dict[int, dict[str, Any]] = {}
    for record in starts:
        index = record.get("game_index")
        if not isinstance(index, int) or index in starts_by_index or not 0 <= index < GAMES:
            errors.append(f"invalid/duplicate game_start index {index!r}")
            continue
        starts_by_index[index] = record
        if record.get("seed") != expected_seeds[index]:
            errors.append(f"game_start seed mismatch at index {index}")
    if list(starts_by_index) != list(range(GAMES)):
        errors.append("game_start order/coverage mismatch")

    rows: dict[int, dict[str, Any]] = {}
    for record in completions:
        index = record.get("game_index")
        row = record.get("row")
        if not isinstance(index, int) or not isinstance(row, dict) or index in rows or not 0 <= index < GAMES:
            errors.append(f"invalid/duplicate game_complete row at index {index!r}")
            continue
        rows[index] = row
        if record.get("seed") != expected_seeds[index] or row.get("seed") != expected_seeds[index]:
            errors.append(f"game_complete seed mismatch at index {index}")
        if index not in starts_by_index or starts_by_index[index].get("seed") != expected_seeds[index]:
            errors.append(f"game_complete lacks matching start at index {index}")
        expected_seat = index % 2
        if row.get("search_seat") != expected_seat:
            errors.append(f"seat assignment mismatch at index {index}")
        if row.get("truncated") is not False or row.get("end_reason") == "turn_limit":
            errors.append(f"incomplete/truncated game at index {index}")
        if not isinstance(row.get("score_search"), int) or not isinstance(row.get("score_opponent"), int):
            errors.append(f"missing score at index {index}")
        for key in (
            "mitsake_end_to_end_decision_wall_ms_by_decision",
            "macondo_end_to_end_decision_wall_ms_by_decision",
        ):
            vals = row.get(key)
            if not isinstance(vals, list) or not vals or any(not isinstance(x, (int, float)) or not np.isfinite(x) or x < 0 for x in vals):
                errors.append(f"missing/invalid {key} at index {index}")
            elif max(vals) > DECISION_LIMIT_MS:
                errors.append(f"decision clock limit exceeded at index {index}: {max(vals):.3f} ms")
        for side in ("mitsake", "macondo"):
            values = row.get(f"{side}_end_to_end_decision_wall_ms_by_decision")
            total = row.get(f"{side}_end_to_end_decision_wall_ms_total")
            if isinstance(values, list) and (
                not isinstance(total, (int, float))
                or not np.isfinite(total)
                or total < 0
                or abs(sum(values) - total) > 0.01
            ):
                errors.append(f"{side} clock sum mismatch at index {index}")

    detail = panel.get("games_detail")
    if not isinstance(detail, list) or len(detail) != GAMES:
        errors.append("panel summary lacks all games_detail rows")
        detail_by_index: dict[int, dict[str, Any]] = {}
    else:
        detail_by_index = {}
        for item in detail:
            index = item.get("index")
            if not isinstance(index, int) or index in detail_by_index or not 0 <= index < GAMES:
                errors.append(f"invalid/duplicate summary game index {index!r}")
                continue
            detail_by_index[index] = item
            row = rows.get(index)
            if row is None:
                errors.append(f"summary has no durable game row at index {index}")
                continue
            if item.get("seed") != expected_seeds[index] or item.get("score_a") != row.get("score_search") or item.get("score_b") != row.get("score_opponent"):
                errors.append(f"summary score/seed mismatch at index {index}")
            score_search = row.get("score_search")
            score_opponent = row.get("score_opponent")
            if isinstance(score_search, int) and isinstance(score_opponent, int):
                expected_outcome = 1.0 if score_search > score_opponent else 0.5 if score_search == score_opponent else 0.0
                if item.get("outcome_a") != expected_outcome:
                    errors.append(f"summary outcome mismatch at index {index}")

    turns_by_game: dict[int, list[dict[str, Any]]] = {}
    for event in turns:
        index = event.get("game_index")
        if not isinstance(index, int) or index not in rows:
            errors.append(f"turn references unknown game index {index!r}")
            continue
        if event.get("event_type") != "completed_decision":
            errors.append(f"noncompleted turn event in complete game {index}")
            continue
        if event.get("seed") != expected_seeds[index]:
            errors.append(f"turn seed mismatch at game index {index}")
        if event.get("agent_id") not in ("search", "macondo-zig-auto"):
            errors.append(f"unknown acting engine at game index {index}")
        elapsed = event.get("decision_elapsed_ms")
        if not isinstance(elapsed, (int, float)) or not np.isfinite(elapsed) or elapsed < 0:
            errors.append(f"missing/invalid turn clock at game index {index}")
        elif elapsed > DECISION_LIMIT_MS:
            errors.append(f"turn clock limit exceeded at game index {index}: {elapsed:.3f} ms")
        turns_by_game.setdefault(index, []).append(event)

    rack_keys = (
        "initial_search_rack_fingerprint",
        "initial_opponent_rack_fingerprint",
        "initial_remaining_bag_fingerprint",
    )
    pair_fingerprints: list[tuple[str, ...]] = []
    for index in range(GAMES):
        game_turns = turns_by_game.get(index, [])
        if not game_turns:
            errors.append(f"no turn telemetry for game {index}")
            continue
        if [e.get("turn_index") for e in game_turns] != list(range(len(game_turns))):
            errors.append(f"turn order/coverage mismatch in game {index}")
        for event in game_turns:
            if event.get("search_seat") != index % 2:
                errors.append(f"turn seat mismatch at game index {index}")
            if event.get("player") not in (0, 1) or event.get("agent_id") != ("search" if event.get("player") == index % 2 else "macondo-zig-auto"):
                errors.append(f"turn actor/seat mismatch at game index {index}")
            if event.get("agent_id") == "macondo-zig-auto":
                provenance = event.get("decision_provenance")
                if (not isinstance(provenance, dict)
                        or not isinstance(provenance.get("siu_external_stop_requested"), bool)
                        or provenance.get("siu_external_stop_deadline_ms") != 1000.0
                        or provenance.get("siu_external_stop_reserve_ms") != 20.0):
                    errors.append(f"missing/invalid SIU stop provenance at game {index}")
        if len({e.get("turn_index") for e in game_turns}) != len(game_turns):
            errors.append(f"duplicate turn index in game {index}")
        if game_turns[0].get("scores_before") != [0, 0]:
            errors.append(f"game {index} did not start at zero scores")
        if game_turns[0].get("board_before") != ["." * 15] * 15:
            errors.append(f"game {index} did not start with an empty board")
        for turn_no, event in enumerate(game_turns):
            before = event.get("board_before")
            after = event.get("board_after")
            scores_before = event.get("scores_before")
            scores_after = event.get("scores_after")
            if (not isinstance(before, list) or len(before) != 15
                    or any(not isinstance(line, str) or len(line) != 15 for line in before)
                    or not isinstance(after, list) or len(after) != 15
                    or any(not isinstance(line, str) or len(line) != 15 for line in after)):
                errors.append(f"invalid board snapshot at game {index}, turn {turn_no}")
                continue
            if not isinstance(scores_before, list) or len(scores_before) != 2 or not isinstance(scores_after, list) or len(scores_after) != 2:
                errors.append(f"invalid scores at game {index}, turn {turn_no}")
                continue
            if turn_no and (before != game_turns[turn_no - 1].get("board_after")
                            or scores_before != game_turns[turn_no - 1].get("scores_after")):
                errors.append(f"board/score discontinuity at game {index}, turn {turn_no}")
            if event.get("player") != turn_no % 2:
                errors.append(f"turn alternation mismatch at game {index}, turn {turn_no}")
            if event.get("game_over") != (turn_no == len(game_turns) - 1):
                errors.append(f"terminal-turn marker mismatch at game {index}, turn {turn_no}")
        last = game_turns[-1]
        last_scores = last.get("scores_after")
        row = rows.get(index)
        if row is not None and isinstance(last_scores, list) and len(last_scores) == 2:
            seat = index % 2
            if last_scores[seat] != row.get("score_search") or last_scores[1 - seat] != row.get("score_opponent"):
                errors.append(f"final turn scores do not match game row at index {index}")
            if last.get("end_reason") != row.get("end_reason"):
                errors.append(f"final turn reason does not match game row at index {index}")
        fingerprints = tuple(str(game_turns[0].get(key, "")) for key in rack_keys)
        if any(not value for value in fingerprints):
            errors.append(f"rack-preservation fingerprint missing at game {index}")
        if any(tuple(str(e.get(key, "")) for key in rack_keys) != fingerprints for e in game_turns):
            errors.append(f"rack fingerprints changed within game {index}")
        if index % 2 == 0:
            pair_fingerprints.append(fingerprints)
        elif index // 2 < len(pair_fingerprints) and pair_fingerprints[index // 2] != fingerprints:
            errors.append(f"seat-swapped initial racks/bag mismatch for seed {expected_seeds[index]}")

        row = rows.get(index)
        if row is None:
            continue
        for agent, key in (("search", "mitsake"), ("macondo-zig-auto", "macondo")):
            observed = [float(e["decision_elapsed_ms"]) for e in game_turns if e.get("agent_id") == agent and isinstance(e.get("decision_elapsed_ms"), (int, float))]
            recorded = row.get(f"{key}_end_to_end_decision_wall_ms_by_decision")
            if observed != recorded:
                # Runner stores unrounded wall times; telemetry rounds each to 0.001 ms.
                tolerance = clock_tolerance_ms + 1e-8
                if not isinstance(recorded, list) or len(observed) != len(recorded) or any(abs(a - b) > tolerance for a, b in zip(observed, recorded)):
                    errors.append(f"turn/game clock telemetry mismatch for {agent} at game {index}")

    audit: dict[str, Any] = {
        "experiment": "M1246",
        "stage": "integrity_failed" if errors else "integrity_pass",
        "games_expected": GAMES,
        "games_completed": len(rows),
        "clusters_expected": CLUSTERS,
        "turn_events": len(turns),
        "decision_limit_ms": DECISION_LIMIT_MS,
        "integrity_errors": errors,
        "strength_inference_permitted": False,
    }
    if errors:
        return audit

    points = np.asarray([
        1.0 if rows[i]["score_search"] > rows[i]["score_opponent"] else
        0.5 if rows[i]["score_search"] == rows[i]["score_opponent"] else 0.0
        for i in range(GAMES)
    ]).reshape(CLUSTERS, 2).mean(axis=1)
    spreads = np.asarray([
        rows[i]["score_search"] - rows[i]["score_opponent"] for i in range(GAMES)
    ]).reshape(CLUSTERS, 2).mean(axis=1)
    search_totals = np.asarray([rows[i]["mitsake_end_to_end_decision_wall_ms_total"] for i in range(GAMES)], dtype=float)
    macondo_totals = np.asarray([rows[i]["macondo_end_to_end_decision_wall_ms_total"] for i in range(GAMES)], dtype=float)
    audit.update({
        "stage": "integrity_pass_strength_summary_complete",
        "strength_inference_permitted": True,
        "wins": int(sum(rows[i]["score_search"] > rows[i]["score_opponent"] for i in range(GAMES))),
        "draws": int(sum(rows[i]["score_search"] == rows[i]["score_opponent"] for i in range(GAMES))),
        "losses": int(sum(rows[i]["score_search"] < rows[i]["score_opponent"] for i in range(GAMES))),
        "match_point_rate": float(points.mean()),
        "match_point_rate_cluster_bootstrap_95ci": _bootstrap(points),
        "mean_spread": float(spreads.mean()),
        "mean_spread_cluster_bootstrap_95ci": _bootstrap(spreads),
        "cluster_match_points": [float(x) for x in points],
        "cluster_mean_spreads": [float(x) for x in spreads],
        "game_total_decision_wall_ms": {
            "mitsake_mean": float(search_totals.mean()),
            "mitsake_median": float(np.median(search_totals)),
            "mitsake_p95": float(np.quantile(search_totals, 0.95)),
            "macondo_mean": float(macondo_totals.mean()),
            "macondo_median": float(np.median(macondo_totals)),
            "macondo_p95": float(np.quantile(macondo_totals, 0.95)),
            "mean_ratio_mitsake_over_macondo": float(search_totals.mean() / macondo_totals.mean()) if macondo_totals.mean() else None,
        },
        "superiority_gate_lower_95ci_gt_0_5": bool(_bootstrap(points)[0] > 0.5),
    })
    return audit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--progress", type=Path, required=True)
    parser.add_argument("--turns", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--expected-trials", type=int, choices=(4, 24), required=True)
    parser.add_argument("--clock-tolerance-ms", type=float, default=CLOCK_RECONCILIATION_TOLERANCE_MS)
    args = parser.parse_args(argv)
    panel = json.loads(args.panel.read_text(encoding="utf-8-sig"))
    audit = audit_records(
        panel, _read_jsonl(args.progress), _read_jsonl(args.turns),
        expected_trials=args.expected_trials,
        clock_tolerance_ms=args.clock_tolerance_ms,
    )
    audit["inputs"] = {
        "panel_sha256": _sha(args.panel),
        "progress_sha256": _sha(args.progress),
        "turns_sha256": _sha(args.turns),
        "paths": [str(p.resolve()) for p in (args.panel, args.progress, args.turns)],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in audit.items() if k not in ("cluster_match_points", "cluster_mean_spreads")}, indent=2))
    return 0 if audit["stage"] == "integrity_pass_strength_summary_complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
