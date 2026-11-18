"""One-shot fresh seed reservation for M725 after validated source/runtime freeze."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-725_implementation_freeze.json"
TIER1 = EXP / "M-725_tier1_validation.json"
PROBE = EXP / "M-725_runtime_probe.json"
OUT = EXP / "M-725_seed_reservation.json"
FRAMES = {"macondo-hasty": [20296718, 20296737], "macondo-simming": [20296738, 20296757]}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked(path: Path, status: str, key: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    recorded = body.pop(key, None)
    if doc.get("status") != status or recorded != canonical_sha(body):
        raise RuntimeError(f"M725 {path.name} checksum/status invalid")
    return doc


def main() -> None:
    if OUT.exists():
        raise FileExistsError("M725 seed reservation already exists")
    if any((EXP / name).exists() for name in ("M-725_collection_manifest.json", "M-725_analysis.json",
                                                "M-725_support_audit.json")):
        raise RuntimeError("M725 collection or scoring already started")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    tier = checked(TIER1, "PASS_PRE_DATA_TIER1", "tier1_sha256")
    probe = checked(PROBE, "PASS", "probe_sha256")
    if (freeze.get("target_collection_started")
            or freeze.get("runtime_probe_sha256") != probe.get("probe_sha256")
            or freeze.get("tier1_sha256") != tier.get("tier1_sha256")
            or freeze.get("seed_ranges") != {p: [a, b] for p, (a, b) in FRAMES.items()}):
        raise RuntimeError("M725 freeze/Tier1/runtime linkage or seed-frame mismatch")
    sys.path.insert(0, str(ROOT / "mitsake"))
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    for profile, (lo, hi) in FRAMES.items():
        if hi - lo != 19 or validate_panel_seeds(lo, 20):
            raise RuntimeError(f"M725 {profile} frame failed official panel seed validation")
    all_seeds = [seed for lo, hi in FRAMES.values() for seed in range(lo, hi + 1)]
    if len(set(all_seeds)) != 40 or set(all_seeds) & {7250001, 7250002}:
        raise RuntimeError("M725 target seed collision or fixture overlap")
    reservation = {
        "experiment": "M725", "status": "RESERVED_PRE_COLLECTION",
        "seed_ranges": FRAMES, "seed_count": len(all_seeds),
        "official_seed_validation": "PASS",
        "implementation_freeze_sha256": sha(FREEZE),
        "tier1_sha256": tier["tier1_sha256"], "runtime_probe_sha256": probe["probe_sha256"],
        "fixture_seeds_retired": [7250001, 7250002],
        "collection_started": False, "no_replacements": True,
    }
    reservation["reservation_sha256"] = canonical_sha(reservation)
    OUT.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": reservation["status"], "seed_count": len(all_seeds),
                      "ranges": FRAMES, "reservation_sha256": reservation["reservation_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
