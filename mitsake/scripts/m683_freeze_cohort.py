"""Freeze first ten eligible M683 public roots per split before values."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
IMPLEMENTATION = EXP / "M-683_implementation_freeze.json"
COHORT = EXP / "M-683_public_cohort.json"
OUT = EXP / "M-683_cohort_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_hash(payload: dict, key: str) -> str:
    body = dict(payload)
    recorded = body.pop(key, None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if actual != recorded:
        raise SystemExit(f"M683 {key} checksum mismatch")
    return actual


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M683 cohort freeze: {OUT}")
    implementation = json.loads(IMPLEMENTATION.read_text(encoding="utf-8"))
    implementation_hash = canonical_hash(implementation, "freeze_sha256")
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"frozen M683 source changed: {item['path']}")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_hash = canonical_hash(cohort, "cohort_sha256")
    if cohort["implementation_freeze_sha256"] != digest(IMPLEMENTATION):
        raise SystemExit("M683 cohort belongs to another implementation freeze")

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m683_protocol import action_record
    from scrabble_engine.m683_rollout import top_equity_support
    lexicon = get_cached_lexicon(implementation["lexicon_path"])
    by_stage = {"development": [], "heldout": []}
    for row in cohort["rows"]:
        if (len(row["rack"]) != 7 or not 1 <= row["bag_count"] <= 3
                or row["opponent_rack_size"] <= 0 or not 4 <= row["legal_play_count"] <= 40):
            raise SystemExit("M683 collector emitted an ineligible root")
        stage = "development" if row["source_seed"] <= 6830220 else "heldout"
        game = public_state_to_template(row, lexicon)
        actions = top_equity_support(game, 4)
        if len(actions) != 4:
            raise SystemExit("M683 top-four support is incomplete")
        by_stage[stage].append({
            "source_seed": row["source_seed"],
            "turn_index": row["turn_index"],
            "legal_play_count": row["legal_play_count"],
            "root_actions": [action_record(action) for action in actions],
        })
    selected = {}
    for stage, records in by_stage.items():
        records.sort(key=lambda item: (item["source_seed"], item["turn_index"]))
        if len(records) < 10:
            raise SystemExit(f"cohort-infeasible: only {len(records)} eligible {stage} roots")
        selected[stage] = records[:10]
    payload = {
        "experiment": "M683",
        "status": "FROZEN_BEFORE_VALUES",
        "implementation_freeze_sha256": digest(IMPLEMENTATION),
        "cohort_sha256": digest(COHORT),
        "selected": selected,
        "eligible_counts": {stage: len(records) for stage, records in by_stage.items()},
        "scenario_seed_rule": "SHA256(mitsake:M683:physical-world:{root_id}:{rep}:{index})",
        "repetitions": 10,
        "simulations_per_repetition": 512,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "eligible_counts": payload["eligible_counts"],
        "selected": {stage: [(r["source_seed"], r["turn_index"]) for r in records]
                     for stage, records in selected.items()},
        "freeze_sha256": payload["freeze_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
