"""Freeze the M779 source and the exact native extension loaded by the panel runner."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OLD_FREEZE = EXP / "M-776_source_freeze.json"
OUT = EXP / "M-779_source_freeze_02.json"
OVERRIDES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/tests/test_depth2_rollout.py",
)
ADDITIONS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-777_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-778_parallel_empirical_utility_feasibility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-778_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-779_empirical_winprob_transfer_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-779_amendment01_preseed_loader_verification.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-779_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-779_source_freeze.json",
    "mitsake/scripts/m779_run_cluster.py",
    "mitsake/scripts/m779_run_all.py",
    "mitsake/scripts/m779_aggregate.py",
    "mitsake/scripts/m779_freeze.py",
    "mitsake/scripts/m779_panel_entry.py",
    ".tools/m779-native/scrabble_native/__init__.py",
    ".tools/m779-native/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.parse_args()
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite source freeze: {OUT}")
    previous = json.loads(OLD_FREEZE.read_text(encoding="utf-8"))
    sources = dict(previous["source_hashes"])
    for relative, expected in list(sources.items()):
        if relative in OVERRIDES:
            sources[relative] = digest(REPO / relative)
            continue
        if digest(REPO / relative) != expected:
            raise SystemExit(f"unregistered inherited source change: {relative}")
    for relative in ADDITIONS:
        if relative in sources:
            raise SystemExit(f"duplicate freeze entry: {relative}")
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing M779 freeze input: {relative}")
        sources[relative] = digest(path)
    reservation = json.loads((EXP / "M-779_seed_reservation.json").read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or len(reservation.get("cluster_seeds", [])) != 28:
        raise SystemExit("M779 seed reservation invalid")
    payload = {
        "experiment_id": "M-779",
        "status": "FROZEN_BEFORE_RESERVED_SEED_INVOCATION",
        "inherited_baseline": "M-776_source_freeze.json",
        "supersedes_preseed_check": "M-779_source_freeze.json",
        "authorized_source_overrides": list(OVERRIDES),
        "native_extension_loaded_by_child_process": ".tools/m779-native/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
        "preregistration": "M-779_empirical_winprob_transfer_preregistration.md",
        "seed_reservation": "M-779_seed_reservation.json",
        "source_hash_count": len(sources),
        "source_hashes": dict(sorted(sources.items())),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-779", "source_hash_count": len(sources),
                      "freeze": str(OUT), "status": payload["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
