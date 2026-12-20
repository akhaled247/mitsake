"""M1213 leave-one-seed-cluster-out calibration diagnostic on M1099 traces."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from scrabble_engine.winprob_calibration import (
    CURRENT_SURFACE,
    ProbitSurface,
    cluster_metrics,
    fit_surface,
    paired_cluster_bootstrap,
)


ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "M1099_turn_progress.jsonl"
GAMES = EXP / "M1099_game_progress.jsonl"
PANEL = EXP / "M1099_panel_summary.json"
OUT = EXP / "M1213_m1099_winprob_crossfit_results.json"
BOOTSTRAPS = 10_000
BOOTSTRAP_SEED = 12_130_001


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSON at {path}:{line_number}: {exc}") from exc
    return rows


def _read_inputs() -> tuple[list[dict], list[dict], dict]:
    summary = json.loads(PANEL.read_text(encoding="utf-8"))
    checks = summary.get("checks", {})
    required_checks = (
        "20_complete_seat_swapped_clusters",
        "40_complete_games",
        "all_game_integrity_audits_pass",
        "all_paired_trace_digests_match",
        "all_views_public_and_trace_has_no_hidden_state",
    )
    if any(checks.get(name) is not True for name in required_checks):
        raise ValueError(f"M1099 integrity summary does not pass required checks: {checks}")

    game_rows = []
    for envelope in _jsonl(GAMES):
        if envelope.get("record_type") != "game_completed":
            continue
        row = envelope.get("row")
        if not isinstance(row, dict) or row.get("experiment_id") != "M1099":
            raise ValueError("M1099 completed-game row has invalid provenance")
        if row.get("truncated") is not False or row.get("forfeit") is not None:
            raise ValueError("M1099 contains a truncated or forfeited game")
        result = row.get("result")
        if result not in {"W", "D", "L"}:
            raise ValueError(f"invalid search-player game result: {result!r}")
        delta = int(row["score_search"]) - int(row["score_opponent"])
        if (result == "W" and delta <= 0) or (result == "L" and delta >= 0) or (
            result == "D" and delta != 0
        ):
            raise ValueError("M1099 result label disagrees with final search-player scores")
        game_rows.append({
            "seed": int(row["seed"]),
            "game_index": int(row["game_index"]),
            "label": {"W": 1.0, "D": 0.5, "L": 0.0}[result],
        })

    games: dict[tuple[int, int], dict] = {}
    for row in game_rows:
        key = (row["seed"], row["game_index"])
        if key in games:
            raise ValueError(f"duplicate completed game {key}")
        games[key] = row
    seeds = sorted({seed for seed, _ in games})
    if len(games) != 40 or len(seeds) != 20 or any(
        (seed, game_index) not in games for seed in seeds for game_index in (0, 1)
    ):
        raise ValueError("M1099 must have 40 games in 20 complete seat-swap clusters")

    training_rows = []
    per_game_state_counts = {key: 0 for key in games}
    selected_decisions = 0
    for row in _jsonl(TURNS):
        if row.get("event_type") != "completed_decision":
            continue
        if row.get("agent_id") != "search" or row.get("arm") != "champion":
            continue
        selected_decisions += 1
        key = (int(row["seed"]), int(row["game_index"]))
        if key not in games:
            raise ValueError(f"search decision has no completed-game row: {key}")
        view = row.get("public_view_before")
        if not isinstance(view, dict):
            raise ValueError("selected search decision lacks an actor-public pre-move view")
        player = int(view["player"])
        scores = view["scores"]
        if player not in (0, 1) or len(scores) != 2:
            raise ValueError("invalid actor or score pair in public pre-move view")
        margin = float(scores[player]) - float(scores[1 - player])
        if margin != float(row["spread_search_before"]):
            raise ValueError("public score margin disagrees with M1099 search trace")
        if player != int(row["search_seat"]):
            raise ValueError("public-view actor disagrees with search seat")
        if int(view["bag_count"]) != int(row["bag_count_before"]):
            raise ValueError("public bag count disagrees with M1099 search trace")
        unseen = int(view["bag_count"]) + int(view["opponent_rack_size"])
        if unseen <= 0:
            continue
        training_rows.append({
            "seed": key[0],
            "game_index": key[1],
            "margin": margin,
            "tiles_unseen": unseen,
            "label": games[key]["label"],
        })
        per_game_state_counts[key] += 1

    if selected_decisions != 486 or not training_rows or len(training_rows) > selected_decisions:
        raise ValueError(
            "M1099 eligible search-state count differs from frozen trace expectation: "
            f"selected={selected_decisions}, positive_unseen={len(training_rows)}"
        )
    if any(count == 0 for count in per_game_state_counts.values()):
        raise ValueError("each seat-swapped game must contribute at least one public state")

    audit = {
        "complete_game_count": len(games),
        "seed_cluster_count": len(seeds),
        "selected_search_decision_count": selected_decisions,
        "positive_unseen_state_count": len(training_rows),
        "per_game_state_counts": {
            f"{seed}:{game_index}": count
            for (seed, game_index), count in sorted(per_game_state_counts.items())
        },
    }
    return training_rows, game_rows, audit


def _score(rows: list[dict]) -> dict:
    clusters = sorted({int(row["seed"]) for row in rows})
    candidate_by_cluster: dict[int, tuple[float, float]] = {}
    baseline_by_cluster: dict[int, tuple[float, float]] = {}
    fold_models = []
    for held_out in clusters:
        train = [row for row in rows if int(row["seed"]) != held_out]
        test = [row for row in rows if int(row["seed"]) == held_out]
        model = fit_surface(train)
        candidate_metrics = cluster_metrics(test, model)
        baseline_metrics = cluster_metrics(test, CURRENT_SURFACE)
        candidate_by_cluster.update(candidate_metrics)
        baseline_by_cluster.update(baseline_metrics)
        fold_models.append({
            "held_out_seed": held_out,
            "tau": model.tau,
            "alpha": model.alpha,
            "beta": model.beta,
        })

    log_loss = paired_cluster_bootstrap(
        candidate_by_cluster, baseline_by_cluster, metric_index=0,
        resamples=BOOTSTRAPS, seed=BOOTSTRAP_SEED,
    )
    brier = paired_cluster_bootstrap(
        candidate_by_cluster, baseline_by_cluster, metric_index=1,
        resamples=BOOTSTRAPS, seed=BOOTSTRAP_SEED,
    )
    supported = log_loss["ci95"][1] < 0.0 and brier["ci95"][1] <= 0.005
    evidence_against = log_loss["ci95"][0] >= 0.0 or brier["ci95"][0] > 0.005
    status = "SUPPORTS_PREDICTIVE_CALIBRATION" if supported else (
        "EVIDENCE_AGAINST_CALIBRATION" if evidence_against else "INCONCLUSIVE")
    return {
        "status": status,
        "primary_log_loss_candidate_minus_fixed": log_loss,
        "brier_guard_candidate_minus_fixed": brier,
        "fold_models": fold_models,
        "crossfit": "leave one complete seat-swap seed cluster out; train on the other 19",
        "fixed_surface": {
            "tau": CURRENT_SURFACE.tau,
            "alpha": CURRENT_SURFACE.alpha,
            "beta": CURRENT_SURFACE.beta,
        },
        "bootstrap": {
            "replicates": BOOTSTRAPS,
            "generator": "PCG64",
            "seed": BOOTSTRAP_SEED,
        },
        "strength_inference": "none; retrospective predictive development diagnostic",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    rows, games, audit = _read_inputs()
    if args.validate_only:
        print(json.dumps({"experiment_id": "M1213", "status": "VALIDATED", **audit}, indent=2))
        return
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M1213 results: {OUT}")
    result = {
        "experiment_id": "M1213",
        "data_source": "M1099 actor-public search decisions and completed game labels",
        "integrity_audit": audit,
        "inputs_sha256": {
            TURNS.name: _sha256(TURNS),
            GAMES.name: _sha256(GAMES),
            PANEL.name: _sha256(PANEL),
            "winprob_calibration.py": _sha256(
                ROOT / "mitsake" / "scrabble_engine" / "winprob_calibration.py"),
        },
        **_score(rows),
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
