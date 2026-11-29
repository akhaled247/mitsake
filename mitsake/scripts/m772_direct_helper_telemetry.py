from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-539_fixtures"
HELPER = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9.exe"
MACONDO_DIR = ROOT / ".tools" / "macondo-v0.13.9"
TRACE_ENV = "MITSAKE_MACONDO_HELPER_TRACE_JSONL"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest_text(value: str | None) -> str:
    return hashlib.sha256((value or "").encode()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--freeze", type=Path, required=True)
    args = ap.parse_args()
    if not args.execute:
        raise SystemExit("refusing collection without --execute")
    if args.out.exists():
        raise SystemExit(f"refusing to overwrite {args.out}")
    freeze = json.loads(args.freeze.read_text(encoding="utf-8"))
    for rel, expected in freeze["source_hashes"].items():
        actual = sha(ROOT / rel)
        if actual != expected:
            raise SystemExit(f"frozen hash mismatch: {rel}")
    fixtures = [FIXTURES / f"seed{20269678+i}_game{i}.cgp" for i in range(5)]
    original_run = subprocess.run
    sys.path.insert(0, str(ROOT / "mitsake"))
    import scrabble_engine.macondo_client as client

    started = time.perf_counter()
    observations = []
    for index, fixture in enumerate(fixtures):
        cgp = fixture.read_text(encoding="utf-8").strip()
        os.environ["MACONDO_CGP_BOT_MASTER_SEED"] = "77" * 32
        os.environ.pop("MACONDO_BOT_SEED", None)
        captured = {}

        def capture_run(*a, **kw):
            result = original_run(*a, **kw)
            captured.update(
                returncode=result.returncode,
                stdout_sha256=digest_text(result.stdout),
                stderr_sha256=digest_text(result.stderr),
            )
            return result

        client.subprocess.run = capture_run
        try:
            off_plays = client.macondo_bot_play(
                cgp, bot_code="SIMMING_BOT", cgp_bot_exe=HELPER,
                macondo_data_dir=MACONDO_DIR, timeout=90.0,
            )
        finally:
            client.subprocess.run = original_run
        trace_path = args.out.parent / f"M-772-call-{index}.jsonl"
        if trace_path.exists():
            raise SystemExit(f"refusing to overwrite {trace_path}")
        os.environ[TRACE_ENV] = str(trace_path)
        try:
            on_plays = client.macondo_bot_play(
                cgp, bot_code="SIMMING_BOT", cgp_bot_exe=HELPER,
                macondo_data_dir=MACONDO_DIR, timeout=90.0,
            )
        finally:
            os.environ.pop(TRACE_ENV, None)
        row = json.loads(trace_path.read_text(encoding="utf-8").splitlines()[0])
        match = (
            off_plays == on_plays
            and row["returncode"] == captured["returncode"] == 0
            and row["stdout_sha256"] == captured["stdout_sha256"]
            and row["stderr_sha256"] == captured["stderr_sha256"]
            and row["timed_out"] is False
            and row["pid"] > 0
            and row["exit_filetime_100ns"] >= row["create_filetime_100ns"]
            and row["kernel_cpu_seconds"] >= 0
            and row["user_cpu_seconds"] >= 0
        )
        observations.append({"fixture": fixture.name, "pass": match,
                            "plays": off_plays, "trace": row})

    # Match subprocess.run timeout behavior and verify its direct-trace counterpart.
    child = [sys.executable, "-c", "import time; time.sleep(5)"]
    timeout = 0.2
    timeout_rows = []
    for traced in (False, True):
        trace_path = args.out.parent / f"M-772-timeout-{int(traced)}.jsonl"
        if trace_path.exists():
            raise SystemExit(f"refusing to overwrite {trace_path}")
        try:
            if traced:
                client._run_traced_helper(child, cwd=ROOT, env=os.environ.copy(),
                                          timeout=timeout, trace_path=str(trace_path))
            else:
                original_run(child, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            timeout_rows.append({"traced": traced, "exception": type(exc).__name__,
                                 "cmd": exc.cmd, "timeout": exc.timeout})
        else:
            timeout_rows.append({"traced": traced, "exception": None})
    timeout_record = json.loads((args.out.parent / "M-772-timeout-1.jsonl").read_text(encoding="utf-8").splitlines()[0])
    timeout_pass = (
        len(timeout_rows) == 2
        and all(x["exception"] == "TimeoutExpired" and x["timeout"] == timeout for x in timeout_rows)
        and timeout_rows[0]["cmd"] == timeout_rows[1]["cmd"]
        and timeout_record["timed_out"] is True
        and timeout_record["pid"] > 0
    )
    result = {
        "experiment_id": "M-772", "fixture_count": len(observations),
        "fixture_pass_count": sum(x["pass"] for x in observations),
        "fixtures": observations, "timeout_rows": timeout_rows,
        "timeout_pass": timeout_pass, "elapsed_seconds": time.perf_counter() - started,
        "status": "PASS" if all(x["pass"] for x in observations) and timeout_pass else "FAIL",
        "source_freeze": str(args.freeze),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("experiment_id", "fixture_count", "fixture_pass_count", "timeout_pass", "elapsed_seconds", "status")}, indent=2))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
