"""Outcome-blind M-969 integrity stop audit. Never prints or stores play/score values."""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
WT = Path(r"C:\GitHub\scrabble-wt-m969-score-exch")
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-969_integrity_audit.json"

PINNED = {
    "pyd": "71751729ff53b61395cc61834b2836ec82047fd894a3a9ba45c4c8ce4b7636dc",
    "helper": "5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54",
    "helper_m963": "a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d",
    "macondo": "25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070",
    "kwg": "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba",
    "klv2": "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa",
    "prereg": "7922b0bb405c6997bd8bc843e52195ffa2845d338e46f089a11f099e6df3f7bd",
    "launcher": "482e04fcaee0c8a3d91287fb7d96e61e84cb978417703398ff4198eeb5d73dd8",
    "merge": "3f67e6957dddd72c0143a15e7e0cdcf4bba326c21994d81ac477595dc7ed93fa",
    "merge_test": "6ff85107df358cc7d5b25a6081ad186e15dc5b1b957467fc60fe9d3783da640c",
    "wrapper": "f6f9c1a920a2a9baf8c96998000f009159b88daed9bc66cbcd540100a403a2c5",
    "stage_a": "05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7",
    "engine_diff": "19edfdbcfd3983a799ea327a49dfc05f254a4d7d2eb646ef91eaaa135b5658c9",
    "head": "cf6cd80f7ba9545256b1a399a4bfde6c51121958",
}

ALLOWED_TRACE = {
    "pid",
    "executable",
    "started_monotonic_ns",
    "ended_monotonic_ns",
    "wall_seconds",
    "returncode",
    "timed_out",
    "cpu_limit_fired",
    "stdout_sha256",
    "stderr_sha256",
    "create_filetime_100ns",
    "exit_filetime_100ns",
    "kernel_cpu_seconds",
    "user_cpu_seconds",
}
PLAYISH = {
    "play",
    "plays",
    "move",
    "moves",
    "score",
    "scores",
    "spread",
    "winner",
    "rack",
    "board",
    "cgp",
    "tiles",
    "words",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def add(criteria: list[dict], cid: str, ok: bool, cause: str | None = None) -> None:
    item: dict = {"id": cid, "status": "pass" if ok else "fail"}
    if not ok and cause:
        item["cause"] = cause
    criteria.append(item)


def seed_lifecycle() -> str:
    text = (ROOT / "docs" / "plan" / "benchmark-seeds.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("| 20299875 |"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            return parts[3] if len(parts) > 3 else "MISSING"
    return "MISSING"


def main() -> int:
    manifest = json.loads((EXP / "M-969_candidate_freeze_manifest.json").read_text(encoding="utf-8"))
    criteria: list[dict] = []
    counts: dict = {}
    notes = [
        "Outcome-blind integrity/protocol audit only. No scores, winners, spreads, win rates, timing ratios, means, CIs, or arm comparisons.",
        "Helper-trace play/score/stdout/stderr payloads were not inspected; only structure, count, returncode, timed_out, cpu_limit_fired, executable, and IPC field finiteness.",
        "context_error exact string is unobserved: helper JSONL stores stdout_sha256 not stdout. Wrapper exception reports nonempty at decision 0.",
        "M-963/M-964/M-967 traces not opened. M-965/M-966/M-968 results not reopened for outcomes.",
        "Seed registry was not modified.",
    ]
    paths = {
        "results": EXP / "M-969_results.json",
        "trace": EXP / "M-969_helper_trace.jsonl",
        "status": EXP / "M-969_process_status.json",
        "stdout": EXP / "M-969_panel_stdout.log",
        "stderr": EXP / "M-969_panel_stderr.log",
        "prereg": EXP / "M-969_score_exch_macondo_preregistration.md",
        "manifest": EXP / "M-969_candidate_freeze_manifest.json",
        "launcher": EXP / "M-969_launch.ps1",
        "stage_a": EXP / "M-964_seedless_helper_diagnostic.json",
    }
    results_exists = paths["results"].exists()
    counts["results_json_exists"] = results_exists
    counts["stdout_log_present_bytes"] = paths["stdout"].stat().st_size if paths["stdout"].exists() else 0
    counts["stderr_log_present_bytes"] = paths["stderr"].stat().st_size if paths["stderr"].exists() else 0
    counts["helper_trace_present_bytes"] = paths["trace"].stat().st_size if paths["trace"].exists() else 0
    required_except_results = all(p.exists() for k, p in paths.items() if k != "results")
    add(
        criteria,
        "required_artifacts_present",
        False,
        (
            "M-969_results.json missing; other required logs/trace/status/prereg/manifest/launcher/stage-A present"
            if required_except_results and not results_exists
            else "missing required artifacts"
        ),
    )

    status = json.loads(paths["status"].read_text(encoding="utf-8"))
    add(
        criteria,
        "panel_process_exited_zero",
        status.get("panel_exit_code") == 0,
        f"panel_exit_code={status.get('panel_exit_code')}",
    )
    add(criteria, "process_status_experiment_id", status.get("experiment_id") == "M-969")
    utc_ok = True
    elapsed_utc = None
    try:
        start = datetime.strptime(str(status["utc_start"]), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        end = datetime.strptime(str(status["utc_end"]), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        elapsed_utc = (end - start).total_seconds()
        utc_ok = end >= start
    except Exception:
        utc_ok = False
    add(criteria, "process_status_utc_window_parseable", utc_ok)
    if elapsed_utc is not None:
        counts["process_status_utc_elapsed_seconds"] = elapsed_utc
        add(criteria, "panel_elapsed_utc_limit", elapsed_utc <= 57600.0)

    freeze_ok = True
    freeze_cause = None
    freeze_count = 0
    for group in ("engine_candidate_files", "harness_overlay_files", "helper_wrapper_files"):
        for item in manifest.get(group, []):
            freeze_count += 1
            path = Path(item["absolute_path"])
            if not path.is_file():
                freeze_ok = False
                freeze_cause = f"missing freeze path {item.get('path')}"
                break
            if sha256_file(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
                freeze_ok = False
                freeze_cause = f"hash/size mismatch {item.get('path')}"
                break
        if not freeze_ok:
            break

    pin_checks = [
        (Path(manifest["compiled_isolated_native_extension"]["path"]), PINNED["pyd"], manifest["compiled_isolated_native_extension"]["bytes"]),
        (Path(manifest["corrected_helper_executable"]["path"]), PINNED["helper"], manifest["corrected_helper_executable"]["bytes"]),
        (Path(manifest["pinned_m963_helper_unmodified"]["path"]), PINNED["helper_m963"], manifest["pinned_m963_helper_unmodified"]["bytes"]),
        (Path(manifest["opponent_and_lexicon_assets"]["macondo_exe"]["path"]), PINNED["macondo"], manifest["opponent_and_lexicon_assets"]["macondo_exe"]["bytes"]),
        (Path(manifest["opponent_and_lexicon_assets"]["nwl23_kwg"]["path"]), PINNED["kwg"], manifest["opponent_and_lexicon_assets"]["nwl23_kwg"]["bytes"]),
        (Path(manifest["opponent_and_lexicon_assets"]["nwl23_klv2"]["path"]), PINNED["klv2"], manifest["opponent_and_lexicon_assets"]["nwl23_klv2"]["bytes"]),
        (Path(manifest["detached_launcher"]["path"]), PINNED["launcher"], manifest["detached_launcher"]["bytes"]),
        (ROOT / manifest["reused_m964_stage_a"]["path"], PINNED["stage_a"], manifest["reused_m964_stage_a"]["bytes"]),
        (ROOT / manifest["preregistration"]["path"], PINNED["prereg"], manifest["preregistration"]["bytes"]),
    ]
    for path, expected, nbytes in pin_checks:
        freeze_count += 1
        if not path.is_file() or sha256_file(path) != expected or path.stat().st_size != nbytes:
            freeze_ok = False
            freeze_cause = freeze_cause or f"pin mismatch {path.name}"
            break

    shared_pyd = Path(manifest["shared_venv_native_extension_unmodified"]["path"])
    shared_ok = shared_pyd.is_file() and sha256_file(shared_pyd) == manifest["shared_venv_native_extension_unmodified"]["sha256"]
    add(criteria, "shared_venv_pyd_unmodified", shared_ok, "shared .venv .pyd hash mismatch")
    add(criteria, "freeze_and_pin_hashes", freeze_ok, freeze_cause)
    counts["freeze_paths_checked"] = freeze_count
    counts["manifest_sha256"] = sha256_file(paths["manifest"])
    counts["prereg_sha256"] = sha256_file(paths["prereg"])
    counts["launcher_sha256"] = sha256_file(paths["launcher"])
    counts["isolated_pyd_sha256"] = sha256_file(Path(manifest["compiled_isolated_native_extension"]["path"]))
    counts["shared_venv_pyd_sha256"] = sha256_file(shared_pyd) if shared_pyd.is_file() else None

    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=WT, capture_output=True, text=True, check=False).stdout.strip()
    add(criteria, "worktree_head", head == PINNED["head"], f"HEAD {head}")
    diff = subprocess.run(
        [
            "git",
            "diff",
            "HEAD",
            "--",
            "mitsake/scrabble_engine/agents.py",
            "mitsake/scrabble_native/src/search.rs",
            "mitsake/scripts/ex043_macondo_panel.py",
        ],
        cwd=WT,
        capture_output=True,
        check=False,
    )
    diff_sha = hashlib.sha256(diff.stdout).hexdigest()
    add(criteria, "engine_three_file_git_diff_sha256", diff_sha == PINNED["engine_diff"], f"diff sha {diff_sha}")
    sources_ok = all(
        (WT / rel).is_file()
        for rel in (
            "mitsake/scrabble_engine/agents.py",
            "mitsake/scrabble_native/src/search.rs",
            "mitsake/scripts/ex043_macondo_panel.py",
        )
    )
    add(criteria, "score_exch_sources_present_on_worktree", sources_ok)

    launcher_text = paths["launcher"].read_text(encoding="utf-8")
    needed = [
        "'--search-rollout-depth'",
        "'2'",
        "'--search-depth2-inner-eval'",
        "'score_exch'",
        "'--search-total-decision-deadline-ms'",
        "'5000'",
        "'--search-candidates'",
        "'12'",
        "'--search-trials'",
        "'8'",
        "'--search-candidate-pool'",
        "'equity_score_union'",
        "'--search-warmup-native'",
        "'--base-seed'",
        "'20299875'",
        "'--games'",
        "'200'",
        "'--seat-swap-pairs'",
        "'--macondo-opponent'",
        "'macondo-elite'",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC = '5.0'",
        "macondo-cgp-bot-v0.13.9-context-bound-m964.exe",
        "MITSAKE_ISOLATED_NATIVE_SITE",
        r"C:\GitHub\scrabble-wt-m969-score-exch",
    ]
    flag_ok = all(token in launcher_text for token in needed)
    no_turn = "--turn-jsonl-out" not in launcher_text
    no_live = "Remove-Item Env:MITSAKE_PANEL_ALLOW_LIVE_HEAD" in launcher_text
    add(criteria, "launcher_registered_flags", flag_ok and no_turn and no_live)

    raw = paths["trace"].read_bytes()
    helper_struct_ok = True
    helper_struct_cause = None
    if raw and not raw.endswith(b"\n"):
        helper_struct_ok = False
        helper_struct_cause = "truncated final line"
    n = 0
    rc_nonzero = 0
    wd = 0
    exe_ok = True
    not_m963 = True
    ipc_ok = True
    keyset: set[str] | None = None
    playish_hit = False
    context_error_in_trace_keys = False
    for line_no, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            helper_struct_ok = False
            helper_struct_cause = helper_struct_cause or f"blank line {line_no}"
            continue
        rec = json.loads(line)
        if not isinstance(rec, dict):
            helper_struct_ok = False
            helper_struct_cause = helper_struct_cause or f"non-object line {line_no}"
            continue
        n += 1
        keys = set(rec.keys())
        keyset = keys if keyset is None else keyset | keys
        unexpected = keys - ALLOWED_TRACE
        if unexpected:
            helper_struct_ok = False
            helper_struct_cause = helper_struct_cause or f"unexpected keys {sorted(unexpected)}"
        if keys & PLAYISH:
            playish_hit = True
        if "context_error" in keys:
            context_error_in_trace_keys = True
        if rec.get("returncode") != 0:
            rc_nonzero += 1
        if rec.get("timed_out") is not False or rec.get("cpu_limit_fired") is not False:
            wd += 1
        exe = str(rec.get("executable") or "")
        if Path(exe).name.lower() != "macondo-cgp-bot-v0.13.9-context-bound-m964.exe":
            exe_ok = False
        if "context-bound.exe" in Path(exe).name.lower() and "m964" not in Path(exe).name.lower():
            not_m963 = False
        for field in ("wall_seconds", "user_cpu_seconds", "kernel_cpu_seconds"):
            value = rec.get(field)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) or float(value) < 0:
                ipc_ok = False

    counts["helper_trace_records"] = n
    counts["helper_nonzero_returncode_count"] = rc_nonzero
    counts["helper_watchdog_or_timeout_count"] = wd
    counts["helper_trace_key_union"] = sorted(keyset or [])
    add(criteria, "helper_trace_structurally_complete", helper_struct_ok, helper_struct_cause)
    add(criteria, "helper_returncodes_zero", rc_nonzero == 0, f"nonzero_returncode_count={rc_nonzero}")
    add(criteria, "helper_trace_no_watchdog_or_timeout", wd == 0, f"watchdog_or_timeout_count={wd}")
    add(criteria, "helper_trace_corrected_m964_executable", exe_ok)
    add(criteria, "helper_trace_ipc_fields_finite_nonnegative", ipc_ok)
    add(criteria, "helper_trace_not_m963_truncated_binary", not_m963)
    add(criteria, "helper_trace_no_play_score_keys", not playish_hit)
    add(criteria, "exactly_200_games", False, "M-969_results.json absent; 0 complete legal games / 0 pairs persisted")
    add(criteria, "exactly_100_adjacent_seat_swap_pairs", False, "no results JSON")

    stdout_text = paths["stdout"].read_text(encoding="utf-8", errors="replace")
    stderr_text = paths["stderr"].read_text(encoding="utf-8", errors="replace")
    progress_n = sum(1 for ln in stdout_text.splitlines() if ln.strip().startswith("game "))
    counts["stdout_progress_lines"] = progress_n
    counts["stdout_has_trailing_json_echo"] = False
    add(criteria, "stdout_progress_seed_index_only", progress_n == 200, f"progress_lines={progress_n}")
    integrity_err = "M962IntegrityError: Macondo context_error is not empty at decision 0" in stderr_text
    add(
        criteria,
        "stderr_shows_wrapper_integrity_error",
        integrity_err,
        "expected wrapper M962IntegrityError not found",
    )
    add(
        criteria,
        "context_error_allowed_values_only",
        False,
        "wrapper rejected nonempty context_error at decision 0; exact string unobserved (not stored in helper JSONL); prereg allows empty or 'context deadline exceeded'",
    )
    add(criteria, "no_turn_jsonl_file", not list(EXP.glob("M-969*turn*.jsonl")))
    add(
        criteria,
        "logs_no_turn_jsonl_flag",
        "--turn-jsonl-out" not in stdout_text.lower() and "--turn-jsonl-out" not in stderr_text.lower(),
    )
    add(
        criteria,
        "logs_no_replacement_language",
        "replac" not in stdout_text.lower() and "replac" not in stderr_text.lower(),
    )
    add(
        criteria,
        "no_constructor_deadline_valueerror",
        "total_decision_deadline_ms requires" not in stderr_text and "total_decision_deadline_ms requires" not in stdout_text,
    )

    lifecycle = seed_lifecycle()
    counts["seed_block"] = "20299875-20299974"
    counts["seed_lifecycle"] = lifecycle
    add(criteria, "seed_lifecycle_reflects_launched_panel", lifecycle == "INVOKED_RETIRED")
    add(criteria, "merge_script_hash", sha256_file(WT / "mitsake" / "scripts" / "run_bench_external.py") == PINNED["merge"])
    add(criteria, "focused_test_hash", sha256_file(WT / "mitsake" / "tests" / "test_bench_external.py") == PINNED["merge_test"])
    add(
        criteria,
        "stage_a_helper_contract_hash",
        sha256_file(paths["stage_a"]) == PINNED["stage_a"] and paths["stage_a"].stat().st_size == 333,
    )
    add(criteria, "wrapper_file_hash", sha256_file(WT / "mitsake" / "scripts" / "m962_outcome_blind_panel.py") == PINNED["wrapper"])

    for cid in (
        "results_json_object",
        "games_detail_present",
        "experiment_id",
        "opponent_bot",
        "macondo_bot_code",
        "lexicon_nwl23",
        "frozen_deadline_flag_5000",
        "required_warmup",
        "candidate_knobs_recorded",
        "provenance_present",
        "persisted_macondo_bestplay_and_cpu_fields",
        "helper_trace_count_equals_macondo_decisions",
        "mitsake_decision_walls_finite_positive",
        "positive_whole_game_mitsake_wall_totals",
        "positive_whole_game_macondo_wall_totals",
        "ordered_game_index_0_199",
        "seeds_base_plus_index_over_2",
        "seat_swap_within_pairs",
        "no_truncation",
        "legal_completed_games",
    ):
        add(criteria, cid, False, "unverifiable: M-969_results.json absent")

    failures = [c for c in criteria if c["status"] == "fail"]
    exact = (
        "Panel child exited 1 without writing M-969_results.json. UTC 2026-12-12T12:57:46Z–12:59:00Z "
        f"({elapsed_utc} s). Stdout empty (0/200 progress lines). stderr: M962IntegrityError from worktree "
        "m962_outcome_blind_panel.py:150 (attach_and_validate_game_telemetry) wrapping nonempty Macondo "
        "context_error at decision 0 after the first game row. "
        f"Helper trace {n} records; returncode nonzero={rc_nonzero}; timed_out/cpu_limit_fired={wd}; "
        "executable macondo-cgp-bot-v0.13.9-context-bound-m964.exe. Exact context_error string unobserved "
        "(JSONL has stdout_sha256 only). Prereg Integrity items 4 and 5 fail: fewer than 200 complete legal "
        "games / 100 pairs; missing results JSON; nonempty context_error rejected by wrapper (prereg allows "
        "empty or 'context deadline exceeded'). Not a Python communicate/watchdog timeout. Not a constructor "
        "ValueError. Same wrapper-empty-context_error class as M-963. Outcome analysis is prohibited."
    )
    audit = {
        "experiment_id": "M-969",
        "audit_class": "INTEGRITY_ONLY",
        "outcome_blind": True,
        "strength_analysis": "prohibited",
        "outcome_analysis_prohibited": True,
        "overall": "fail",
        "audit_verdict": "INTEGRITY_STOP",
        "panel_exit_code": status.get("panel_exit_code"),
        "utc_start": status.get("utc_start"),
        "utc_end": status.get("utc_end"),
        "seed_block": "20299875-20299974",
        "seed_lifecycle": lifecycle,
        "exact_failure_reason": exact,
        "counts": counts,
        "evidence": {
            "preregistration": "ai-vault-scrabble/AI_Vault/experiments/M-969_score_exch_macondo_preregistration.md#Integrity",
            "prereg_integrity_items_failed": [4, 5],
            "process_status": {
                "path": "ai-vault-scrabble/AI_Vault/experiments/M-969_process_status.json",
                "fields": ["panel_exit_code=1", "results_json_exists=false", "helper_trace_jsonl_exists=true"],
            },
            "stdout": {
                "path": "ai-vault-scrabble/AI_Vault/experiments/M-969_panel_stdout.log",
                "bytes": counts["stdout_log_present_bytes"],
                "lines": "empty",
                "note": "0 progress lines; no trailing JSON echo; wrap failed before first game print",
            },
            "stderr": {
                "path": "ai-vault-scrabble/AI_Vault/experiments/M-969_panel_stderr.log",
                "lines": "L1-L16",
                "raise_site": "mitsake/scripts/m962_outcome_blind_panel.py:150 (worktree)",
                "wrapper_frames": [
                    "m962_outcome_blind_panel.py:605/573",
                    "ex043_macondo_panel.py:542",
                    "m962_outcome_blind_panel.py:206",
                ],
                "exception": "M962IntegrityError: Macondo context_error is not empty at decision 0",
            },
            "helper_trace": {
                "path": "ai-vault-scrabble/AI_Vault/experiments/M-969_helper_trace.jsonl",
                "records": n,
                "failing_fields_inspected": [
                    "returncode",
                    "timed_out",
                    "cpu_limit_fired",
                    "executable",
                    "wall_seconds",
                    "user_cpu_seconds",
                    "kernel_cpu_seconds",
                ],
                "play_or_score_fields": "not_inspected",
                "context_error_in_jsonl_keys": context_error_in_trace_keys,
            },
            "launcher": {
                "path": "ai-vault-scrabble/AI_Vault/experiments/M-969_launch.ps1",
                "registered_flags_present": [
                    "--search-rollout-depth 2",
                    "--search-depth2-inner-eval score_exch",
                    "--search-total-decision-deadline-ms 5000",
                    "--search-candidates 12",
                    "--search-trials 8",
                    "--search-candidate-pool equity_score_union",
                    "--search-warmup-native",
                    "--base-seed 20299875",
                    "--games 200",
                    "--seat-swap-pairs",
                    "--macondo-opponent macondo-elite",
                ],
                "no_turn_jsonl_out": True,
                "helper_env": "MACONDO_CGP_BOT_EXE=...context-bound-m964.exe",
                "macondo_decision_timeout_sec": "5.0",
                "isolated_worktree": r"C:\GitHub\scrabble-wt-m969-score-exch",
            },
            "freeze_manifest": "ai-vault-scrabble/AI_Vault/experiments/M-969_candidate_freeze_manifest.json",
            "worktree_head": head,
            "engine_three_file_git_diff_sha256": diff_sha,
            "seed_registry_row": "docs/plan/benchmark-seeds.md line starting | 20299875 | status INVOKED_RETIRED (read-only)",
        },
        "criteria": criteria,
        "integrity_failure_causes": [f"{c['id']}: {c.get('cause', '')}".strip() for c in failures],
        "unverifiable": [],
        "notes": notes,
    }
    OUT.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"overall=fail criteria={len(criteria)} fail={len(failures)}")
    print(f"helper_records={n} rc_nonzero={rc_nonzero} wd={wd}")
    print(f"head={head}")
    print(f"diff_sha={diff_sha}")
    print(f"manifest={counts['manifest_sha256']}")
    print(f"elapsed={elapsed_utc}")
    print(f"lifecycle={lifecycle}")
    print(f"freeze_ok={freeze_ok} cause={freeze_cause}")
    print(f"shared_ok={shared_ok}")
    print(f"integrity_err={integrity_err}")
    print(f"playish_hit={playish_hit}")
    print(f"flag_ok={flag_ok} no_turn={no_turn} no_live={no_live}")
    print(f"audit_sha={sha256_file(OUT)}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
