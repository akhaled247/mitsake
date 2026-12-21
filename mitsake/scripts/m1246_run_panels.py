"""Durable, serial M1246 two-arm runner with independent audit gates."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BASE_SEED = 20302511
GAMES = 200


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        import os
        os.fsync(stream.fileno())


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--macondo-dir", type=Path, required=True)
    parser.add_argument("--siu-data-path", type=Path, required=True)
    parser.add_argument("--out-prefix", type=Path, default=EXPERIMENTS / "M1246")
    args = parser.parse_args(argv)
    prefix = args.out_prefix.resolve()
    status_path = prefix.with_name(prefix.name + "_runner_status.json")
    if not args.macondo_dir.is_dir() or not args.siu_data_path.exists():
        parser.error("Macondo directory or SIU data path is missing")
    names = [
        f"{prefix.name}_{arm}_{suffix}"
        for arm in ("control", "candidate")
        for suffix in ("panel.json", "progress.jsonl", "turns.jsonl", "audit.json", "stdout.log", "stderr.log")
    ] + [f"{prefix.name}_{suffix}" for suffix in ("paired_summary.json", "runner_status.json")]
    outputs = [prefix.parent / name for name in names]
    if any(path.exists() for path in outputs):
        parser.error("one or more M1246 output paths already exist; refusing seed replay/overwrite")

    status = {"experiment": "M1246", "stage": "starting", "started_unix_ns": time.time_ns(), "arms": []}
    _write(status_path, status)
    for arm, trials in (("control", 4), ("candidate", 24)):
        stem = prefix.parent / f"{prefix.name}_{arm}"
        panel = stem.with_name(stem.name + "_panel.json")
        progress = stem.with_name(stem.name + "_progress.jsonl")
        turns = stem.with_name(stem.name + "_turns.jsonl")
        audit = stem.with_name(stem.name + "_audit.json")
        stdout_path = stem.with_name(stem.name + "_stdout.log")
        stderr_path = stem.with_name(stem.name + "_stderr.log")
        command = [
            sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"),
            "--base-seed", str(BASE_SEED), "--games", str(GAMES),
            "--seat-swap-pairs", "--preserve-agent-racks",
            "--macondo-dir", str(args.macondo_dir.resolve()),
            "--macondo-exe", str((args.macondo_dir.resolve() / "macondo-zig.exe")),
            "--siu-data-path", str(args.siu_data_path.resolve()),
            "--macondo-opponent", "macondo-zig-auto",
            "--opponent-version", "MacondoZig-v1.0.8;exe-sha256=3bd4846d97021063702eb89135e17825afddbf712d29bd9d8c8f3943decf4b28;nwl23-kwg-sha256=3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba;SIU-0.3;go-auto;threads=1;movetime-ms=1000;hard-stop-ms=1000;stop-reserve-ms=20",
            "--siu-threads", "1", "--siu-movetime-ms", "1000",
            "--search-workers", "1", "--search-total-decision-deadline-ms", "1000",
            "--search-cooperative-movegen-deadline", "--search-warmup-native",
            "--search-candidates", "6", "--search-trials", str(trials),
            "--search-rollout-depth", "1", "--search-rollout-utility", "legacy",
            "--search-reply-eval", "max_score", "--lexicon", str(ROOT / "lexicons" / "nwl23.txt"),
            "--experiment-id", "M1246", "--json-out", str(panel),
            "--progress-jsonl-out", str(progress), "--turn-jsonl-out", str(turns),
        ]
        arm_status = {"arm": arm, "trials": trials, "command": command, "stage": "running", "started_unix_ns": time.time_ns()}
        status["arms"].append(arm_status)
        status["stage"] = f"{arm}_running"
        _write(status_path, status)
        with stdout_path.open("x", encoding="utf-8") as out, stderr_path.open("x", encoding="utf-8") as err:
            proc = subprocess.run(command, cwd=ROOT, stdout=out, stderr=err, check=False)
        arm_status["panel_exit_code"] = proc.returncode
        arm_status["ended_unix_ns"] = time.time_ns()
        if proc.returncode != 0 or not panel.exists():
            arm_status["stage"] = "panel_failed"
            status["stage"] = "integrity_failed_no_inference"
            _write(status_path, status)
            return 2
        audit_cmd = [sys.executable, str(ROOT / "scripts" / "m1246_trial_strength_audit.py"),
                     "--panel", str(panel), "--progress", str(progress), "--turns", str(turns),
                     "--out", str(audit), "--expected-trials", str(trials)]
        with stdout_path.open("a", encoding="utf-8") as out, stderr_path.open("a", encoding="utf-8") as err:
            audit_proc = subprocess.run(audit_cmd, cwd=ROOT, stdout=out, stderr=err, check=False)
        arm_status["audit_exit_code"] = audit_proc.returncode
        arm_status["audit_sha256"] = _sha(audit) if audit.exists() else None
        if audit_proc.returncode != 0:
            arm_status["stage"] = "audit_failed"
            status["stage"] = "integrity_failed_no_inference"
            _write(status_path, status)
            return 2
        arm_status["stage"] = "integrity_pass"
        _write(status_path, status)

    control_path = prefix.with_name(prefix.name + "_control_audit.json")
    candidate_path = prefix.with_name(prefix.name + "_candidate_audit.json")
    control = json.loads(control_path.read_text(encoding="utf-8"))
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    if not control.get("strength_inference_permitted") or not candidate.get("strength_inference_permitted"):
        status["stage"] = "integrity_failed_no_inference"
        _write(status_path, status)
        return 2
    import numpy as np
    control_mp = np.asarray(control["cluster_match_points"], dtype=float)
    candidate_mp = np.asarray(candidate["cluster_match_points"], dtype=float)
    delta = candidate_mp - control_mp
    rng = np.random.default_rng(124603001)
    draws = rng.integers(0, len(delta), size=(20_000, len(delta)))
    ci = np.quantile(delta[draws].mean(axis=1), [0.025, 0.975], method="linear").tolist()
    summary = {
        "experiment": "M1246", "stage": "paired_strength_summary_complete",
        "clusters": len(delta), "games_per_arm": GAMES,
        "control_match_point_rate": control["match_point_rate"],
        "candidate_match_point_rate": candidate["match_point_rate"],
        "candidate_minus_control_match_point_delta": float(delta.mean()),
        "paired_cluster_bootstrap_95ci": [float(x) for x in ci],
        "bootstrap_resamples": 20_000, "bootstrap_seed": 124603001,
        "advance_gate_passed": bool(delta.mean() >= 0.025 and ci[0] > 0.0),
        "control_audit_sha256": _sha(control_path), "candidate_audit_sha256": _sha(candidate_path),
    }
    _write(prefix.with_name(prefix.name + "_paired_summary.json"), summary)
    status["stage"] = summary["stage"]
    status["ended_unix_ns"] = time.time_ns()
    _write(status_path, status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
