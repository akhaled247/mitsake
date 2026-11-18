"""Audit M614 cohort state integrity and Python/Rust legal-move parity."""
from __future__ import annotations

import collections
import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_list_plays

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXPERIMENTS / "M-614_position_cohort.json"
OUT = EXPERIMENTS / "M-614_position_integrity.json"


def move_key(move):
    return (
        move.kind,
        move.direction,
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
        move.score,
        tuple(sorted(move.exchange)),
    )


def main():
    data = json.loads(COHORT.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(data["lexicon"]["path"])
    identities = set()
    checks = []
    issues = []
    for split in ("development", "heldout"):
        states = data[split]
        if len(states) != 8:
            issues.append(f"{split}:expected_8")
        if [s["seed"] for s in states] != sorted(s["seed"] for s in states):
            issues.append(f"{split}:seed_order")
        for item in states:
            game = Game.from_dict(item["state"], lex)
            game.assert_tile_invariant()
            total = len(game.racks[0]) + len(game.racks[1])
            if game.bag or game.over or not 8 <= total <= 12:
                issues.append(f"{item['state_id']}:eligibility")
            if item["split"] != split or item["legal_plays"] < 20:
                issues.append(f"{item['state_id']}:selection_rule")
            if item["identity_sha256"] in identities:
                issues.append(f"{item['state_id']}:duplicate")
            identities.add(item["identity_sha256"])

            python_plays = generate_plays(game.board, tuple(game.racks[game.turn]), lex)
            rust_plays = native_list_plays(game.board, tuple(game.racks[game.turn]), lex)
            python_set = collections.Counter(map(move_key, python_plays))
            rust_set = collections.Counter(map(move_key, rust_plays))
            parity = python_set == rust_set
            if not parity:
                issues.append(f"{item['state_id']}:legal_move_parity")
            checks.append({
                "state_id": item["state_id"],
                "split": split,
                "seed": item["seed"],
                "rack_sizes": [len(r) for r in game.racks],
                "rack_total": total,
                "python_legal_plays": len(python_plays),
                "rust_legal_plays": len(rust_plays),
                "legal_identity_parity": parity,
                "state_sha256": hashlib.sha256(
                    json.dumps(item["state"], sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
            })
    out = {
        "experiment_id": "M-614",
        "status": "PASS_PRE_IMPLEMENTATION_POSITION_INTEGRITY" if not issues else "FAIL_POSITION_INTEGRITY",
        "issues": issues,
        "cohort_sha256": hashlib.sha256(COHORT.read_bytes()).hexdigest(),
        "python": sys.version,
        "platform": platform.platform(),
        "states_checked": len(checks),
        "development_checked": sum(c["split"] == "development" for c in checks),
        "heldout_checked": sum(c["split"] == "heldout" for c in checks),
        "exact_python_rust_move_parity": all(c["legal_identity_parity"] for c in checks),
        "search_outcomes_opened": False,
        "states": checks,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "states"}, indent=2))
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
