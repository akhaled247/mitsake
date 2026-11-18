"""Create and freeze M692 predictions from public cohort rows only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ENGINE))
COHORT = EXP / "M-692_public_cohort.json"
IMPLEMENTATION_FREEZE = EXP / "M-692_implementation_freeze.json"
OUT = EXP / "M-692_predictions.json"
FREEZE = EXP / "M-692_prediction_freeze.json"
EXACT_WATCHDOG_SECONDS = 2.0
PARTICLE_WATCHDOG_SECONDS = 2.0
EXACT_LIMIT_MS = 1200.0
PARTICLE_LIMIT_MS = 500.0
MIN_GROUPS = 20


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _verify_implementation() -> dict:
    frozen = json.loads(IMPLEMENTATION_FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["source_sha256"].items():
        path = ROOT / relative
        if not path.is_file() or _sha(path.read_bytes()) != expected:
            raise RuntimeError(f"M692 implementation freeze mismatch: {relative}")
    native = Path(frozen["native_extension"]["path"])
    if not native.is_file() or _sha(native.read_bytes()) != frozen["native_extension"]["sha256"]:
        raise RuntimeError("M692 loaded native extension differs from freeze")
    return frozen


def _run_arm(row: dict, arm: str, watchdog: float, registered_limit_ms: float,
             row_path: Path) -> dict:
    command = [sys.executable, str(ENGINE / "scripts/m692_prediction_worker.py"),
               str(row_path), arm]
    started = time.perf_counter()
    try:
        result = subprocess.run(command, cwd=ENGINE, capture_output=True,
                                timeout=watchdog, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return {"arm": arm, "status": "TIMEOUT",
                "parent_elapsed_ms": (time.perf_counter() - started) * 1000.0,
                "probabilities": None}
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stdout = result.stdout.decode("utf-8", errors="replace")
    if result.returncode:
        return {"arm": arm, "status": "ERROR", "parent_elapsed_ms": elapsed_ms,
                "stderr_sha256": _sha(result.stderr), "probabilities": None}
    try:
        payload = json.loads(stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"M692 {arm} worker emitted invalid JSON") from exc
    expected_id = f"{row['source_seed']}:{row['turn_index']}:{row['observer_seat']}"
    if payload.get("state_id") != expected_id or payload.get("arm") != arm:
        raise RuntimeError("M692 predictor worker returned mismatched identity")
    finished = float(payload["elapsed_ms"]) <= registered_limit_ms
    return {"arm": arm, "status": "PASS" if finished else "LIMIT_EXCEEDED",
            "parent_elapsed_ms": elapsed_ms, "elapsed_ms": payload["elapsed_ms"],
            "probabilities": payload["probabilities"] if finished else None,
            "diagnostics": payload["diagnostics"]}


def main() -> None:
    if OUT.exists() or FREEZE.exists():
        raise FileExistsError("refusing to overwrite M692 one-shot prediction artifacts")
    implementation = _verify_implementation()
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    raw = dict(cohort)
    recorded = raw.pop("collection_sha256", None)
    actual = _sha(json.dumps(raw, sort_keys=True, separators=(",", ":")).encode())
    if recorded != actual or not cohort.get("complete") or len(cohort.get("rows", [])) < MIN_GROUPS:
        raise RuntimeError("M692 public cohort integrity/group floor failed")
    from scrabble_engine.m692_public_data import assert_public_row, public_transition_hash
    predictions = []
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="m692_public_predict_") as temp:
        for index, row in enumerate(cohort["rows"]):
            assert_public_row(row)
            if public_transition_hash(row) != row.get("root_sha256"):
                raise RuntimeError("M692 public transition hash mismatch")
            row_path = Path(temp) / f"state_{index:03d}.json"
            row_path.write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
            exact = _run_arm(row, "exact", EXACT_WATCHDOG_SECONDS,
                             EXACT_LIMIT_MS, row_path)
            particle = _run_arm(row, "particle", PARTICLE_WATCHDOG_SECONDS,
                                PARTICLE_LIMIT_MS, row_path)
            predictions.append({
                "state_id": f"{row['source_seed']}:{row['turn_index']}:{row['observer_seat']}",
                "source_seed": row["source_seed"], "turn_index": row["turn_index"],
                "observer_seat": row["observer_seat"], "exact": exact,
                "particle": particle,
                "uniform": [float(row["current_view"]["unseen"].get(token, 0)) /
                            sum(row["current_view"]["unseen"].values())
                            for token in tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")],
            })
    exact_pass = sum(row["exact"]["status"] == "PASS" for row in predictions)
    particle_pass = sum(row["particle"]["status"] == "PASS" for row in predictions)
    payload = {
        "experiment": "M692", "kind": "label-blind exact/particle/uniform predictions",
        "status": "PREDICTIONS_FROZEN",
        "public_cohort_sha256": recorded,
        "implementation_freeze_sha256": implementation["freeze_sha256"],
        "state_count": len(predictions), "exact_completed": exact_pass,
        "particle_completed": particle_pass,
        "complete_pair_count": sum(
            row["exact"]["status"] == row["particle"]["status"] == "PASS"
            for row in predictions
        ),
        "predictions": predictions,
        "hidden_labels_or_rack_contents_read": False,
        "elapsed_seconds": time.perf_counter() - started,
    }
    payload["predictions_sha256"] = _sha(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    )
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    freeze = {
        "experiment": "M692", "kind": "pre-label prediction freeze",
        "public_cohort_sha256": recorded,
        "implementation_freeze_sha256": implementation["freeze_sha256"],
        "predictions_file_sha256": _sha(OUT.read_bytes()),
        "predictions_sha256": payload["predictions_sha256"],
        "state_count": len(predictions),
        "label_release_authorized_by_artifact_order": True,
    }
    freeze["freeze_sha256"] = _sha(json.dumps(
        freeze, sort_keys=True, separators=(",", ":")).encode())
    FREEZE.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items()
                      if key != "predictions"} | {"prediction_freeze_sha256": freeze["freeze_sha256"]},
                     indent=2))


if __name__ == "__main__":
    main()
