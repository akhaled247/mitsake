"""Freeze first-12-per-split M682 roots and their top-eight move support."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
IMPLEMENTATION = EXP / "M-682_implementation_freeze.json"
COHORT = EXP / "M-682_public_cohort.json"
OUT = EXP / "M-682_cohort_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def action_record(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
        "score": move.score,
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
    }


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M682 cohort freeze: {OUT}")
    implementation = json.loads(IMPLEMENTATION.read_text(encoding="utf-8"))
    implementation_hash = implementation.pop("freeze_sha256", None)
    implementation_encoded = json.dumps(implementation, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(implementation_encoded).hexdigest() != implementation_hash:
        raise SystemExit("M682 implementation freeze checksum mismatch")
    implementation["freeze_sha256"] = implementation_hash
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"frozen implementation source changed: {item['path']}")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_hash = cohort.pop("cohort_sha256", None)
    canonical = json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != cohort_hash:
        raise SystemExit("M682 public cohort checksum mismatch")
    cohort["cohort_sha256"] = cohort_hash
    if cohort["implementation_freeze_sha256"] != digest(IMPLEMENTATION):
        raise SystemExit("cohort and implementation freeze disagree")

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m682_bai import top_equity_candidates

    lex = get_cached_lexicon(implementation["lexicon_path"])
    by_stage = {"development": [], "heldout": []}
    for row in cohort["rows"]:
        if (len(row["rack"]) != 7 or not 1 <= row["bag_count"] <= 3
                or row["opponent_rack_size"] <= 0 or row["legal_play_count"] < 8):
            raise SystemExit("collector emitted an ineligible M682 root")
        stage = "development" if row["source_seed"] <= 6820220 else "heldout"
        game = public_state_to_template(row, lex)
        actions = top_equity_candidates(game, 8)
        if len(actions) != 8:
            raise SystemExit("frozen candidate support has fewer than eight plays")
        by_stage[stage].append({
            "source_seed": row["source_seed"],
            "turn_index": row["turn_index"],
            "legal_play_count": row["legal_play_count"],
            "candidate_actions": [action_record(action) for action in actions],
        })
    selected = {}
    for stage, records in by_stage.items():
        records.sort(key=lambda item: (item["source_seed"], item["turn_index"]))
        if len(records) < 12:
            raise SystemExit(f"cohort-infeasible: {len(records)} eligible {stage} roots")
        selected[stage] = records[:12]
    payload = {
        "experiment": "M682",
        "status": "FROZEN_BEFORE_VALUES",
        "implementation_freeze_sha256": digest(IMPLEMENTATION),
        "cohort_sha256": digest(COHORT),
        "selected": selected,
        "eligible_counts": {stage: len(records) for stage, records in by_stage.items()},
    }
    freeze_hash = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    payload["freeze_sha256"] = freeze_hash
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "selected": {stage: [
            (item["source_seed"], item["turn_index"], item["legal_play_count"])
            for item in records
        ] for stage, records in selected.items()},
        "eligible_counts": payload["eligible_counts"],
        "freeze_sha256": freeze_hash,
    }, indent=2))


if __name__ == "__main__":
    main()
