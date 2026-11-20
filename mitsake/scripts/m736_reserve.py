"""Reserve M736's one-shot fresh local fixture frame after source freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-736_source_freeze.json"
OUT = EXP / "M-736_fixture_reservation.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"


def canonical(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M736 fixture reservation")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_TIER2" or digest != canonical(body):
        raise RuntimeError("M736 source freeze invalid")
    if frozen.get("fixture_frame") != [7360001, 7360020] or frozen.get("root_quota") != 6:
        raise RuntimeError("M736 fixture frame/quota differs from preregistration")
    ledger = LEDGER.read_bytes()
    if b"M736 fixture reservation (2026-11-19)" in ledger:
        raise RuntimeError("M736 fixture frame already has a ledger reservation")
    reservation = {
        "experiment": "M736", "status": "RESERVED_UNUSED",
        "seed_domain": "local NWL23 RandomAgent-vs-RandomAgent feasibility fixtures",
        "fixture_frame": [7360001, 7360020], "root_quota": 6,
        "attempt_policy": "one-shot; retire full fixture frame after any runner invocation",
        "implementation_freeze_sha256": digest,
        "ledger_sha256_before_reservation": hashlib.sha256(ledger).hexdigest(),
    }
    reservation["reservation_sha256"] = canonical(reservation)
    OUT.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    with LEDGER.open("ab") as stream:
        stream.write((
            "\n**M736 fixture reservation (2026-11-19):** After frozen source "
            f"`{digest}`, reserve local NWL23 fixture seeds 7360001-7360020 for "
            "the one-shot six-root shared-frontier batch benchmark. Retire the full "
            "frame after any runner invocation; no replacement. No Macondo seeds used. "
            "See `M-736_fixture_reservation.json`.\n"
        ).encode("ascii"))
    print(json.dumps(reservation, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
