from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
WALL_CAP_SECONDS = 4 * 60 * 60


def main() -> None:
    frozen = json.loads((EXP / "M-601_implementation_freeze.json").read_text(encoding="utf-8"))
    if frozen.get("status") != "PRE_RUN_IMPLEMENTATION_FREEZE":
        raise SystemExit("M601 freeze is not in the pre-run state")
    failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            failures.append(item["path"])
    if failures:
        raise SystemExit(f"M601 frozen source/input hash mismatch: {failures}")
    env = os.environ.copy()
    env.update({key: str(value) for key, value in frozen["environment"].items()})
    started = time.monotonic()
    for arm in ("control", "treatment"):
        remaining = WALL_CAP_SECONDS - (time.monotonic() - started)
        if remaining <= 0:
            raise SystemExit("M601 four-hour cap exhausted; retire seed block")
        with (EXP / f"M-601_{arm}_panel.log").open("w", encoding="utf-8", newline="") as log:
            try:
                result = subprocess.run(
                    frozen["commands"][arm], cwd=ROOT, env=env, stdout=log,
                    stderr=subprocess.STDOUT, timeout=remaining, check=False,
                )
            except subprocess.TimeoutExpired as error:
                raise SystemExit(f"M601 {arm} exceeded wall cap; retire seeds") from error
        if result.returncode:
            raise SystemExit(f"M601 {arm} exited {result.returncode}; retire seeds and do not analyze")
    print(json.dumps({"both_arms_completed": True, "wall_seconds": time.monotonic() - started}, indent=2))


if __name__ == "__main__":
    main()
