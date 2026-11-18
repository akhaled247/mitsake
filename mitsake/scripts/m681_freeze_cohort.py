"""Blind public-complexity ranking and freeze for the M681 local cohort."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
IMPLEMENTATION = EXP / "M-681_implementation_freeze.json"
COHORT = EXP / "M-681_public_cohort.json"
OUT = EXP / "M-681_cohort_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M681 cohort freeze: {OUT}")
    frozen = json.loads(IMPLEMENTATION.read_text(encoding="utf-8"))
    for item in frozen["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"frozen implementation source changed: {item['path']}")
    data = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_hash = data.pop("cohort_sha256", None)
    canonical_cohort = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical_cohort).hexdigest() != cohort_hash:
        raise SystemExit("M681 public cohort checksum mismatch")
    data["cohort_sha256"] = cohort_hash
    if data.get("implementation_freeze_sha256") != digest(IMPLEMENTATION):
        raise SystemExit("cohort belongs to a different implementation freeze")
    if data["seed_range"] != [6810201, 6810240]:
        raise SystemExit("unexpected M681 seed range")

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template, worlds_from_public_state
    from scrabble_engine.m681_root_policy import public_complexity

    lex = get_cached_lexicon(frozen["lexicon_path"])
    ranked = {"development": [], "heldout": []}
    for row in data["rows"]:
        if (len(row["rack"]) != 7 or not 1 <= row["bag_count"] <= 3
                or row["opponent_rack_size"] <= 0):
            raise SystemExit("collector emitted an ineligible root")
        stage = "development" if row["source_seed"] <= 6810220 else "heldout"
        template = public_state_to_template(row, lex)
        worlds = worlds_from_public_state(template, root_player=row["player"])
        complexity, world_count, play_count = public_complexity(worlds)
        if world_count != len(worlds) or play_count != row["legal_play_count"]:
            raise SystemExit("public complexity reconstruction mismatch")
        ranked[stage].append({
            "source_seed": row["source_seed"],
            "turn_index": row["turn_index"],
            "public_complexity": complexity,
            "hidden_world_count": world_count,
            "legal_root_play_count": play_count,
        })
    for stage, records in ranked.items():
        records.sort(key=lambda item: (
            -item["public_complexity"], item["source_seed"], item["turn_index"]
        ))
        if stage == "heldout" and len(records) < 10:
            raise SystemExit(
                f"cohort-infeasible: only {len(records)} eligible heldout roots; no values computed"
            )
        if len(records) < 10:
            raise SystemExit(f"cohort-infeasible: only {len(records)} eligible {stage} roots")
    payload = {
        "experiment": "M681",
        "status": "FROZEN_BEFORE_POLICY_VALUES",
        "implementation_freeze_sha256": digest(IMPLEMENTATION),
        "cohort_sha256": digest(COHORT),
        "ranked_public_roots": ranked,
        "selected": {stage: rows[:10] for stage, rows in ranked.items()},
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["freeze_sha256"] = hashlib.sha256(canonical).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({stage: {
        "eligible": len(ranked[stage]),
        "selected": payload["selected"][stage],
    } for stage in ranked}, indent=2))


if __name__ == "__main__":
    main()
