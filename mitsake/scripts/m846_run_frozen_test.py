"""Run the already-built M846 unit-test binary under the M841 parent watchdog."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WATCHDOG_PATH = ROOT / "mitsake" / "scripts" / "m841_process_watchdog.py"
WATCHDOG_SPEC = importlib.util.spec_from_file_location("m841_process_watchdog", WATCHDOG_PATH)
if WATCHDOG_SPEC is None or WATCHDOG_SPEC.loader is None:
    raise RuntimeError("cannot load the frozen M841 watchdog implementation")
WATCHDOG_MODULE = importlib.util.module_from_spec(WATCHDOG_SPEC)
WATCHDOG_SPEC.loader.exec_module(WATCHDOG_MODULE)
supervise = WATCHDOG_MODULE.supervise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-binary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=120.0)
    parser.add_argument("--python-home", type=Path)
    args = parser.parse_args()

    if args.python_home is not None:
        os.environ["PYTHONHOME"] = str(args.python_home.resolve(strict=True))
    binary = args.test_binary.resolve(strict=True)
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    result = supervise(
        [str(binary), "endgame::tests::m846_main_diagonal_transpose_preserves_rules_and_exact_values", "--exact", "--nocapture"],
        cwd=ROOT / "mitsake" / "scrabble_native",
        log_dir=args.output_dir,
        timeout_seconds=args.timeout_seconds,
    )
    result.update(
        {
            "experiment_id": "M-846",
            "test_binary": str(binary),
            "test_binary_sha256": digest,
            "python_home": os.environ.get("PYTHONHOME"),
            "command_tail": [
                "endgame::tests::m846_main_diagonal_transpose_preserves_rules_and_exact_values",
                "--exact",
                "--nocapture",
            ],
            "seedless": True,
            "macondo_invocations": 0,
            "external_or_cloud_lexicon": False,
        }
    )
    output = args.output_dir / "result.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["timed_out"] or result["exit_code"] != 0:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
