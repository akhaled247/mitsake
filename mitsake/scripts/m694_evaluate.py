"""Evaluate frozen M694 training choices on fresh paired hidden worlds."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ENGINE))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_artifacts() -> tuple[dict, dict]:
    impl_path = EXP / "M-694_implementation_freeze_retry1.json"
    impl = json.loads(impl_path.read_text(encoding="utf-8"))
    body = dict(impl)
    recorded = body.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != recorded:
        raise RuntimeError("M694 implementation freeze checksum mismatch")
    for item in impl["frozen_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or digest(path) != item["sha256"]:
            raise RuntimeError(f"M694 frozen source changed: {item['path']}")
    choices_path = EXP / "M-694_training_choices_freeze.json"
    choices = json.loads(choices_path.read_text(encoding="utf-8"))
    ch = dict(choices)
    chash = ch.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(ch, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != chash:
        raise RuntimeError("M694 training choices freeze checksum mismatch")
    expected_training = {
        stage: digest(EXP / f"M-694_{stage}_training.json") for stage in ("development", "heldout")
    }
    for stage in expected_training:
        if choices["input_hashes"][stage]["training_results_sha256"] != expected_training[stage]:
            raise RuntimeError(f"M694 {stage} training changed after choices freeze")
        cohort_path = EXP / f"M-694_{stage}_cohort.json"
        cohort_freeze_path = EXP / f"M-694_{stage}_cohort_freeze.json"
        if (choices["input_hashes"][stage]["cohort_sha256"] != digest(cohort_path)
                or choices["input_hashes"][stage]["cohort_freeze_sha256"] != digest(cohort_freeze_path)):
            raise RuntimeError(f"M694 {stage} public cohort changed after choices freeze")
    return impl, choices


def child(stage: str, index: int) -> None:
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m683_protocol import action_from_record
    from scrabble_engine.m683_rollout import top_equity_support
    from scrabble_engine.m694_decision_value import evaluate_both_arms

    _, choices = verify_artifacts()
    cohort = json.loads((EXP / f"M-694_{stage}_cohort.json").read_text(encoding="utf-8"))
    frozen_rows = choices["choices"][stage]
    choice = frozen_rows[index]
    row = next(r for r in cohort["roots"] if
               r["source_seed"] == choice["source_seed"] and r["turn_index"] == choice["turn_index"])
    if row["public_root_sha256"] != choice["public_root_sha256"]:
        raise RuntimeError("M694 evaluation root does not match frozen choice")
    lexicon = get_cached_lexicon(str(ROOT / "mitsake/lexicons/nwl23.txt"))
    template = public_state_to_template(row["public_state"], lexicon)
    actions = top_equity_support(template, count=4)
    if len(actions) != 4:
        raise RuntimeError("M694 evaluation root support changed")
    treatment_indices = [r["selected_root_index"] for r in choice["treatment"]]
    control_indices = [r["selected_root_index"] for r in choice["control"]]
    root_id = f"M694-eval:{stage}:{choice['source_seed']}:{choice['turn_index']}"
    treatment, control = evaluate_both_arms(
        template, actions, treatment_indices, control_indices,
        root_player=int(row["public_state"]["player"]), root_id=root_id,
        repetitions=5, worlds_per_repetition=256,
    )
    print(json.dumps({
        "experiment": "M694", "stage": stage,
        "source_seed": choice["source_seed"], "turn_index": choice["turn_index"],
        "public_root_sha256": choice["public_root_sha256"],
        "treatment": treatment, "control": control,
        "worlds_shared_between_arms": True,
        "hidden_rack_or_bag_order_persisted": False,
        "complete": True,
    }, sort_keys=True), flush=True)


def _validate(payload: dict, expected: dict, stage: str) -> None:
    for name in ("experiment", "stage", "source_seed", "turn_index", "public_root_sha256"):
        want = "M694" if name == "experiment" else stage if name == "stage" else expected[name]
        if payload.get(name) != want:
            raise RuntimeError(f"M694 evaluation identity mismatch: {name}")
    if payload.get("complete") is not True or payload.get("hidden_rack_or_bag_order_persisted") is not False:
        raise RuntimeError("M694 evaluation incomplete or hidden state leaked")
    for arm in ("treatment", "control"):
        rows = payload.get(arm, [])
        if len(rows) != 5 or any(r.get("world_count") != 256 or len(r.get("world_seeds", [])) != 256 for r in rows):
            raise RuntimeError(f"M694 {arm} heldout world budget mismatch")
    for index in range(5):
        if payload["treatment"][index]["world_seeds"] != payload["control"][index]["world_seeds"]:
            raise RuntimeError("M694 evaluation arms did not use common worlds")
    seeds = [seed for row in payload["treatment"] for seed in row["world_seeds"]]
    if len(seeds) != len(set(seeds)):
        raise RuntimeError("M694 evaluation reused heldout worlds across policy repetitions")


def run(stage: str) -> None:
    if stage not in {"development", "heldout"}:
        raise SystemExit("stage must be development or heldout")
    _, choices = verify_artifacts()
    output = EXP / f"M-694_{stage}_evaluation.json"
    if output.exists():
        raise FileExistsError(output)
    frozen = choices["choices"][stage]
    results = []
    common = {
        "experiment": "M694", "stage": stage,
        "implementation_freeze_sha256": digest(EXP / "M-694_implementation_freeze_retry1.json"),
        "choices_freeze_sha256": digest(EXP / "M-694_training_choices_freeze.json"),
        "worlds_per_policy_repetition": 256,
    }
    temp = output.with_suffix(".json.tmp")
    temp.write_text(json.dumps({**common, "complete": False, "results": []}, indent=2), encoding="utf-8")
    from scrabble_engine.m683_runtime import run_bounded_worker
    for index, choice in enumerate(frozen):
        expected = {"source_seed": choice["source_seed"],
                    "turn_index": choice["turn_index"],
                    "public_root_sha256": choice["public_root_sha256"]}
        log = EXP / f"M-694_{stage}_eval_root{index:02d}.log"
        status = EXP / f"M-694_{stage}_eval_root{index:02d}_status.json"
        record = {**expected, "status": "RUNNING"}
        try:
            result = run_bounded_worker(
                [sys.executable, str(Path(__file__).resolve()), "--worker", stage, str(index)],
                timeout_seconds=180, cwd=ENGINE, log_path=log, status_path=status,
                memory_limit_bytes=2 * 1024**3,
            )
            record["worker"] = {"status": result["status"],
                                "worker_exited": result["worker_exited"],
                                "elapsed_seconds": result["elapsed_seconds"],
                                "log_sha256": result.get("log_sha256"),
                                "status_sha256": digest(status)}
            if result["status"] != "COMPLETE" or result["worker_exited"] is not True:
                record["status"] = f"WORKER_{result['status']}"
            else:
                lines = [line for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
                parsed = json.loads(lines[-1]) if lines else {}
                _validate(parsed, expected, stage)
                record["status"] = "COMPLETE"
                record["evaluation"] = parsed
        except Exception as exc:
            record["status"] = "INTEGRITY_FAILURE"
            record["failure_type"] = type(exc).__name__
        results.append(record)
        temp.write_text(json.dumps({**common, "complete": False, "results": results},
                                   sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(output)
        print(json.dumps({"stage": stage, "root_index": index,
                          "source_seed": choice["source_seed"],
                          "status": record["status"]}, sort_keys=True), flush=True)
    payload = {**common, "complete": len(results) == len(frozen)
               and all(r["status"] == "COMPLETE" for r in results),
               "complete_roots": sum(r["status"] == "COMPLETE" for r in results),
               "attempted_roots": len(results), "results": results}
    output.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": stage, "complete_roots": payload["complete_roots"],
                      "attempted_roots": payload["attempted_roots"]}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        child(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) == 2:
        run(sys.argv[1])
    else:
        raise SystemExit("usage: m694_evaluate.py development|heldout")
