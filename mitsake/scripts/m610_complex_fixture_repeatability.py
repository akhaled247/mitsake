"""M610: move-disagreement development diagnostic for Macondo helper repeatability."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-608_retry1_fixtures_clean"
FREEZE = EXP / "M-610_retry1_complex_repeatability_freeze.json"
OUT = EXP / "M-610_complex_repeatability_rows.json"
RESULT = EXP / "M-610_complex_repeatability_results.json"
HELPER = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
ORT = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"
PREREG = EXP / "M-610_complex_fixture_repeatability_amendment.md"
SCRIPT = Path(__file__).resolve()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUT.exists() or RESULT.exists():
        raise FileExistsError("refusing to overwrite M609 diagnostic artifacts")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for rel, expected in frozen["sha256"].items():
        if sha(ROOT / rel) != expected:
            raise RuntimeError(f"M609 frozen input changed: {rel}")
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
    truth = json.loads((FIX / "true_leaves.json").read_text(encoding="utf-8"))
    fixtures = [next(row for row in manifest if row["seed"] == seed) for seed in (20270436, 20270438)]
    if [row["seed"] for row in fixtures] != [20270436, 20270438]:
        raise RuntimeError("M610 amended fixture selection changed")
    env = os.environ.copy()
    env.update({
        "MACONDO_DIR": str(MACONDO), "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str(MACONDO / "data"), "MACONDO_ONNXRUNTIME_LIB": str(ORT),
        "MACONDO_BOT_TIMEOUT_SEC": "12", "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3",
        "MACONDO_BOT_SIM_THREADS": "1", "MACONDO_BOT_SEED": SEED,
        "MACONDO_BOT_INFERENCE_BUDGET": "2", "MACONDO_BOT_INFERENCE_SIM_ITERS": "200",
        "MACONDO_BOT_INFERENCE_TAU": "0.05",
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    rows = []
    started = time.monotonic()
    for fixture in fixtures:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIX / f"{stem}.cgp", FIX / f"{stem}.gcg"
        for labelled in (False, True):
            for repeat in range(3):
                call_env = dict(env)
                if labelled:
                    call_env["MACONDO_BOT_TRUE_LEAVE"] = truth[stem]
                else:
                    call_env.pop("MACONDO_BOT_TRUE_LEAVE", None)
                t0 = time.monotonic()
                try:
                    proc = subprocess.run(
                        [str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)],
                        cwd=MACONDO, env=call_env, capture_output=True, text=True, timeout=8,
                    )
                    stdout, stderr, rc, timed_out = proc.stdout, proc.stderr, proc.returncode, False
                except subprocess.TimeoutExpired as exc:
                    stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                    stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                    rc, timed_out = None, True
                parity = next((line for line in stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
                raw = next((line[len("METRICS_JSON:"):] for line in stdout.splitlines()
                            if line.startswith("METRICS_JSON:")), None)
                metrics = json.loads(raw) if raw else None
                play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines()
                             if line.startswith("PLAY:")), None)
                rows.append({
                    "seed": fixture["seed"], "game_index": fixture["game_index"],
                    "labelled": labelled, "repeat": repeat, "return_code": rc,
                    "timed_out": timed_out, "wall_seconds": time.monotonic() - t0,
                    "history_parity": parity, "play": play, "metrics": metrics,
                    "stdout": stdout, "stderr": stderr,
                })
    if len(rows) != 12:
        raise RuntimeError(f"expected 12 calls, got {len(rows)}")
    def comparable(metrics: dict, key: str):
        value = metrics.get(key)
        if key == "inference" and isinstance(value, dict):
            return {name: item for name, item in value.items() if name != "infer_elapsed_nanos"}
        return value

    keys = ("inference", "inferred_racks", "play", "details", "true_leave_score")
    groups = {}
    for seed in (20270436, 20270438):
        group = {}
        for labelled in (False, True):
            subset = [r for r in rows if r["seed"] == seed and r["labelled"] == labelled]
            reference = subset[0].get("metrics") or {}
            group[str(labelled).lower()] = {
                key: sum((comparable(r.get("metrics") or {}, key) == comparable(reference, key)) for r in subset)
                for key in keys if key != "true_leave_score" or labelled
            }
        groups[str(seed)] = group
    summary = {
        "experiment_id": "M-610", "classification": "development_only_repeatability_diagnostic",
        "calls": len(rows), "fixtures": [20270436, 20270438], "repeatability_matches_of_3": groups,
        "all_calls_returned": all(r["return_code"] == 0 and not r["timed_out"] for r in rows),
        "label_hook_inference_parity": all(
            comparable(next(r for r in rows if r["seed"] == seed and not r["labelled"] and r["repeat"] == rep)["metrics"], "inference")
            == comparable(next(r for r in rows if r["seed"] == seed and r["labelled"] and r["repeat"] == rep)["metrics"], "inference")
            for seed in (20270436, 20270438) for rep in range(3)
        ),
        "predictive_or_strength_inference": False,
        "rows_sha256": None, "elapsed_seconds": time.monotonic() - started,
    }
    OUT.write_text(json.dumps({"experiment_id": "M-610", "rows": rows}, indent=2) + "\n", encoding="utf-8")
    summary["rows_sha256"] = sha(OUT)
    RESULT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
