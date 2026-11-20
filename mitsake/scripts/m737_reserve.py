"""Reserve M737's one-shot local decision fixture after its source freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-737_source_freeze_v03.json"
OUT = EXP / "M-737_fixture_reservation_v03.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"


def canonical(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M737 v03 fixture reservation")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(freeze)
    digest = body.pop("freeze_sha256", None)
    if freeze.get("status") != "FROZEN_PRE_TIER2" or digest != canonical(body):
        raise RuntimeError("M737 source freeze invalid")
    if freeze.get("fixture_frame") != [7370201, 7370220] or freeze.get("local_root_quota") != 6:
        raise RuntimeError("M737 v03 fixture frame/quota differs from preregistration")
    ledger = LEDGER.read_bytes()
    if b"M737 v03 fixture reservation (2026-11-19)" in ledger:
        raise RuntimeError("M737 v03 fixture frame already has a ledger reservation")
    reservation = {
        "experiment": "M737", "status": "RESERVED_UNUSED",
        "seed_domain": "local NWL23 RandomAgent-vs-RandomAgent decision fixtures",
        "fixture_frame": [7370201, 7370220], "decision_root_quota": 6,
        "attempt_policy": "one-shot; retire full fixture frame after any runner invocation",
        "implementation_freeze_sha256": digest,
        "ledger_sha256_before_reservation": hashlib.sha256(ledger).hexdigest(),
    }
    reservation["reservation_sha256"] = canonical(reservation)
    OUT.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    with LEDGER.open("ab") as stream:
        stream.write((
            "\n**M737 v03 fixture reservation (2026-11-19):** After frozen candidate/runtime "
            f"`{digest}`, reserve local NWL23 fixture seeds 7370201-7370220 for six "
            "legal bounded-decision checks. Retire the full frame after any runner "
            "invocation; no replacements. No Macondo seeds used. See "
            "`M-737_fixture_reservation_v03.json`.\n"
        ).encode("ascii"))
    print(json.dumps(reservation, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
