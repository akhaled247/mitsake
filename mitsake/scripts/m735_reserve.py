"""Reserve M735 source seeds after a valid frozen implementation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-735_source_freeze_v02.json"
OUT = EXP / "M-735_source_reservation.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"


def canonical(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M735 source reservation")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_COLLECTION" or digest != canonical(body):
        raise RuntimeError("M735 source freeze invalid")
    if frozen.get("source_frame") != [7350201, 7350600] or frozen.get("source_root_quota") != 80:
        raise RuntimeError("source frame/quota differs from preregistration")
    ledger_bytes = LEDGER.read_bytes()
    if b"M735 source reservation (2026-11-19)" in ledger_bytes:
        raise RuntimeError("M735 source frame already has a reservation entry")
    reservation = {
        "experiment": "M735", "status": "RESERVED_UNUSED",
        "seed_domain": "local NWL23 RandomAgent(mode=plays) source games",
        "source_frame": [7350201, 7350600], "root_quota": 80,
        "attempt_policy": "one-shot; retire full frame after any collector invocation",
        "fixture_seeds_retired": [7350001, 7350002, 7350003],
        "implementation_freeze_sha256": digest,
        "ledger_sha256_before_reservation": hashlib.sha256(ledger_bytes).hexdigest(),
    }
    reservation["reservation_sha256"] = canonical(reservation)
    OUT.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    with LEDGER.open("ab") as stream:
        stream.write((
            "\n**M735 source reservation (2026-11-19):** After source freeze "
            f"`{digest}`, reserve local source seeds 7350201-7350600 for one "
            "80-root matched counterexample-discovery cohort. One-shot; retire "
            "the full frame after any collector invocation. No Macondo seeds used. "
            "See `M-735_source_reservation.json`.\n"
        ).encode("ascii"))
    print(json.dumps(reservation, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
