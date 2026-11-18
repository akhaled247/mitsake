"""One-shot held-out scoring for the frozen M632 phase model across profiles."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ENGINE))

PROFILES = (("macondo-hasty", 20296418), ("macondo-simming", 20296438))
TEMPERATURES = {"bag_count_before_ge_10": 6, "bag_count_before_lt_10": 4}
PHASE_BOUNDARY = 10
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 69620261117
OUTPUT = EXP / "M-696_cross_profile_analysis.json"
SCORING_FREEZE = EXP / "M-696_corrected_scoring_freeze_retry1.json"
M632_SCORER = ENGINE / "scripts" / "m632_score_phase_policy.py"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_m632_scorer():
    spec = importlib.util.spec_from_file_location("m632_score_frozen", M632_SCORER)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen M632 scoring functions")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def profile_inputs(profile: str, base: int) -> tuple[Path, Path]:
    stem = f"M-696_{profile}_{base}_20games"
    return (
        EXP / "bench-external" / f"{stem}.json",
        EXP / "bench-external" / f"{stem}_turns.jsonl",
    )


def normalize_turns(source: Path, destination: Path, expected_profile: str) -> None:
    with source.open("r", encoding="utf-8") as src, destination.open("w", encoding="utf-8") as dst:
        for line_number, line in enumerate(src, 1):
            row = json.loads(line)
            actor = row.get("agent_id")
            if actor == expected_profile:
                row["agent_id"] = "macondo-simming"  # M632 parser's generic opponent-action selector.
            elif actor != "search":
                raise AssertionError(("unexpected actor", expected_profile, actor, line_number))
            dst.write(json.dumps(row, separators=(",", ":")) + "\n")


def validate_panel_identity(panel: dict, profile: str) -> None:
    # EX043's serialized report uses `lexicon` (lowercase) after result merging;
    # accept its pre-merge `lexicon_label` spelling as well.
    lexicon = panel.get("lexicon_label", panel.get("lexicon", ""))
    if (panel.get("opponent_bot") != profile
            or panel.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot"
            or str(lexicon).lower() != "nwl23"
            or panel.get("truncated_games", 0) != 0
            or not panel.get("turn_telemetry_includes_macondo_rack")
            or panel.get("turn_telemetry_includes_search_rack")):
        raise AssertionError(("panel identity/telemetry mismatch", profile))


def validate_m632_model_record(record: dict) -> None:
    # Confirmation output calls this frozen map `frozen_temperatures`; older
    # development outputs use `selected_temperatures`.
    recorded = record.get("selected_temperatures", record.get("frozen_temperatures"))
    if recorded != TEMPERATURES:
        raise SystemExit("M632 confirmation map differs from preregistered T6/T4")


def bootstrap_profile_mean(profile_games: dict[str, list[float]]) -> tuple[float, float]:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    profile_names = sorted(profile_games)
    samples = np.empty(BOOTSTRAP_REPS, dtype=float)
    for index in range(BOOTSTRAP_REPS):
        means = []
        for profile in profile_names:
            values = np.asarray(profile_games[profile], dtype=float)
            draws = rng.choice(values, size=len(values), replace=True)
            means.append(float(np.mean(draws)))
        samples[index] = float(np.mean(means))
    lo, hi = np.quantile(samples, [0.025, 0.975])
    return float(lo), float(hi)


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit("refusing to overwrite the write-once M696 analysis")
    started = time.perf_counter()
    scoring_freeze_path = SCORING_FREEZE
    if not scoring_freeze_path.is_file():
        raise SystemExit("corrected post-collection scoring freeze is missing")
    scoring_freeze = json.loads(scoring_freeze_path.read_text(encoding="utf-8"))
    manifest_path = EXP / "M-696_collection_manifest.json"
    if (scoring_freeze.get("status") != "FROZEN_POST_COLLECTION_PRE_SCORE_PROTOCOL_DEVIATION"
            or scoring_freeze.get("scorer_sha256") != digest(Path(__file__))
            or scoring_freeze.get("collection_manifest_sha256") != digest(manifest_path)
            or scoring_freeze.get("m632_scorer_sha256") != digest(M632_SCORER)
            or OUTPUT.exists()):
        # The first correction freeze is retained as an audit artifact; the
        # final retry1 freeze below is the active gate for this one-shot score.
        if (scoring_freeze.get("status") != "FROZEN_POST_COLLECTION_PRE_SCORE_PROTOCOL_DEVIATION_RETRY1"
                or scoring_freeze.get("scorer_sha256") != digest(Path(__file__))
                or scoring_freeze.get("collection_manifest_sha256") != digest(manifest_path)
                or scoring_freeze.get("m632_scorer_sha256") != digest(M632_SCORER)
                or scoring_freeze.get("integrity_audit_sha256") != digest(EXP / "M-696_pre_score_integrity_audit.json")
                or OUTPUT.exists()):
            raise SystemExit("corrected scorer or collected inputs differ from final scoring freeze")
    scorer = load_m632_scorer()
    m632_map = json.loads((EXP / "M-632_confirmation_analysis.json").read_text(encoding="utf-8"))
    validate_m632_model_record(m632_map)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE":
        raise SystemExit("M696 collection manifest is incomplete")
    all_profile: dict[str, dict] = {}
    profile_game_deltas: dict[str, list[float]] = {}
    profile_phase: dict[str, dict] = {}
    integrity_all: dict[str, dict] = {}
    for profile, base in PROFILES:
        panel_path, turns_path = profile_inputs(profile, base)
        profile_manifest = next((row for row in manifest["profiles"] if row["opponent"] == profile), None)
        if profile_manifest is None or profile_manifest.get("status") != "COMPLETE":
            raise AssertionError(("profile manifest incomplete", profile))
        for key, path in (("panel", panel_path), ("turns", turns_path)):
            frozen = profile_manifest[key]
            if frozen["sha256"] != digest(path) or frozen["bytes"] != path.stat().st_size:
                raise AssertionError(("manifest artifact mismatch", profile, key))
        panel = json.loads(panel_path.read_text(encoding="utf-8"))
        validate_panel_identity(panel, profile)
        game_details = panel.get("games_detail", [])
        expected_seeds = list(range(base, base + 20))
        if (len(game_details) != 20
                or [int(game["seed"]) for game in game_details] != expected_seeds
                or any(game.get("truncated") or not game.get("end_reason") for game in game_details)):
            raise AssertionError(("game coverage/terminal mismatch", profile))
        normalized = EXP / "bench-external" / f"M-696_{profile}_{base}_normalized_turns.jsonl"
        normalize_turns(turns_path, normalized, profile)
        rows, integrity = scorer.extract_legal_action_rows(normalized, expected_seeds, 20)
        if integrity["rack_leaks"] != 0 or integrity["legal_plays_replayed"] < 200:
            raise AssertionError(("rack leak or inadequate action coverage", profile, integrity))
        base_log = scorer.baseline_logp(rows)
        treatment_log = scorer.candidate_logp(rows, 6, 4)
        game_ids = sorted(set(base_log) & set(treatment_log))
        game_deltas = [
            float(np.mean(treatment_log[game_id]) - np.mean(base_log[game_id]))
            for game_id in game_ids
        ]
        phase_coverage = scorer.phase_stats(rows)
        if (len(game_ids) < 15 or len(rows) < 200
                or any(phase_coverage[name]["plays"] < 50 for name in ("high_bag", "low_bag"))):
            coverage_pass = False
        else:
            coverage_pass = True
        profile_game_deltas[profile] = game_deltas
        profile_phase[profile] = phase_coverage
        integrity_all[profile] = integrity
        all_profile[profile] = {
            "games": len(game_ids),
            "eligible_plays": len(rows),
            "mean_equal_game_loglikelihood_gain_nats_per_play": float(np.mean(game_deltas)) if game_deltas else None,
            "game_deltas": game_deltas,
            "phase_coverage": phase_coverage,
            "coverage_pass": coverage_pass,
            "panel_sha256": digest(panel_path),
            "turns_sha256": digest(turns_path),
            "normalized_turns_sha256": digest(normalized),
            "normalized_turns_path": str(normalized.relative_to(ROOT)),
        }
    all_gates = all(row["coverage_pass"] for row in all_profile.values())
    profile_means = [float(all_profile[name]["mean_equal_game_loglikelihood_gain_nats_per_play"])
                     for name, _ in PROFILES]
    overall_mean = float(np.mean(profile_means))
    ci = bootstrap_profile_mean(profile_game_deltas)
    both_positive = all(value > 0.0 for value in profile_means)
    if all_gates and overall_mean >= 0.02 and ci[0] > 0 and both_positive:
        status = "PASS_CROSS_PROFILE_PREDICTIVE_TRANSFER"
    elif all_gates and ci[1] < 0:
        status = "EVIDENCE_AGAINST_OVERALL_TRANSFER"
    else:
        status = "INCONCLUSIVE_OR_INFEASIBLE"
    result = {
        "experiment_id": "M-696",
        "status": status,
        "evidence_class": "protocol_deviation_predictive_study_not_fully_preregistration_confirmatory",
        "interpretation": "predictive action likelihood only; no strength or production inference",
        "phase_model": TEMPERATURES,
        "phase_boundary": PHASE_BOUNDARY,
        "primary_equal_profile_mean_gain_nats_per_play": overall_mean,
        "stratified_game_cluster_bootstrap_95_ci": ci,
        "both_profile_means_positive": both_positive,
        "profile_results": all_profile,
        "integrity": integrity_all,
        "bootstrap_replicates": BOOTSTRAP_REPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "collection_manifest_sha256": digest(manifest_path),
        "corrected_scoring_freeze_sha256": digest(scoring_freeze_path),
        "m632_confirmation_analysis_sha256": digest(EXP / "M-632_confirmation_analysis.json"),
        "m632_scorer_sha256": digest(M632_SCORER),
        "elapsed_seconds": time.perf_counter() - started,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key not in ("profile_results", "integrity")}, indent=2))
    return 0 if status == "PASS_CROSS_PROFILE_PREDICTIVE_TRANSFER" else 1


if __name__ == "__main__":
    raise SystemExit(main())
