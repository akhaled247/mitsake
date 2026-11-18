"""Compute M687 exact values privately and expose feasibility status only."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(stage: str, index: int) -> None:
    cohort_path = EXP / "M-686_public_cohort.json"
    roots_path = EXP / "M-687_root_freeze.json"
    cohort = json.loads(cohort_path.read_text())
    roots = json.loads(roots_path.read_text())
    body = dict(roots)
    freeze_hash = body.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != freeze_hash:
        raise SystemExit("M687 root freeze checksum mismatch")
    if roots["m686_cohort_file_sha256"] != digest(cohort_path):
        raise SystemExit("M687 root freeze belongs to a different M686 cohort")
    frozen_root = roots["selected"][stage][index]
    row = next(item for item in cohort["roots"][stage]
               if (item["source_seed"], item["turn_index"]) ==
               (frozen_root["source_seed"], frozen_root["turn_index"]))
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import SearchBudget, public_state_to_template
    from scrabble_engine.m683_exact import physical_index_root_value
    from scrabble_engine.m683_protocol import action_from_record
    game = public_state_to_template(row, get_cached_lexicon(str(ROOT / "mitsake/lexicons/nwl23.txt")))
    actions = [action_from_record(item) for item in frozen_root["root_actions"]]
    budget = SearchBudget(max_expansions=250_000, max_seconds=60.0,
                          max_rss_bytes=2 * 1024**3)
    started = time.monotonic()
    # Values stay in memory and are intentionally neither printed nor persisted.
    values = [physical_index_root_value(game, root_player=row["player"],
                                        first_action=action, budget=budget)
              for action in actions]
    if len(values) != 4:
        raise AssertionError("M687 exact worker did not evaluate all frozen root actions")
    print(json.dumps({"status": "EXACT_FEASIBLE", "stage": stage,
                      "source_seed": frozen_root["source_seed"],
                      "turn_index": frozen_root["turn_index"],
                      "expansions": budget.expansions,
                      "elapsed_seconds": time.monotonic() - started,
                      "value_payload_persisted": False}, sort_keys=True), flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"development", "heldout"}:
        raise SystemExit("usage: m687_exact_worker.py development|heldout ROOT_INDEX")
    main(sys.argv[1], int(sys.argv[2]))
