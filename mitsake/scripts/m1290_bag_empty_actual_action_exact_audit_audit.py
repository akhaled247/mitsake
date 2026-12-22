from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1290_bag_empty_actual_action_exact_audit as runner
import m1286_audited_game_loss_decision_diagnostic as codec
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RESULT = EXP / "M1290_bag_empty_actual_action_exact_audit.json"
FREEZE = EXP / "M1290_bag_empty_actual_action_exact_audit_freeze.json"
PROGRESS = EXP / "M1290_bag_empty_actual_action_exact_audit_progress.jsonl"
AUDIT = EXP / "M1290_bag_empty_actual_action_exact_audit_audit.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    frozen = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    if result.get("status") != "COMPLETE_EXACT_BAG_EMPTY_ACTUAL_ACTION_DIAGNOSTIC":
        raise RuntimeError("M1290 result status mismatch")
    if sha(FREEZE) != result["freeze_sha256"] or sha(runner.SOURCE) != result["source_sha256"]:
        raise RuntimeError("M1290 freeze/source hash mismatch")
    if sha(runner.PREREG) != result["preregistration_sha256"] or sha(Path(runner.__file__)) != result["runner_sha256"]:
        raise RuntimeError("M1290 preregistration/runner hash mismatch")
    binary = Path(result["native_binary_path"])
    if sha(binary) != result["native_binary_sha256"]:
        raise RuntimeError("M1290 native binary hash mismatch")
    rows = result["rows"]
    contexts = frozen["contexts"]
    if len(rows) != 50 or len(contexts) != 50 or len({x["cluster"] for x in rows}) != 35:
        raise RuntimeError("M1290 cohort size/cluster mismatch")
    if [int(r["cluster"]) for r in rows] != [int(c["cluster"]) for c in contexts]:
        raise RuntimeError("M1290 row/context order mismatch")
    lexicon_path = default_lexicon_path()
    if sha(lexicon_path) != frozen["lexicon_sha256"]:
        raise RuntimeError("M1290 lexicon hash mismatch")
    lexicon = get_cached_lexicon(str(lexicon_path))
    paired, misses, root_complete, continuation_complete = 0, 0, 0, 0
    for row, context in zip(rows, contexts, strict=True):
        if any(int(row[k]) != int(context[k]) for k in ("cluster", "game_index", "turn_index", "source_line",
                                                          "combined_rack_tiles")):
            raise RuntimeError("M1290 frozen context mismatch")
        view = codec.codec.parse_view(context["public_view"], lexicon)
        if view.bag_count != 0 or len(view.rack) + int(view.opponent_rack_size) != int(context["combined_rack_tiles"]):
            raise RuntimeError("M1290 public rack accounting mismatch")
        game = game_from_public_view(view)
        game.assert_tile_invariant()
        legal = {codec.root_key(move) for move in generate_plays(view.board, view.rack, view.lexicon)}
        if row["actual_action_id"] not in legal:
            raise RuntimeError("M1290 recorded action is illegal")
        root, actual = row["exact_root"], row["actual_continuation"]
        for call in (root, actual):
            if call["nodes"] < 0 or call["native_ms"] < 0 or call["host_ms"] < 0:
                raise RuntimeError("M1290 invalid solver telemetry")
            if call["complete"]:
                if call["category"] != runner.category(int(call["score_diff"])):
                    raise RuntimeError("M1290 category/spread mismatch")
        if root["complete"] and root["move"] is None:
            raise RuntimeError("M1290 completed root solve lacks action")
        expected_paired = bool(root["complete"] and actual["complete"])
        expected_miss = expected_paired and int(actual["category"]) < int(root["category"])
        expected_spread = int(root["score_diff"]) - int(actual["score_diff"]) if expected_paired else None
        if bool(row["paired_complete"]) != expected_paired or bool(row["confirmed_wdl_miss"]) != bool(expected_miss):
            raise RuntimeError("M1290 paired/miss classification mismatch")
        if row["exact_spread_loss"] != expected_spread:
            raise RuntimeError("M1290 exact spread loss mismatch")
        paired += int(expected_paired)
        misses += int(bool(expected_miss))
        root_complete += int(bool(root["complete"]))
        continuation_complete += int(bool(actual["complete"]))
    progress = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if len(progress) != 50 or any(int(x["index"]) != i for i, x in enumerate(progress)):
        raise RuntimeError("M1290 durable progress mismatch")
    mean_loss = (sum(float(x["exact_spread_loss"]) for x in rows if x["paired_complete"]) / paired
                 if paired else None)
    followup = misses >= 3 and paired >= 8
    expected = {"paired_complete": paired, "confirmed_wdl_misses": misses,
                "root_complete": root_complete, "continuation_complete": continuation_complete,
                "mean_exact_spread_loss_on_paired": mean_loss, "followup_gate": followup}
    for key, value in expected.items():
        if result[key] != value:
            raise RuntimeError(f"M1290 aggregate mismatch: {key}")
    payload = {"experiment": "M1290", "status": "PASS_INTEGRITY_AND_AGGREGATE_AUDIT",
               "result_sha256": sha(RESULT), "freeze_sha256": sha(FREEZE),
               "audit_runner_sha256": sha(Path(__file__)), "verified_views": len(rows),
               "verified_clusters": len({int(x["cluster"]) for x in rows}), **expected,
               "limitations": ["Audit validates public-state and exact-result accounting, not the native solver algorithm.",
                               "No game outcomes or hidden bag/rack fields were used.",
                               "This frozen-position diagnostic is not a strength claim."]}
    with AUDIT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: payload[k] for k in ("status", "verified_views", "verified_clusters", "paired_complete",
                                                "confirmed_wdl_misses", "followup_gate")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
