"""Freeze M686 root membership and M683 top-four support before exact work."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
COHORT = EXP / "M-686_public_cohort.json"
OUT = EXP / "M-687_root_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M687 root freeze: {OUT}")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    body = dict(cohort)
    recorded = body.pop("cohort_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if cohort.get("status") != "COHORT_FROZEN" or actual != recorded:
        raise SystemExit("M686 cohort is not a checksum-valid frozen cohort")
    if any(len(cohort["roots"][stage]) != 10 for stage in ("development", "heldout")):
        raise SystemExit("M686 cohort does not contain ten roots per split")
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m683_protocol import action_record
    from scrabble_engine.m683_rollout import top_equity_support
    lex_path = ROOT / "mitsake/lexicons/nwl23.txt"
    lexicon = get_cached_lexicon(str(lex_path))
    selected = {}
    for stage in ("development", "heldout"):
        rows = []
        for row in sorted(cohort["roots"][stage], key=lambda r: (r["source_seed"], r["turn_index"])):
            if (len(row["rack"]) != 7 or not 1 <= row["bag_count"] <= 3
                    or row["opponent_rack_size"] <= 0
                    or not 4 <= row["legal_play_count"] <= 40):
                raise SystemExit("M687 input root violates frozen public eligibility")
            game = public_state_to_template(row, lexicon)
            actions = top_equity_support(game, 4)
            if len(actions) != 4:
                raise SystemExit("M687 cannot freeze four first-root actions")
            rows.append({"source_seed": row["source_seed"],
                         "turn_index": row["turn_index"],
                         "legal_play_count": row["legal_play_count"],
                         "root_actions": [action_record(move) for move in actions]})
        selected[stage] = rows
    payload = {
        "experiment": "M687", "status": "ROOTS_AND_SUPPORT_FROZEN_PRE_EXACT",
        "m686_cohort_file_sha256": digest(COHORT),
        "lexicon_sha256": digest(lex_path), "selected": selected,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"],
                      "development_roots": len(selected["development"]),
                      "heldout_roots": len(selected["heldout"]),
                      "freeze_sha256": payload["freeze_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
