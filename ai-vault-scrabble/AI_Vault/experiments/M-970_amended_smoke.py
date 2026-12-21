"""One-shot M-970 97000002 smoke; read only integrity/provenance fields."""

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
WORKTREE = Path(r"C:\GitHub\scrabble-wt-m970-rackout-macondo")
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
MANIFEST = EXP / "M-970_candidate_freeze_manifest.json"
PREFIX = EXP / "M-970_amended_smoke_97000002"
PANEL = Path(str(PREFIX) + "_panel.json")
TRACE = Path(str(PREFIX) + "_trace.jsonl")
OUT = Path(str(PREFIX) + "_stdout.log")
ERR = Path(str(PREFIX) + "_stderr.log")
REPORT = Path(str(PREFIX) + "_integrity.json")
PY = ROOT / "mitsake/.venv/Scripts/python.exe"
ISO = WORKTREE / "mitsake/isolated_native_site"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def main():
    require(not any(p.exists() for p in (PANEL, TRACE, OUT, ERR, REPORT)), "amended smoke outputs already exist")
    freeze = json.loads(MANIFEST.read_text(encoding="utf-8"))
    require(freeze["seed_lifecycle"] == "RESERVED_NOT_INVOKED", "freeze seed status changed")
    require(freeze["ceiling_ms"] == 10000 and freeze["macondo_decision_timeout_sec"] == "10.0", "budget freeze mismatch")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WORKTREE, text=True, capture_output=True, check=True).stdout.strip()
    require(head == freeze["worktree_head"], "isolated HEAD mismatch")
    entries = freeze["engine_candidate_files"] + freeze["harness_overlay_files"]
    entries += [freeze["compiled_isolated_native_extension"], freeze["corrected_helper_executable"]]
    entries += list(freeze["opponent_and_lexicon_assets"].values())
    entries += [freeze["reused_m964_stage_a"]]
    for entry in entries:
        path = Path(entry.get("absolute_path") or entry.get("path"))
        if not path.is_absolute():
            path = WORKTREE / path if entry in freeze["harness_overlay_files"] + freeze["engine_candidate_files"] else ROOT / path
        require(path.is_file() and path.stat().st_size == entry["bytes"] and digest(path) == entry["sha256"],
                f"freeze mismatch: {path}")
    native = Path(freeze["compiled_isolated_native_extension"]["path"])
    require(native.is_relative_to(ISO), "native not in isolated site")
    env = os.environ.copy()
    env.update({
        "PYO3_PYTHON": str(PY),
        "SCRABBLE_ENGINE": "rust",
        "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
        "MACONDO_BOT_SIM_THREADS": "1",
        "GOMAXPROCS": "1",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "10.0",
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "600",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DIR": str(ROOT / ".tools/macondo-v0.13.9-localdata"),
        "MACONDO_DATA_PATH": str(ROOT / ".tools/macondo-v0.13.9-localdata/data"),
        "MACONDO_CGP_BOT_EXE": freeze["corrected_helper_executable"]["path"],
        "MITSAKE_NWL23_KLV2_PATH": freeze["opponent_and_lexicon_assets"]["nwl23_klv2"]["path"],
        "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(TRACE),
        "MITSAKE_ISOLATED_NATIVE_SITE": str(ISO),
        "EX043_OPPONENT_VERSION": "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT",
        "PYTHONPATH": str(ISO) + os.pathsep + str(WORKTREE / "mitsake"),
    })
    for key in ("MACONDO_BOT_SEED", "MACONDO_BOT_MASTER_SEED", "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC", "MITSAKE_PANEL_ALLOW_LIVE_HEAD"):
        env.pop(key, None)
    cmd = [
        str(PY), str(WORKTREE / "mitsake/scripts/m962_outcome_blind_panel.py"),
        "--isolated-worktree", str(WORKTREE), "--experiment-id", "M-970",
        "--base-seed", "97000002", "--games", "1",
        "--macondo-opponent", "macondo-elite",
        "--macondo-dir", env["MACONDO_DIR"], "--lexicon", r"lexicons\nwl23.txt",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "10000",
        "--search-candidates", "6", "--search-trials", "4", "--search-candidate-pool", "equity",
        "--search-total-decision-deadline-ms", "10000", "--search-warmup-native",
        "--json-out", str(PANEL),
    ]
    started = time.monotonic()
    with OUT.open("wb") as stdout, ERR.open("wb") as stderr:
        process = subprocess.run(cmd, cwd=WORKTREE, env=env, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, timeout=3600, check=False)
    elapsed = time.monotonic() - started
    result = {
        "experiment_id": "M-970", "stage": "amended_helper_smoke",
        "smoke_seed": 97000002, "official_seed_used": False,
        "panel_exit_code": process.returncode, "panel_elapsed_seconds": elapsed,
        "native_sha256": digest(native),
        "freeze_hashes_match": True, "pass": False,
    }
    if PANEL.is_file():
        panel = json.loads(PANEL.read_text(encoding="utf-8"))
        rows = panel.get("games_detail", [])
        provenance = panel.get("m962_provenance", {})
        loaded = provenance.get("native_extension", {})
        result.update(
            games_completed=len(rows),
            truncated_games=panel.get("truncated_games"),
            loaded_native_path=loaded.get("path"),
            loaded_native_sha256=loaded.get("sha256"),
            pin_hashes_match=all(
                provenance.get(label, {}).get("sha256") == freeze["opponent_and_lexicon_assets"][name]["sha256"]
                for label, name in (("macondo_exe", "macondo_exe"), ("nwl23_kwg", "nwl23_kwg"), ("nwl23_klv2", "nwl23_klv2"))
            ) and provenance.get("macondo_helper", {}).get("sha256") == freeze["corrected_helper_executable"]["sha256"],
        )
        if len(rows) == 1:
            row = rows[0]
            errors = row.get("macondo_bestplay_context_errors")
            result.update(
                seed_matches=row.get("seed") == 97000002,
                completed=row.get("completed"),
                truncated=row.get("truncated"),
                illegal_field=row.get("illegal"),
                end_reason=row.get("end_reason"),
                macondo_decision_count=len(errors) if isinstance(errors, list) else None,
                context_errors=errors,
                mitsake_decision_count=len(row.get("full_decision_wall_ms_by_decision", [])),
                helper_call_count=row.get("macondo_helper_call_count"),
                helper_timed_out=row.get("macondo_helper_timed_out"),
                helper_cpu_limit_fired=row.get("macondo_helper_cpu_limit_fired"),
            )
    if TRACE.is_file():
        records = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
        result["helper_record_count"] = len(records)
        result["helper_returncodes"] = sorted(set(record.get("returncode") for record in records))
        result["helper_timed_out_any"] = any(record.get("timed_out") is not False for record in records)
        result["helper_cpu_limit_any"] = any(record.get("cpu_limit_fired") is not False for record in records)
    checks = [
        result.get("panel_exit_code") == 0,
        result.get("games_completed") == 1, result.get("truncated_games") == 0,
        result.get("seed_matches") is True, result.get("truncated") is False,
        result.get("illegal_field") is None,
        result.get("macondo_decision_count", 0) > 0,
        result.get("context_errors") == [""] * result.get("macondo_decision_count", 0),
        result.get("helper_record_count") == result.get("macondo_decision_count"),
        result.get("helper_call_count") == result.get("macondo_decision_count"),
        result.get("helper_returncodes") == [0],
        result.get("helper_timed_out_any") is False,
        result.get("helper_cpu_limit_any") is False,
        result.get("helper_timed_out") is False,
        result.get("helper_cpu_limit_fired") is False,
        result.get("loaded_native_sha256") == freeze["compiled_isolated_native_extension"]["sha256"],
        result.get("loaded_native_path", "").lower() == str(native).lower(),
        result.get("pin_hashes_match") is True,
    ]
    result["pass"] = all(checks)
    if not result["pass"]:
        result["blocker"] = "strict helper smoke integrity failed; see recorded fields and stderr log (no outcome fields)"
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
