"""Outcome-blind M725 panel/manifest integrity gate before one-shot likelihood scoring."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MANIFEST = EXP / "M-725_collection_manifest.json"
FREEZE = EXP / "M-725_implementation_freeze.json"
OUT = EXP / "M-725_collection_integrity_audit.json"
EXPECTED = {"macondo-hasty": list(range(20296718, 20296738)),
            "macondo-simming": list(range(20296738, 20296758))}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to repeat M725 outcome-blind collection audit")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    freeze_body = dict(freeze); freeze_hash = freeze_body.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(freeze_body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != freeze_hash:
        raise RuntimeError("M725 implementation freeze checksum invalid")
    if (manifest.get("status") != "COMPLETE" or manifest.get("experiment") != "M725"
            or manifest.get("implementation_freeze_sha256") != sha(FREEZE)
            or freeze.get("status") != "FROZEN_PRE_COLLECTION"):
        raise RuntimeError("M725 manifest/freeze status linkage failed")
    if manifest.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot" or manifest.get("lexicon") != "NWL23":
        raise RuntimeError("M725 cohort opponent version or lexicon mismatch")
    observed_profiles = {row.get("profile"): row for row in manifest.get("profiles", [])}
    if set(observed_profiles) != set(EXPECTED):
        raise RuntimeError("M725 cohort profile set mismatch")
    profile_records = []
    for profile, seeds in EXPECTED.items():
        row = observed_profiles[profile]
        if row.get("status") != "COMPLETE" or row.get("seed_range") != [seeds[0], seeds[-1]]:
            raise RuntimeError(f"M725 {profile} collection status/seed range mismatch")
        for key in ("panel", "turns", "log", "normalized_turns"):
            record = row.get(key)
            if not isinstance(record, dict):
                raise RuntimeError(f"M725 {profile} missing {key} artifact")
            path = ROOT / record["path"]
            if not path.is_file() or path.stat().st_size != record["bytes"] or sha(path) != record["sha256"]:
                raise RuntimeError(f"M725 {profile} {key} artifact hash/size mismatch")
        panel_path = ROOT / row["panel"]["path"]
        panel = json.loads(panel_path.read_text(encoding="utf-8"))
        details = panel.get("games_detail", [])
        observed_seeds = [int(item["seed"]) for item in details]
        if (panel.get("opponent_bot") != profile
                or panel.get("opponent_version") != manifest["opponent_version"]
                or str(panel.get("lexicon_label", panel.get("lexicon", ""))).lower() != "nwl23"
                or int(panel.get("truncated_games", 0)) != 0
                or len(details) != 20 or observed_seeds != seeds
                or any(item.get("truncated") or not item.get("end_reason") for item in details)):
            raise RuntimeError(f"M725 {profile} panel identity/terminal/seed integrity failed")
        profile_records.append({
            "profile": profile, "seed_range": [seeds[0], seeds[-1]], "game_count": len(details),
            "panel_sha256": row["panel"]["sha256"], "turns_sha256": row["turns"]["sha256"],
            "normalized_turns_sha256": row["normalized_turns"]["sha256"],
            "opponent_version": panel["opponent_version"], "lexicon": "NWL23",
            "terminal_games": 20, "truncated_games": 0,
        })
    report = {
        "experiment": "M725", "status": "PASS_OUTCOME_BLIND_COLLECTION_INTEGRITY",
        "amendment_sha256": sha(EXP / "M-725_amendment_04.md"),
        "integrity_audit_script_sha256": sha(Path(__file__)),
        "manifest_sha256": sha(MANIFEST), "freeze_sha256": freeze["freeze_sha256"],
        "profiles": profile_records, "scores_or_action_choices_opened": False,
        "target_seed_replacements": 0,
    }
    report["audit_sha256"] = hashlib.sha256(
        json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "audit_sha256": report["audit_sha256"],
                      "games": sum(x["game_count"] for x in profile_records)}, indent=2))


if __name__ == "__main__":
    main()
