"""Score one frozen M739 source stage with leak-checked game cross-fitting."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ENGINE))

from scrabble_engine.m739_offline import crossfit_stage, extract_legal_choice_rows  # noqa: E402

SEEDS = {
    "development": {"macondo-hasty": 20297000, "macondo-simming": 20297020},
    "confirmation": {"macondo-hasty": 20297040, "macondo-simming": 20297060},
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=tuple(SEEDS))
    args = parser.parse_args()
    stage = args.stage
    started = time.perf_counter()
    freeze_path = EXP / "M-739_implementation_freeze_v02.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M739 implementation freeze is inactive")
    for rel, expected in freeze["source_sha256"].items():
        if sha(ROOT / rel) != expected:
            raise SystemExit(f"frozen source changed: {rel}")
    summary_path = EXP / f"M-739_{stage}_collection_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary.get("status") != "COMPLETE":
        raise SystemExit("source collection stage is incomplete")
    if stage == "confirmation":
        dev = EXP / "M-739_development_analysis.json"
        if not dev.is_file() or json.loads(dev.read_text(encoding="utf-8")).get("status") != "PASS_ADVANCE_TO_CONFIRMATION":
            raise SystemExit("confirmation scoring is sealed until development passes")
    output_path = EXP / f"M-739_{stage}_analysis.json"
    if output_path.exists():
        raise SystemExit("scoring output already exists; no rescoring")

    profile_rows = {}
    integrity = {}
    input_hashes = {}
    for profile, base in SEEDS[stage].items():
        prefix = f"M-739_{stage}_{profile}_{base}_20games"
        panel = EXP / "bench-external" / f"{prefix}.json"
        turns = EXP / "bench-external" / f"{prefix}_turns.jsonl"
        record = next((item for item in summary["profiles"] if item["profile"] == profile), None)
        if not record or record.get("status") != "COMPLETE":
            raise AssertionError(("profile collection incomplete", profile))
        for key, path in (("panel", panel), ("turns", turns)):
            artifact = record["artifacts"][key]
            if artifact["sha256"] != sha(path) or artifact["bytes"] != path.stat().st_size:
                raise AssertionError(("source artifact digest mismatch", profile, key))
        panel_data = json.loads(panel.read_text(encoding="utf-8"))
        lexicon = str(panel_data.get("lexicon_label", panel_data.get("lexicon", ""))).lower()
        if (panel_data.get("opponent_bot") != profile
                or panel_data.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot"
                or lexicon != "nwl23"
                or not panel_data.get("turn_telemetry_includes_macondo_rack")
                or panel_data.get("turn_telemetry_includes_search_rack")):
            raise AssertionError(("profile/lexicon/rack telemetry identity", profile))
        games = panel_data.get("games_detail", [])
        expected_seeds = list(range(base, base + 20))
        if (len(games) != 20 or [int(game["seed"]) for game in games] != expected_seeds
                or any(game.get("truncated") or not game.get("end_reason") for game in games)):
            raise AssertionError(("panel seed/terminal coverage", profile))
        rows, integrity[profile] = extract_legal_choice_rows(
            turns, panel, expected_seeds, 20, actor_profile=profile,
        )
        if integrity[profile]["search_rack_leaks"] != 0:
            raise AssertionError(("search-seat rack leak", profile))
        profile_rows[profile] = rows
        input_hashes[profile] = {"panel": sha(panel), "turns": sha(turns)}

    analysis = crossfit_stage(profile_rows)
    coverage = {
        profile: {
            "games": analysis["eligible_games"][profile],
            "plays": analysis["eligible_plays"][profile],
        }
        for profile in SEEDS[stage]
    }
    sufficient = all(v["games"] >= 15 and v["plays"] >= 200 for v in coverage.values())
    if stage == "development":
        advances = (
            sufficient
            and analysis["equal_profile_mean_gain_nats_per_play"] >= 0.02
            and all(value > -0.02 for value in analysis["profile_mean_gain"].values())
        )
        status = "PASS_ADVANCE_TO_CONFIRMATION" if advances else "FAIL_DO_NOT_COLLECT_CONFIRMATION"
    else:
        supported = (
            sufficient
            and analysis["equal_profile_95_ci"][0] > 0.02
            and all(interval[0] > -0.05 for interval in analysis["profile_95_ci"].values())
        )
        against = sufficient and analysis["equal_profile_95_ci"][1] <= 0.0
        status = "CONFIRMED_PREDICTIVE_GAIN" if supported else (
            "EVIDENCE_AGAINST_CONDITIONAL_MODEL" if against else "INCONCLUSIVE_OR_INFEASIBLE"
        )
    result = {
        "experiment": "M739", "stage": stage, "status": status,
        "interpretation": "cross-fitted action-choice prediction only; no strength inference",
        "preregistration": "M-739_cross_fitted_conditional_reply_preregistration.md",
        "source_summary_sha256": sha(summary_path),
        "implementation_freeze_sha256": freeze["freeze_sha256"],
        "input_hashes": input_hashes,
        "integrity": integrity,
        "coverage": coverage,
        "analysis": analysis,
        "analysis_runtime_seconds": time.perf_counter() - started,
    }
    with output_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
        stream.flush()
    print(json.dumps({"status": status, "coverage": coverage,
                      "equal_profile_mean_gain_nats_per_play": analysis["equal_profile_mean_gain_nats_per_play"],
                      "equal_profile_95_ci": analysis["equal_profile_95_ci"],
                      "analysis_runtime_seconds": result["analysis_runtime_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
