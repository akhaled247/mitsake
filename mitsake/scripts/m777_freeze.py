"""Create the immutable M777 source/configuration hash freeze before any seed call."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OLD_FREEZE = EXP / "M-776_source_freeze.json"
OUT = EXP / "M-777_source_freeze.json"
NEW_INPUTS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-777_empirical_winprob_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-777_seed_reservation.json",
    "mitsake/scripts/m777_run_cluster.py",
    "mitsake/scripts/m777_run_all.py",
    "mitsake/scripts/m777_aggregate.py",
    "mitsake/scripts/m777_freeze.py",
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
    old = json.loads(OLD_FREEZE.read_text(encoding="utf-8"))
    sources = dict(old["source_hashes"])
    for relative, expected in sources.items():
        actual = digest(REPO / relative)
        if actual != expected:
            raise SystemExit(f"M776 inherited source changed: {relative}")
    for relative in NEW_INPUTS:
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing M777 freeze input: {relative}")
        if relative in sources:
            raise SystemExit(f"duplicate freeze input: {relative}")
        sources[relative] = digest(path)
    payload = {
        "experiment_id": "M-777",
        "status": "FROZEN_BEFORE_RESERVED_SEED_INVOCATION",
        "inherited_verified_freeze": "M-776_source_freeze.json",
        "preregistration": "M-777_empirical_winprob_preregistration.md",
        "seed_reservation": "M-777_seed_reservation.json",
        "seedless_smoke_performed": False,
        "source_hash_count": len(sources),
        "source_hashes": dict(sorted(sources.items())),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-777", "source_hash_count": len(sources),
                      "source_freeze": str(OUT), "status": payload["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
