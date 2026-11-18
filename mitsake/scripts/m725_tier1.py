"""M725 deterministic helper and frozen-M704-source gate; no collection data."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-725_tier1_validation.json"
AMENDMENT = EXP / "M-725_amendment_01.md"
TEST = ROOT / "mitsake" / "tests" / "test_m725_profile_posterior.py"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M725 Tier1 record")
    model_path = EXP / "M-704_selected_model_freeze.json"
    freeze_path = EXP / "M-704_implementation_freeze.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    model_body = dict(model); claimed = model_body.pop("model_freeze_sha256", None)
    model_hash = sha_bytes(json.dumps(model_body, sort_keys=True, separators=(",", ":")).encode())
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    source_map = freeze.get("source_sha256", {})
    scorer_rel = "mitsake/scripts/m704_score.py"
    m632_rel = "mitsake/scripts/m632_score_phase_policy.py"
    if (claimed != model_hash or model.get("status") != "FROZEN_BEFORE_CONFIRMATION_LABELS"
            or source_map.get(scorer_rel) != sha_bytes((ROOT / scorer_rel).read_bytes())
            or source_map.get(m632_rel) != sha_bytes((ROOT / m632_rel).read_bytes())):
        raise RuntimeError("M725 frozen M704 model or scorer provenance mismatch")
    run = subprocess.run([sys.executable, "-m", "pytest", "--override-ini", "addopts=",
                          str(TEST), "-q"], cwd=ROOT / "mitsake",
                         capture_output=True, text=True)
    output = (run.stdout + run.stderr).strip()
    if run.returncode or "9 passed" not in output:
        raise RuntimeError(f"M725 pure helper tests failed: {output}")
    report = {
        "experiment": "M725", "status": "PASS_PRE_DATA_TIER1",
        "primary_family": "Data/opponent characterization",
        "preregistration_sha256": sha_bytes((EXP / "M-725_prequential_profile_posterior_preregistration.md").read_bytes()),
        "amendment_sha256": sha_bytes(AMENDMENT.read_bytes()),
        "amendment_02_sha256": sha_bytes((EXP / "M-725_amendment_02.md").read_bytes()),
        "amendment_03_sha256": sha_bytes((EXP / "M-725_amendment_03.md").read_bytes()),
        "slate_sha256": sha_bytes((EXP / "M-724_post_disposition_three_family_slate.md").read_bytes()),
        "selected_model_sha256": claimed,
        "posterior_helper_sha256": sha_bytes((ROOT / "mitsake/scrabble_engine/m725_profile_posterior.py").read_bytes()),
        "posterior_test_sha256": sha_bytes(TEST.read_bytes()),
        "one_shot_scorer_sha256": sha_bytes((ROOT / "mitsake/scripts/m725_score.py").read_bytes()),
        "m704_scorer_sha256": source_map[scorer_rel], "m632_scorer_sha256": source_map[m632_rel],
        "focused_test_output": output, "fixture_or_target_seeds_used": False,
        "collection_outputs_exist": any(EXP.glob("M-725_*turns*")),
    }
    report["tier1_sha256"] = sha_bytes(json.dumps(report, sort_keys=True, separators=(",", ":")).encode())
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "tier1_sha256": report["tier1_sha256"],
                      "tests": output}, indent=2))


if __name__ == "__main__":
    main()
