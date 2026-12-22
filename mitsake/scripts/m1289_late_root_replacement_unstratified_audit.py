from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1286_audited_game_loss_decision_diagnostic as prior
import m1289_late_root_replacement_unstratified as runner
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.native_bridge import native_rank_search_candidates

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RESULT = EXP / "M1289_late_root_replacement_unstratified.json"
AUDIT = EXP / "M1289_late_root_replacement_unstratified_audit.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    if result.get("status") != "COMPLETE_UNSTRATIFIED_DEVELOPMENT_SCREEN":
        raise RuntimeError("M1289 result status mismatch")
    if sha(runner.SOURCE) != result["source_sha256"] or sha(runner.PREREG) != result["preregistration_sha256"]:
        raise RuntimeError("M1289 source/prereg hash mismatch")
    if sha(Path(runner.__file__)) != result["runner_sha256"]:
        raise RuntimeError("M1289 runner hash mismatch")
    binary = Path(result["native_binary_path"])
    if sha(binary) != result["native_binary_sha256"]:
        raise RuntimeError("M1289 native binary hash mismatch")
    selected = runner.selected_rows()
    if [int(x["cluster"]) for x in selected] != list(map(int, result["selected_clusters"])):
        raise RuntimeError("M1289 selected cohort mismatch")
    lexicon = prior.get_cached_lexicon(str(prior.default_lexicon_path()))
    audited = []
    for item, stored in zip(selected, result["rows"], strict=True):
        if int(item["cluster"]) != int(stored["cluster"]):
            raise RuntimeError("M1289 row ordering mismatch")
        view = prior.codec.parse_view(item["row"]["public_view_before"], lexicon)
        legal = prior.generate_plays(view.board, view.rack, view.lexicon)
        py_candidate = _rank_search_candidates(legal, view, candidates=6,
                                               candidate_pool="late_score_replacement")
        rust_candidate = native_rank_search_candidates(view, candidates=6,
                                                       candidate_pool="late_score_replacement")
        if [runner.mid(x) for x in py_candidate] != [runner.mid(x) for x in rust_candidate]:
            raise RuntimeError(f"M1289 Python/Rust parity mismatch cluster={item['cluster']}")
        if [runner.mid(x) for x in py_candidate] != stored["candidate_root_ids"]:
            raise RuntimeError(f"M1289 candidate support mismatch cluster={item['cluster']}")
        if len(stored["equity_root_ids"]) != 6 or len(set(stored["equity_root_ids"])) != 6:
            raise RuntimeError("M1289 equity root width/uniqueness mismatch")
        d = stored["d2_reference_by_root"]
        if not set(stored["equity_root_ids"] + stored["candidate_root_ids"]).issubset(d):
            raise RuntimeError("M1289 reference omitted an evaluated root")
        if any(len(stored[key]) != 16 for key in ("control_choices", "candidate_choices", "control_ms",
                                                   "candidate_ms", "control_completed_trials",
                                                   "candidate_completed_trials")):
            raise RuntimeError("M1289 choice/timing/work count mismatch")
        if any(x != 24 for x in stored["control_completed_trials"] + stored["candidate_completed_trials"]):
            raise RuntimeError("M1289 incomplete work recorded as valid")
        if any(a not in d for a in stored["control_choices"] + stored["candidate_choices"]):
            raise RuntimeError("M1289 choice outside recorded reference support")
        union_best = max(d.values())
        control = statistics.fmean(union_best - float(d[a]) for a in stored["control_choices"])
        candidate = statistics.fmean(union_best - float(d[a]) for a in stored["candidate_choices"])
        if abs(control - float(stored["control_regret"])) > 1e-10 or abs(
            candidate - float(stored["candidate_regret"])
        ) > 1e-10:
            raise RuntimeError("M1289 stored regret mismatch")
        moved = sum(a != b for a, b in zip(stored["control_choices"], stored["candidate_choices"], strict=True)) / 16
        if abs(moved - float(stored["changed_choice_rate"])) > 1e-12:
            raise RuntimeError("M1289 changed-choice rate mismatch")
        ref = prior.values_for_position(item, lexicon, runner.SEED, reps=1)
        if set(ref["root_ids"]) != set(d):
            raise RuntimeError("M1289 rederived reference root set mismatch")
        ref_d2 = dict(zip(ref["root_ids"], ref["d2_means"], strict=True))
        if any(abs(float(d[k]) - float(ref_d2[k])) > 1e-10 for k in d):
            raise RuntimeError("M1289 deterministic world/reference replay mismatch")
        audited.append({"cluster": int(item["cluster"]), "root_ids": ref["root_ids"],
                        "d1_values_by_world": ref["d1_values_by_world"],
                        "d2_values_by_world": ref["d2_values_by_world"],
                        "d1_means": ref["d1_means"], "d2_means": ref["d2_means"],
                        "four_trial_world_schedules": ref["four_trial_world_schedules"],
                        "control_regret_recomputed": control,
                        "candidate_regret_recomputed": candidate})
    diffs = [float(x["control_regret"]) - float(x["candidate_regret"]) for x in result["rows"]]
    point = statistics.fmean(diffs)
    rng = random.Random(128909042)
    samples = sorted(statistics.fmean(diffs[rng.randrange(len(diffs))] for _ in diffs) for _ in range(20_000))
    ci = [samples[499], samples[19_499]]
    if abs(point - float(result["control_minus_candidate_mean_regret"])) > 1e-10 or any(
        abs(a - float(b)) > 1e-10 for a, b in zip(ci, result["cluster_bootstrap_ci95"], strict=True)
    ):
        raise RuntimeError("M1289 primary statistic/bootstrap mismatch")
    if result["pass"] != (point >= 0.5 and ci[0] > 0):
        raise RuntimeError("M1289 decision gate mismatch")
    payload = {"experiment": "M1289", "status": "PASS_INDEPENDENT_DETERMINISTIC_REPLAY",
               "result_sha256": sha(RESULT), "audit_runner_sha256": sha(Path(__file__)),
               "recomputed_cluster_count": len(audited), "recomputed_value_matrices": audited,
               "recomputed_effect": point, "recomputed_ci95": ci,
               "changed_choice_rate": result["mean_changed_choice_rate"],
               "gate_pass": result["pass"],
               "limitations": ["Replay reuses the preregistered deterministic common-world namespace for audit.",
                               "M1284 development positions only; no outcome labels used in the screen.",
                               "D2 legacy remains a policy-dependent proxy."]}
    with AUDIT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, allow_nan=False); f.write("\n")
    print(json.dumps({k: payload[k] for k in ("status", "recomputed_cluster_count", "recomputed_effect",
                                                "recomputed_ci95", "changed_choice_rate", "gate_pass")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
