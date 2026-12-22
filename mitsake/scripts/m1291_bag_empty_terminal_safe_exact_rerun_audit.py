from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1291_bag_empty_terminal_safe_exact_rerun as runner
import m1290_bag_empty_actual_action_exact_audit as base
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1291_bag_empty_terminal_safe_exact_rerun_freeze.json"
RESULT = EXP / "M1291_bag_empty_terminal_safe_exact_rerun.json"
PROGRESS = EXP / "M1291_bag_empty_terminal_safe_exact_rerun_progress.jsonl"
AUDIT = EXP / "M1291_bag_empty_terminal_safe_exact_rerun_audit.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    if result.get("status") != "COMPLETE_TERMINAL_SAFE_EXACT_RERUN":
        raise RuntimeError("M1291 result status mismatch")
    if sha(FREEZE) != result["freeze_sha256"] or sha(runner.SOURCE) != result["source_sha256"]:
        raise RuntimeError("M1291 source/freeze hash mismatch")
    if sha(runner.PREREG) != result["preregistration_sha256"] or sha(Path(runner.__file__)) != result["runner_sha256"]:
        raise RuntimeError("M1291 preregistration/runner hash mismatch")
    binary = Path(result["native_binary_path"])
    if sha(binary) != result["native_binary_sha256"]:
        raise RuntimeError("M1291 native hash mismatch")
    if sha(runner.EXP / "M1290_bag_empty_actual_action_exact_audit.json") != result["prior_invalid_m1290_sha256"]:
        raise RuntimeError("M1291 prior invalid-run hash mismatch")
    rows, contexts = result["rows"], frozen["contexts"]
    if len(rows) != 50 or len(contexts) != 50 or len({int(r["cluster"]) for r in rows}) != 35:
        raise RuntimeError("M1291 cohort mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    paired = misses = roots = continuations = terminals = 0
    for index, (row, ctx) in enumerate(zip(rows, contexts, strict=True)):
        for key in ("index", "cluster", "game_index", "turn_index", "source_line", "combined_rack_tiles"):
            expected_value = index if key == "index" else ctx[key]
            if int(row[key]) != int(expected_value):
                raise RuntimeError(f"M1291 context mismatch {key}")
        view = base.codec.codec.parse_view(ctx["public_view"], lexicon)
        if view.bag_count != 0 or len(view.rack) + view.opponent_rack_size != int(ctx["combined_rack_tiles"]):
            raise RuntimeError("M1291 public rack census mismatch")
        game = game_from_public_view(view); game.assert_tile_invariant()
        legal = {base.codec.root_key(m) for m in generate_plays(view.board, view.rack, view.lexicon)}
        if row["actual_action_id"] not in legal:
            raise RuntimeError("M1291 recorded actual action illegal")
        root, actual = row["exact_root"], row["actual_continuation"]
        if actual["direct_terminal"]:
            actual_game = game_from_public_view(view)
            move = next(m for m in generate_plays(view.board, view.rack, view.lexicon)
                        if base.codec.root_key(m) == row["actual_action_id"])
            actual_game.apply(move)
            if not actual_game.over:
                raise RuntimeError("M1291 terminal continuation flag on live game")
            exact_score = actual_game.scores[view.player] - actual_game.scores[1 - view.player]
            if exact_score != actual["score_diff"] or actual["nodes"] != 0:
                raise RuntimeError("M1291 terminal settled score mismatch")
            terminals += 1
        for call in (root, actual):
            if call["complete"] and call["category"] != runner.category(int(call["score_diff"])):
                raise RuntimeError("M1291 category mismatch")
            if min(int(call["nodes"]), float(call["native_ms"]), float(call["host_ms"])) < 0:
                raise RuntimeError("M1291 invalid solver telemetry")
        expected_pair = bool(root["complete"] and actual["complete"])
        expected_miss = expected_pair and int(actual["category"]) < int(root["category"])
        expected_loss = int(root["score_diff"]) - int(actual["score_diff"]) if expected_pair else None
        if bool(row["paired_complete"]) != expected_pair or bool(row["confirmed_wdl_miss"]) != bool(expected_miss):
            raise RuntimeError("M1291 exact category gate mismatch")
        if row["exact_spread_loss"] != expected_loss:
            raise RuntimeError("M1291 spread loss mismatch")
        paired += int(expected_pair); misses += int(bool(expected_miss))
        roots += int(bool(root["complete"])); continuations += int(bool(actual["complete"]))
    progress = [json.loads(s) for s in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    if len(progress) != 50 or any(int(p["index"]) != i for i, p in enumerate(progress)):
        raise RuntimeError("M1291 progress log incomplete or misordered")
    mean_loss = sum(float(r["exact_spread_loss"]) for r in rows if r["paired_complete"]) / paired if paired else None
    gate = misses >= 3 and paired >= 8
    expected = {"views": 50, "clusters": 35, "paired_complete": paired, "root_complete": roots,
                "continuation_complete": continuations, "direct_terminal_continuations": terminals,
                "confirmed_wdl_misses": misses, "mean_exact_spread_loss_on_paired": mean_loss,
                "followup_gate": gate}
    for key, value in expected.items():
        if result[key] != value:
            raise RuntimeError(f"M1291 aggregate mismatch: {key}")
    payload = {"experiment": "M1291", "status": "PASS_INTEGRITY_AND_AGGREGATE_AUDIT",
               "result_sha256": sha(RESULT), "freeze_sha256": sha(FREEZE),
               "audit_runner_sha256": sha(Path(__file__)), **expected,
               "limitations": ["Audit checks accounting, public-state reconstruction, legality, and terminal settlement; it does not prove native search correctness.",
                               "Same M1284 public positions as incomplete M1290, with a fresh seed namespace.",
                               "No game outcomes or strength claims."]}
    with AUDIT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, allow_nan=False); f.write("\n")
    print(json.dumps({k: payload[k] for k in ("status", "views", "clusters", "paired_complete",
                                                "root_complete", "continuation_complete",
                                                "direct_terminal_continuations", "confirmed_wdl_misses",
                                                "followup_gate")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
