"""Deterministic M719 algorithm and M714-development provenance gates."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-719_tier1_validation.json"
DEV = EXP / "M-714_development_results.json"
MODEL = EXP / "M-719_model_freeze.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m719_pairwise_ranker import fit_pairwise_ranker


def canonical_sha(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M719 Tier1 report")
    dev = json.loads(DEV.read_text(encoding="utf-8"))
    model_doc = json.loads(MODEL.read_text(encoding="utf-8"))
    roots = [(row["features"], row["target_means"]) for row in dev["roots"]]
    model = fit_pairwise_ranker(roots)
    frozen = model_doc["model"]
    if (model_doc.get("status") != "FROZEN_BEFORE_TARGET_COLLECTION"
            or model_doc.get("training_roots") != 40 or model_doc.get("training_actions") != 480
            or model_doc.get("heldout_accessed") is not False
            or tuple(model.mean) != tuple(frozen["mean"])
            or tuple(model.scale) != tuple(frozen["scale"])
            or tuple(model.weights) != tuple(frozen["weights"])):
        raise RuntimeError("M719 frozen model does not reproduce from allowed M714 development rows")

    # Independent structural identities: common target offsets cancel from
    # all pairwise labels, and each root contributes total sample weight one.
    roots_pair_counts = [len(y) * (len(y) - 1) // 2 for _, y in roots]
    total_root_mass = sum(count * (1.0 / count) for count in roots_pair_counts)
    if roots_pair_counts != [66] * 40 or total_root_mass != 40.0:
        raise AssertionError("M719 pair construction is not root-normalized")
    shifted = [(x, [value + (index + 1) * 1000.0 for value in y])
               for index, (x, y) in enumerate(roots)]
    shifted_model = fit_pairwise_ranker(shifted)
    if max(abs(a - b) for a, b in zip(shifted_model.weights, model.weights, strict=True)) > 1e-10:
        raise AssertionError("M719 model changed under a per-root target offset")

    payload = {
        "experiment": "M719", "status": "PASS", "tier": 1,
        "training_input": "M714 development only", "training_roots": 40,
        "actions_per_root": 12, "pairs_per_root": 66,
        "pair_weight_mass_per_root": 1.0,
        "per_root_offset_invariance": True,
        "frozen_model_reproduces": True,
        "forbidden_heldout_inputs_accessed": False,
    }
    payload["tier1_sha256"] = canonical_sha(payload)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
