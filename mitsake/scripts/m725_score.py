"""One-shot M725 prequential action-prediction analysis; no tuning or replay looks."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ENGINE = ROOT / "mitsake"
MODEL = EXP / "M-704_selected_model_freeze.json"
MANIFEST = EXP / "M-725_collection_manifest.json"
OUTPUT = EXP / "M-725_analysis.json"
SUPPORT = EXP / "M-725_support_audit.json"
PROFILES = (("macondo-hasty", 20296718), ("macondo-simming", 20296738))
GAMES, BOOTSTRAPS, BOOT_SEED = 20, 10_000, 7250901


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import frozen scorer {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_model() -> dict:
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    body = dict(model); claimed = body.pop("model_freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if claimed != actual or model.get("status") != "FROZEN_BEFORE_CONFIRMATION_LABELS":
        raise RuntimeError("M725 frozen M704 model checksum/status failure")
    return model


def main() -> None:
    if OUTPUT.exists() or SUPPORT.exists():
        raise FileExistsError("refusing to repeat M725 outcome analysis")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or manifest.get("experiment") != "M725":
        raise RuntimeError("M725 collection manifest is incomplete")
    model = verify_model()
    m632 = load_module(ENGINE / "scripts" / "m632_score_phase_policy.py", "m725_frozen_m632_scorer")
    from scrabble_engine.m725_profile_posterior import score_game_rows

    extracted, integrity, artifact_hashes, support_counts = {}, {}, {}, {}
    for profile, base in PROFILES:
        record = next((item for item in manifest["profiles"] if item.get("profile") == profile), None)
        if not record or record.get("status") != "COMPLETE":
            raise RuntimeError(f"M725 cohort missing complete profile {profile}")
        turn_path = ROOT / record["normalized_turns"]["path"]
        if sha(turn_path) != record["normalized_turns"]["sha256"]:
            raise RuntimeError(f"M725 normalized public turns changed for {profile}")
        rows, audit = m632.extract_legal_action_rows(turn_path, list(range(base, base + GAMES)), GAMES)
        extracted[profile] = rows
        integrity[profile] = audit
        artifact_hashes[profile] = {"normalized_turns_sha256": sha(turn_path)}
        per_game_counts = []
        for game_id in range(GAMES):
            eligible = [row for row in rows if row["game_index"] == game_id
                        and int(row["turn_index"]) >= 4 and row["phase"] == "high_bag"
                        and int(row["legal_count"]) >= 12]
            per_game_counts.append(len(eligible))
        support_counts[profile] = per_game_counts

    support_pass = all(sum(count >= 8 for count in support_counts[p]) >= 15
                       and sum(support_counts[p]) >= 200 for p, _ in PROFILES)
    support_report = {
        "experiment": "M725", "status": "PASS_LABEL_BLIND_SUPPORT" if support_pass else "FAIL_SUPPORT_STOP",
        "profile_game_action_counts": support_counts,
        "games_with_at_least_8": {p: sum(n >= 8 for n in support_counts[p]) for p, _ in PROFILES},
        "profile_total_actions": {p: sum(support_counts[p]) for p, _ in PROFILES},
        "minimum_games_per_profile": 15, "minimum_actions_per_eligible_game": 8,
        "minimum_actions_per_profile": 200,
        "legal_action_likelihoods_computed": False,
        "integrity": integrity, "artifact_hashes": artifact_hashes,
        "collection_manifest_sha256": sha(MANIFEST),
    }
    support_report["support_audit_sha256"] = hashlib.sha256(
        json.dumps(support_report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    SUPPORT.write_text(json.dumps(support_report, indent=2) + "\n", encoding="utf-8")
    if not support_pass:
        print(json.dumps({"status": support_report["status"], "support_counts": support_counts}, indent=2))
        return

    from scrabble_engine.m725_profile_posterior import score_game_rows
    game_deltas: dict[str, list[float]] = {}
    game_action_counts: dict[str, list[int]] = {}
    model_temperatures = {}
    for profile, _base in PROFILES:
        rows = extracted[profile]
        model_profile = model["profile_models"][profile]["temperatures"]
        temps = [
            [model_profile["bag_count_before_ge_10"], model_profile["bag_count_before_lt_10"]],
            [model["profile_models"]["macondo-simming" if profile == "macondo-hasty" else "macondo-hasty"]["temperatures"]["bag_count_before_ge_10"],
             model["profile_models"]["macondo-simming" if profile == "macondo-hasty" else "macondo-hasty"]["temperatures"]["bag_count_before_lt_10"]],
        ]
        # The fixed profile order is always HASTY, SIMMING, independent of cohort arm.
        if profile == "macondo-simming":
            temps.reverse()
        per_game, counts = [], []
        for game_id in range(GAMES):
            game_rows = [row for row in rows if row["game_index"] == game_id]
            scored = score_game_rows(game_rows, temps)
            if scored["action_count"] < 8:
                continue
            delta = sum(a - b for a, b in zip(scored["prequential_logps"],
                                               scored["fixed_mixture_logps"])) / scored["action_count"]
            per_game.append(float(delta)); counts.append(int(scored["action_count"]))
        game_deltas[profile] = per_game; game_action_counts[profile] = counts
        model_temperatures[profile] = temps

    rng = random.Random(BOOT_SEED)
    boot = []
    for _ in range(BOOTSTRAPS):
        strata = [rng.choices(game_deltas[p], k=len(game_deltas[p])) for p, _ in PROFILES]
        boot.append(sum(sum(values) / len(values) for values in strata) / 2.0)
    boot.sort()
    lower, upper = boot[int(0.025 * BOOTSTRAPS)], boot[int(0.975 * BOOTSTRAPS) - 1]
    profile_means = {p: sum(game_deltas[p]) / len(game_deltas[p]) for p, _ in PROFILES}
    primary = sum(profile_means.values()) / 2.0
    if len(game_deltas[PROFILES[0][0]]) < 15 or len(game_deltas[PROFILES[1][0]]) < 15:
        status = "INCOMPLETE_SUPPORT"
    elif primary >= 0.05 and lower > 0 and min(profile_means.values()) >= -0.05:
        status = "ADVANCE_PREDICTIVE_MECHANISM"
    elif upper < 0:
        status = "EVIDENCE_AGAINST"
    else:
        status = "INCONCLUSIVE"
    result = {
        "experiment": "M725", "status": status,
        "primary_family": "Data/opponent characterization",
        "primary_mean_nats_per_action": primary, "stratified_game_bootstrap_ci95": [lower, upper],
        "profile_means": profile_means, "profile_game_deltas": game_deltas,
        "profile_action_counts": game_action_counts, "integrity": integrity,
        "model_temperatures_hasty_then_simming": model_temperatures,
        "model_freeze_sha256": model["model_freeze_sha256"],
        "artifact_hashes": artifact_hashes, "support_audit_sha256": support_report["support_audit_sha256"],
        "collection_manifest_sha256": sha(MANIFEST),
        "bootstrap_replicates": BOOTSTRAPS, "bootstrap_seed": BOOT_SEED,
        "rack_conditioned_profile_identification_no_strength_claim": True,
    }
    result["analysis_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "primary": primary,
                      "ci95": [lower, upper], "profile_means": profile_means}, indent=2))


if __name__ == "__main__":
    main()
