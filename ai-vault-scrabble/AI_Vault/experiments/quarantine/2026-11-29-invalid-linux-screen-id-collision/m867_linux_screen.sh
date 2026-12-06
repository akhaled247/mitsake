#!/usr/bin/env bash
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
workspace_root=$(cd "$repo_root/.." && pwd)
experiments="$workspace_root/ai-vault-scrabble/AI_Vault/experiments"
experiment_dir="$experiments/M-867_data"
reservation="$experiments/M-867_seed_reservation.json"
seed=20297487

if [[ -e "$experiment_dir/control" || -e "$experiment_dir/treatment" ]]; then
  printf 'M865 arm output already exists; refusing to overwrite\n' >&2
  exit 2
fi
python_bin="$workspace_root/.venv/bin/python"
macondo_dir="$workspace_root/.tools/macondo-v0.13.9"
helper="$workspace_root/.tools/macondo-cgp-bot-linux"
if [[ ! -x "$python_bin" || ! -x "$helper" || ! -d "$macondo_dir/data" ]]; then
  printf 'Python, Linux helper, or Macondo data missing\n' >&2
  exit 2
fi

"$python_bin" - "$reservation" "$experiments/M-867_source_freeze.json" "$workspace_root" <<'PY'
import hashlib
import json
import sys
from pathlib import Path
import importlib.util
reservation_path, freeze_path, root = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
reservation = json.loads(reservation_path.read_text())
if reservation.get("status") != "RESERVED_NOT_INVOKED":
    raise SystemExit("M865 seed is not reserved and unused")
inputs = [
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m865_linux_screen.sh",
    "mitsake/scrabble_native/Cargo.lock",
]
repo = root / "mitsake"
hashes = {name: hashlib.sha256((repo / name.removeprefix("mitsake/")).read_bytes()).hexdigest() for name in inputs}
artifacts = {
    "macondo_helper": root / ".tools/macondo-cgp-bot-linux",
    "native_extension": Path(importlib.util.find_spec("scrabble_native.scrabble_native").origin).resolve(),
    "nwl23_kwg": root / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    "nwl23_klv2": root / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
}
hashes.update({name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in artifacts.items()})
payload = {"experiment_id": "M-867", "protocol": "single-cluster feasibility only", "source_hashes": hashes}
if freeze_path.exists():
    if json.loads(freeze_path.read_text()) != payload:
        raise SystemExit("M865 source freeze mismatch; refusing rerun")
else:
    freeze_path.write_text(json.dumps(payload, indent=2) + "\n")
PY

"$python_bin" - "$reservation" <<'PY'
import json, sys
from pathlib import Path
path=Path(sys.argv[1])
row=json.loads(path.read_text())
row["status"]="IN_PROGRESS"
path.write_text(json.dumps(row,indent=2)+"\n")
PY

export SCRABBLE_ENGINE=rust
export MITSAKE_SEARCH_PARALLEL_WORKERS=16
export MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS=0
export MACONDO_CGP_BOT_EXE="$helper"
export MACONDO_CGP_BOT_TIMEOUT_SIM=600
export MACONDO_BOT_SIM_THREADS=16
export MACONDO_BOT_MASTER_SEED=74bed1dce765a945fc984a14eadff8f0c041224d64286db135b88340f14c7362

run_arm() {
  local arm="$1"
  shift
  local out="$experiment_dir/$arm"
  mkdir -p "$out"
  export MITSAKE_MACONDO_HELPER_TRACE_JSONL="$out/helper-trace.jsonl"
  timeout --signal=TERM --kill-after=10s 1900s "$python_bin" "$repo_root/scripts/ex043_macondo_panel.py" \
    --base-seed "$seed" --games 2 --seat-swap-pairs --preserve-agent-racks \
    --macondo-dir "$macondo_dir" --macondo-opponent macondo-simming \
    --experiment-id "M-867-$arm" --search-trials 16 --search-candidates 12 \
    --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 \
    --search-candidate-pool equity_score_union --search-parallel-rollouts \
    --search-depth2-objective spread --json-out "$out/panel.json" \
    --turn-jsonl-out "$out/turns.jsonl" "$@" >"$out/stdout.log" 2>"$out/stderr.log"
}

run_arm control
run_arm treatment --search-adaptive-late-game-depth --search-adaptive-late-game-depth-plies 6
"$python_bin" - "$reservation" <<'PY'
import json, sys
from pathlib import Path
path=Path(sys.argv[1])
row=json.loads(path.read_text())
row["status"]="COMPLETE"
path.write_text(json.dumps(row,indent=2)+"\n")
PY

