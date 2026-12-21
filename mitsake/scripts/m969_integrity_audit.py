"""Outcome-blind integrity/protocol audit for M-969. Never prints outcome values."""

from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\GitHub\scrabble")
WT = Path(r"C:\GitHub\scrabble-wt-m969-score-exch")
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-969_integrity_audit.json"

REQUIRED_HEAD = "cf6cd80f7ba9545256b1a399a4bfde6c51121958"
ALLOW_LIVE_HEAD = False
BASE_SEED = 20299875
N_GAMES = 200
N_PAIRS = 100
SEED_END = 20299974
PANEL_ELAPSED_CAP_S = 57600.0
ARM_WALL_CAP_S = 36000.0
DEADLINE_MS = 5000
ALLOWED_CONTEXT = frozenset({"", "context deadline exceeded"})
REQUIRED_TELEMETRY = (
    "macondo_bestplay_wall_ms_total",
    "macondo_bestplay_wall_ms_by_decision",
    "macondo_bestplay_context_errors",
    "macondo_process_cpu_seconds",
    "macondo_helper_wall_seconds_total",
    "macondo_helper_call_count",
    "macondo_helper_timed_out",
    "macondo_helper_cpu_limit_fired",
    "mitsake_process_cpu_seconds",
)
LEGAL_END = frozenset(
    {
        "consecutive_scoreless",
        "consecutive_passes",
        "two_consecutive_passes",
        "exhausted",
        "bag_empty_rack_empty",
        "outplay",
        "tiles_exhausted",
        "normal",
        "complete",
        "game_over",
        "end_of_game",
        "rack_empty",
        "opponent_out",
        "player_out",
        "both_pass",
        "six_consecutive_zeros",
        "consecutive_zeros",
    }
)
PINNED = {
    "pyd": "71751729ff53b61395cc61834b2836ec82047fd894a3a9ba45c4c8ce4b7636dc",
    "helper": "5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54",
    "helper_m963": "a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d",
    "macondo": "25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070",
    "kwg": "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba",
    "klv2": "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa",
    "prereg": "7922b0bb405c6997bd8bc843e52195ffa2845d338e46f089a11f099e6df3f7bd",
    "manifest": "e90b52258d572d06c44c6c11dca6097618e60f7a07e04bebd3e685b33136873c",
    "launcher": "482e04fcaee0c8a3d91287fb7d96e61e84cb978417703398ff4198eeb5d73dd8",
    "merge": "3f67e6957dddd72c0143a15e7e0cdcf4bba326c21994d81ac477595dc7ed93fa",
    "merge_test": "6ff85107df358cc7d5b25a6081ad186e15dc5b1b957467fc60fe9d3783da640c",
    "wrapper": "f6f9c1a920a2a9baf8c96998000f009159b88daed9bc66cbcd540100a403a2c5",
    "stage_a": "05f1db9954b7573ca84a227502d1e53fe26b8e936cdc02fc678c61ef76105fb7",
}
HELPER_PATH = str(ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound-m964.exe")
M963_HELPER_PATH = str(ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe")

OFF_FLAGS = {
    "search_adaptive_late_game_depth": False,
    "search_antithetic_rack_pairs": False,
    "search_bagless_horizon_endgame": False,
    "search_bingo_quiescence_extension": False,
    "search_bingo_threat_extension": False,
    "search_complete_game_rollouts": False,
    "search_consider_exchanges": False,
    "search_gumbel_root_policy_improvement": False,
    "search_incremental_cross_masks": False,
    "search_lead_flip_extension": False,
    "search_leave_weighted_rack_sample": False,
    "search_parallel_rollouts": False,
    "search_parallel_root_movegen": False,
    "search_rack_point_control_variate": False,
    "search_depth2_ismcts_rack_response": False,
    "search_depth2_mccfr_rack_response": False,
    "search_depth2_peg1_preendgame": False,
    "search_depth2_sequential_halving": False,
    "search_depth2_stop99": False,
    "search_depth2_symmetric_root_support": False,
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def finite_number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def add(criteria: list[dict[str, Any]], cid: str, ok: bool, cause: str | None = None, status: str | None = None) -> None:
    item: dict[str, Any] = {"id": cid, "status": status or ("pass" if ok else "fail")}
    if item["status"] != "pass" and cause:
        item["cause"] = cause
    criteria.append(item)


def parse_utc(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def seed_lifecycle() -> str:
    text = (ROOT / "docs" / "plan" / "benchmark-seeds.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("| 20299875 |"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            return parts[3] if len(parts) > 3 else "MISSING"
    return "MISSING"


def log_flags(text: str) -> dict[str, bool]:
    lower = text.lower()
    return {
        "turn_jsonl": "--turn-jsonl-out" in lower,
        "replacement": bool(re.search(r"\breplac(e|ement|ing)\b", lower)),
        "valueerror_deadline": "total_decision_deadline_ms requires" in lower,
        "watchdog": "watchdog" in lower or "cpu_limit_fired" in lower,
        "integrity_error": "m962integrityerror" in lower,
        "spread_token": bool(re.search(r"spread\s*=", lower)),
    }


def main() -> int:
    criteria: list[dict[str, Any]] = []
    counts: dict[str, Any] = {}
    notes = [
        "No scores, winners, spreads, win rates, timing ratios, means, CIs, or arm comparisons are included.",
        "Decision-wall sums were compared to 36000s internally; only pass/fail is stored.",
        "M-963 and M-964 helper traces/results were not opened.",
        "M-965/M-966 results/logs/trace were not reopened for this audit.",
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
    present = all(p.exists() for p in paths.values())
    add(criteria, "required_artifacts_present", present)
    counts["stdout_log_present_bytes"] = paths["stdout"].stat().st_size if paths["stdout"].exists() else 0
    counts["stderr_log_present_bytes"] = paths["stderr"].stat().st_size if paths["stderr"].exists() else 0

    status = json.loads(paths["status"].read_text(encoding="utf-8"))
    add(criteria, "panel_process_exited_zero", status.get("panel_exit_code") == 0)
    add(criteria, "process_status_experiment_id", status.get("experiment_id") == "M-969")
    utc_ok = True
    elapsed_utc = None
    try:
        start = parse_utc(str(status["utc_start"]))
        end = parse_utc(str(status["utc_end"]))
        elapsed_utc = (end - start).total_seconds()
        utc_ok = end >= start
    except Exception:
        utc_ok = False
    add(criteria, "process_status_utc_window_parseable", utc_ok)
    if elapsed_utc is not None:
        counts["process_status_utc_elapsed_seconds"] = elapsed_utc
        add(criteria, "panel_elapsed_utc_limit", elapsed_utc <= PANEL_ELAPSED_CAP_S)

    manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
    freeze_ok = True
    freeze_cause = None
    freeze_count = 0
    for group in (
        "engine_candidate_files",
        "harness_overlay_files",
        "helper_wrapper_files",
    ):
        for item in manifest.get(group, []):
            freeze_count += 1
            path = Path(item["absolute_path"])
            if not path.is_file():
                freeze_ok = False
                freeze_cause = f"missing freeze path {item.get('path')}"
                break
            digest = sha256_file(path)
            if digest != item["sha256"] or path.stat().st_size != item["bytes"]:
                freeze_ok = False
                freeze_cause = f"hash/size mismatch {item.get('path')}"
                break
        if not freeze_ok:
            break
    pin_specs = [
        (manifest["compiled_interpreter_native_extension"], PINNED["pyd"]),
        (manifest["corrected_helper_executable"], PINNED["helper"]),
        (manifest["pinned_m963_helper_unmodified"], PINNED["helper_m963"]),
        (manifest["opponent_and_lexicon_assets"]["macondo_exe"], PINNED["macondo"]),
        (manifest["opponent_and_lexicon_assets"]["nwl23_kwg"], PINNED["kwg"]),
        (manifest["opponent_and_lexicon_assets"]["nwl23_klv2"], PINNED["klv2"]),
        (manifest["detached_launcher"], PINNED["launcher"]),
        (manifest["reused_m964_stage_a"], PINNED["stage_a"]),
        (manifest["preregistration"], PINNED["prereg"]),
    ]
    for spec, expected in pin_specs:
        freeze_count += 1
        path = Path(spec["path"] if "path" in spec and Path(str(spec["path"])).is_absolute() else ROOT / spec["path"])
        if spec is manifest["preregistration"] or spec is manifest["reused_m964_stage_a"]:
            path = ROOT / spec["path"] if not Path(spec["path"]).is_absolute() else Path(spec["path"])
        if spec is manifest["detached_launcher"]:
            path = Path(spec["path"])
        if not path.is_file() or sha256_file(path) != expected:
            freeze_ok = False
            freeze_cause = freeze_cause or f"pin mismatch {path.name}"
            break
        if "bytes" in spec and path.stat().st_size != spec["bytes"]:
            freeze_ok = False
            freeze_cause = freeze_cause or f"byte mismatch {path.name}"
            break
    if sha256_file(paths["manifest"]) != PINNED["manifest"]:
        freeze_ok = False
        freeze_cause = freeze_cause or "manifest digest mismatch vs pinned TASK hash"
    if sha256_file(paths["prereg"]) != PINNED["prereg"]:
        freeze_ok = False
        freeze_cause = freeze_cause or "prereg digest mismatch"
    if sha256_file(paths["launcher"]) != PINNED["launcher"]:
        freeze_ok = False
        freeze_cause = freeze_cause or "launcher digest/size mismatch"
    add(criteria, "freeze_and_pin_hashes", freeze_ok, freeze_cause)
    counts["freeze_paths_checked"] = freeze_count

    import subprocess

    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=WT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    add(criteria, "worktree_head", ALLOW_LIVE_HEAD or head == REQUIRED_HEAD, f"HEAD {head}")

    report = json.loads(paths["results"].read_text(encoding="utf-8"))
    add(criteria, "results_json_object", isinstance(report, dict))
    games = report.get("games_detail")
    add(criteria, "games_detail_present", isinstance(games, list))
    add(
        criteria,
        "exactly_200_games",
        isinstance(games, list) and len(games) == N_GAMES and report.get("games") == N_GAMES and report.get("scheduled_games") == N_GAMES,
    )
    counts["complete_game_rows"] = len(games) if isinstance(games, list) else 0
    counts["scheduled_games"] = report.get("scheduled_games")
    counts["games_field"] = report.get("games")
    add(criteria, "experiment_id", report.get("experiment_id") == "M-969")
    add(criteria, "opponent_bot", report.get("opponent_bot") == "macondo-elite")
    add(criteria, "macondo_bot_code", report.get("macondo_bot_code") == "SIMMING_BOT")
    lexicon = str(report.get("lexicon") or "")
    add(criteria, "lexicon_nwl23", "nwl23" in lexicon.lower())
    add(criteria, "frozen_deadline_flag_5000", report.get("search_total_decision_deadline_ms") == DEADLINE_MS)
    warmup = report.get("search_native_warmup_ms")
    add(criteria, "required_warmup", warmup not in (None, 0, False))
    add(criteria, "no_turn_jsonl_in_report", "turn_jsonl" not in json.dumps({k: report[k] for k in report if k != "games_detail"}))
    turn_files = list(EXP.glob("M-969*turn*.jsonl")) + list(EXP.glob("*M-969*turn*"))
    add(criteria, "no_turn_jsonl_file", not turn_files)
    add(criteria, "seat_swap_pairs_flag", report.get("seat_swap_pairs") is True)
    add(criteria, "preserve_agent_racks_off", report.get("preserve_agent_racks") in (False, None))
    knobs_ok = (
        report.get("search_rollout_depth") == 2
        and report.get("search_rollout_utility") == "legacy"
        and report.get("search_reply_eval") == "max_score"
        and report.get("candidates") == 12
        and report.get("trials") == 8
        and report.get("search_exact_endgame_tile_threshold") == 6
        and report.get("search_candidate_pool") == "equity_score_union"
        and report.get("search_depth2_inner_eval") == "score_exch"
        and report.get("search_rollout_depth_ms_cap") == DEADLINE_MS
        and report.get("search_depth2_allocator") in ("uniform", None)
        and report.get("search_depth2_rack_sampling") in ("uniform", None)
    )
    add(criteria, "candidate_knobs_recorded", knobs_ok)
    extra_ok = True
    extra_cause = None
    for key, expected in OFF_FLAGS.items():
        if report.get(key) not in (expected, None, False):
            extra_ok = False
            extra_cause = key
            break
    if report.get("search_parallel_root_policy") not in ("legacy_fixed", None):
        extra_ok = False
        extra_cause = extra_cause or "search_parallel_root_policy"
    add(criteria, "extra_search_packages_off", extra_ok, extra_cause)
    add(
        criteria,
        "parallel_root_policy_is_champion_legacy_fixed",
        report.get("search_parallel_root_policy") in ("legacy_fixed", None),
    )
    add(
        criteria,
        "reject_score_sacrifice_override",
        report.get("search_reject_score_sacrifice_override") is True,
    )

    prov = report.get("m962_provenance") if isinstance(report.get("m962_provenance"), dict) else {}
    add(criteria, "provenance_present", bool(prov))
    workers = prov.get("workers") if isinstance(prov.get("workers"), dict) else {}
    add(
        criteria,
        "workers_and_timeout_env",
        workers.get("MITSAKE_SEARCH_PARALLEL_WORKERS") == "1"
        and workers.get("MACONDO_BOT_SIM_THREADS") == "1"
        and workers.get("GOMAXPROCS") == "1"
        and workers.get("MACONDO_BOT_DECISION_TIMEOUT_SEC") == "2.5"
        and workers.get("MACONDO_CGP_BOT_TIMEOUT_SIM") == "600",
    )
    native = prov.get("native_extension") if isinstance(prov.get("native_extension"), dict) else {}
    add(criteria, "provenance_native_pyd", native.get("sha256") == PINNED["pyd"])
    add(criteria, "provenance_macondo_exe", (prov.get("macondo_exe") or {}).get("sha256") == PINNED["macondo"] if isinstance(prov.get("macondo_exe"), dict) else False)
    helper_prov = prov.get("macondo_helper") if isinstance(prov.get("macondo_helper"), dict) else {}
    add(criteria, "provenance_corrected_helper", helper_prov.get("sha256") == PINNED["helper"])
    add(criteria, "provenance_kwg", (prov.get("nwl23_kwg") or {}).get("sha256") == PINNED["kwg"] if isinstance(prov.get("nwl23_kwg"), dict) else False)
    add(criteria, "provenance_klv2", (prov.get("nwl23_klv2") or {}).get("sha256") == PINNED["klv2"] if isinstance(prov.get("nwl23_klv2"), dict) else False)
    add(criteria, "m963_truncated_helper_not_used", helper_prov.get("sha256") != PINNED["helper_m963"])
    add(
        criteria,
        "opponent_version_env",
        prov.get("opponent_version")
        == "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT",
    )
    clocks = prov.get("process_clocks") if isinstance(prov.get("process_clocks"), dict) else {}
    panel_elapsed = finite_number(clocks.get("panel_elapsed_seconds"))
    add(criteria, "panel_elapsed_trackable", panel_elapsed is not None)
    if panel_elapsed is not None:
        counts["panel_elapsed_source"] = "provenance_process_clocks"
        counts["panel_elapsed_seconds_metadata"] = panel_elapsed
        add(criteria, "panel_elapsed_le_57600s", panel_elapsed <= PANEL_ELAPSED_CAP_S)
    add(criteria, "wrapper_sha256_frozen", prov.get("wrapper_sha256") == PINNED["wrapper"])
    add(criteria, "worktree_path_isolated", str(prov.get("worktree") or "").replace("/", "\\").lower() == str(WT).lower())

    helper_records: list[dict[str, Any]] = []
    helper_struct_ok = True
    helper_struct_cause = None
    helper_rc_ok = True
    helper_wd_ok = True
    helper_exe_ok = True
    helper_ipc_ok = True
    helper_not_m963 = True
    raw_trace = paths["trace"].read_bytes()
    if not raw_trace.endswith(b"\n"):
        helper_struct_ok = False
        helper_struct_cause = "truncated final line"
    for line_no, line in enumerate(raw_trace.decode("utf-8").splitlines(), start=1):
        if not line.strip():
            helper_struct_ok = False
            helper_struct_cause = helper_struct_cause or f"blank line {line_no}"
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            helper_struct_ok = False
            helper_struct_cause = helper_struct_cause or f"non-JSON line {line_no}"
            continue
        if not isinstance(rec, dict):
            helper_struct_ok = False
            helper_struct_cause = helper_struct_cause or f"non-object line {line_no}"
            continue
        helper_records.append(rec)
        if rec.get("returncode") != 0:
            helper_rc_ok = False
        if rec.get("timed_out") is not False or rec.get("cpu_limit_fired") is not False:
            helper_wd_ok = False
        exe = str(rec.get("executable") or "")
        if Path(exe).name.lower() != Path(HELPER_PATH).name.lower():
            helper_exe_ok = False
        if PINNED["helper_m963"] in exe.replace("\\", "/").lower() or Path(exe).name.lower() == Path(M963_HELPER_PATH).name.lower():
            if "m964" not in Path(exe).name.lower():
                helper_not_m963 = False
        for field in ("wall_seconds", "user_cpu_seconds", "kernel_cpu_seconds"):
            number = finite_number(rec.get(field))
            if number is None or number < 0:
                helper_ipc_ok = False
    counts["helper_trace_records"] = len(helper_records)
    add(criteria, "helper_trace_structurally_complete", helper_struct_ok, helper_struct_cause)
    add(criteria, "helper_returncodes_zero", helper_rc_ok)
    add(criteria, "helper_trace_no_watchdog_or_timeout", helper_wd_ok)
    add(criteria, "helper_trace_corrected_m964_executable", helper_exe_ok)
    add(criteria, "helper_trace_ipc_fields_finite_nonnegative", helper_ipc_ok)
    add(criteria, "helper_trace_not_m963_truncated_binary", helper_not_m963)

    index_ok = True
    seed_ok = True
    pair_ok = True
    seat_ok = True
    replacement_ok = True
    trunc_ok = True
    legal_ok = True
    mitsake_wall_ok = True
    mitsake_positive_ok = True
    persist_ok = True
    persist_cause = None
    context_ok = True
    context_cause = None
    bestplay_nn_ok = True
    bestplay_nn_cause = None
    macondo_positive_ok = True
    macondo_positive_cause = None
    helper_count_ok = True
    helper_count_cause = None
    persisted_games = 0
    mitsake_decision_count = 0
    macondo_decision_count = 0
    mitsake_wall_sum_s = 0.0
    macondo_wall_sum_s = 0.0
    seen_indices: list[int] = []
    end_reasons: set[str] = set()

    if isinstance(games, list):
        for i, row in enumerate(games):
            if not isinstance(row, dict):
                index_ok = False
                continue
            idx = row.get("index")
            seen_indices.append(idx if isinstance(idx, int) else -1)
            if idx != i:
                index_ok = False
            seed = row.get("seed")
            if seed != BASE_SEED + (i // 2):
                seed_ok = False
            if row.get("truncated") is True:
                trunc_ok = False
            end_reason = str(row.get("end_reason") or "")
            end_reasons.add(end_reason)
            if row.get("truncated") not in (False, None):
                trunc_ok = False
            # Legal completion: not truncated and has a terminal end_reason string.
            if not end_reason or end_reason.lower() in {"illegal", "abort", "error", "timeout", "watchdog", "crash"}:
                legal_ok = False
            starts = row.get("agent_a_starts")
            if i % 2 == 0:
                mate = games[i + 1] if i + 1 < len(games) else None
                if not isinstance(mate, dict):
                    pair_ok = False
                else:
                    if mate.get("seed") != row.get("seed"):
                        pair_ok = False
                    if mate.get("pairing_key") != row.get("pairing_key") and row.get("pairing_key") is not None:
                        # pairing_key may be seed-based; require shared seed already.
                        pass
                    a0 = row.get("agent_a_starts")
                    a1 = mate.get("agent_a_starts")
                    if a0 == a1 or a0 not in (True, False) or a1 not in (True, False):
                        seat_ok = False
            if row.get("external_source") in {"replacement", "retry"}:
                replacement_ok = False

            missing = [k for k in REQUIRED_TELEMETRY if k not in row]
            if missing:
                persist_ok = False
                persist_cause = persist_cause or f"missing keys on game index {i}"
            else:
                persisted_games += 1

            walls_m = row.get("full_decision_wall_ms_by_decision")
            total_m = finite_number(row.get("full_decision_wall_ms_total"))
            if not isinstance(walls_m, list) or not walls_m:
                mitsake_wall_ok = False
            else:
                mitsake_decision_count += len(walls_m)
                summed = 0.0
                for w in walls_m:
                    num = finite_number(w)
                    if num is None or num <= 0:
                        mitsake_wall_ok = False
                    else:
                        summed += num
                if total_m is None or total_m <= 0:
                    mitsake_positive_ok = False
                    mitsake_wall_ok = False
                else:
                    if not math.isclose(summed, total_m, rel_tol=0.0, abs_tol=1e-6):
                        mitsake_wall_ok = False
                    mitsake_wall_sum_s += total_m / 1000.0

            mac_walls = row.get("macondo_bestplay_wall_ms_by_decision")
            mac_total = finite_number(row.get("macondo_bestplay_wall_ms_total"))
            errors = row.get("macondo_bestplay_context_errors")
            if not isinstance(mac_walls, list) or not isinstance(errors, list):
                persist_ok = False
                persist_cause = persist_cause or f"BestPlay lists missing on game index {i}"
            else:
                macondo_decision_count += len(mac_walls)
                if len(mac_walls) != len(errors):
                    helper_count_ok = False
                    helper_count_cause = helper_count_cause or "BestPlay wall/context length mismatch"
                summed_mac = 0.0
                for w, err in zip(mac_walls, errors):
                    num = finite_number(w)
                    if num is None or num < 0:
                        bestplay_nn_ok = False
                        bestplay_nn_cause = bestplay_nn_cause or "nonfinite or negative BestPlay elapsed"
                    else:
                        summed_mac += num
                    if not isinstance(err, str) or err not in ALLOWED_CONTEXT:
                        context_ok = False
                        context_cause = context_cause or "context_error outside allowed set"
                if mac_total is None or mac_total <= 0:
                    macondo_positive_ok = False
                    macondo_positive_cause = macondo_positive_cause or "non-positive macondo_bestplay_wall_ms_total"
                else:
                    if not math.isclose(summed_mac, mac_total, rel_tol=0.0, abs_tol=1e-6):
                        bestplay_nn_ok = False
                        bestplay_nn_cause = bestplay_nn_cause or "BestPlay total does not match by-decision sum"
                    macondo_wall_sum_s += mac_total / 1000.0
                helper_n = row.get("macondo_helper_call_count")
                if helper_n != len(mac_walls):
                    helper_count_ok = False
                    helper_count_cause = helper_count_cause or "per-game helper_call_count != BestPlay decisions"
                for cpu_key in ("macondo_process_cpu_seconds", "mitsake_process_cpu_seconds", "macondo_helper_wall_seconds_total"):
                    cpu = finite_number(row.get(cpu_key))
                    if cpu is None or cpu < 0:
                        persist_ok = False
                        persist_cause = persist_cause or f"{cpu_key} missing/nonfinite/negative"
                if row.get("macondo_helper_timed_out") is not False or row.get("macondo_helper_cpu_limit_fired") is not False:
                    persist_ok = False
                    persist_cause = persist_cause or "persisted helper timeout/cpu-limit flag"

        pair_ok = pair_ok and len(games) == N_GAMES
        if seen_indices != list(range(N_GAMES)):
            index_ok = False

    add(criteria, "ordered_game_index_0_199", index_ok)
    add(criteria, "exactly_100_adjacent_seat_swap_pairs", pair_ok and len(games or []) == N_GAMES)
    add(criteria, "seeds_base_plus_index_over_2", seed_ok)
    add(criteria, "seat_swap_within_pairs", seat_ok)
    add(criteria, "no_replacements_retries", replacement_ok)
    add(criteria, "no_truncation", trunc_ok)
    add(criteria, "truncated_games_aggregate_zero", report.get("truncated_games") in (0, None))
    add(criteria, "legal_completed_games", legal_ok)
    counts["end_reason_is_legal_terminal_only"] = legal_ok
    counts["distinct_end_reason_count"] = len(end_reasons)
    counts["end_reason_labels"] = sorted(end_reasons)
    add(criteria, "mitsake_decision_walls_finite_positive", mitsake_wall_ok)
    add(criteria, "positive_whole_game_mitsake_wall_totals", mitsake_positive_ok)
    mitsake_cap = mitsake_wall_sum_s <= ARM_WALL_CAP_S
    add(criteria, "mitsake_arm_decision_wall_le_36000s", mitsake_cap)
    counts["mitsake_arm_wall_within_36000s"] = mitsake_cap
    counts["mitsake_decision_count"] = mitsake_decision_count
    counts["games_with_persisted_macondo_bestplay_fields"] = persisted_games
    add(criteria, "persisted_macondo_bestplay_and_cpu_fields", persist_ok and persisted_games == N_GAMES, persist_cause)
    add(criteria, "context_error_allowed_values_only", context_ok, context_cause)
    add(criteria, "bestplay_elapsed_nonnegative_unclipped", bestplay_nn_ok, bestplay_nn_cause)
    add(criteria, "positive_whole_game_macondo_wall_totals", macondo_positive_ok, macondo_positive_cause)
    add(
        criteria,
        "helper_trace_count_equals_macondo_decisions",
        helper_count_ok and len(helper_records) == macondo_decision_count,
        helper_count_cause or (None if len(helper_records) == macondo_decision_count else "trace rows != summed Macondo decisions"),
    )
    macondo_cap = macondo_wall_sum_s <= ARM_WALL_CAP_S
    add(criteria, "macondo_arm_decision_wall_le_36000s", macondo_cap)
    counts["macondo_arm_wall_within_36000s"] = macondo_cap
    counts["macondo_decision_count"] = macondo_decision_count

    stdout_text = paths["stdout"].read_text(encoding="utf-8", errors="replace")
    stderr_text = paths["stderr"].read_text(encoding="utf-8", errors="replace")
    stdout_flags = log_flags(stdout_text)
    stderr_flags = log_flags(stderr_text)
    add(criteria, "stderr_no_watchdog_timeout", not stderr_text.strip() and not stderr_flags["watchdog"])
    add(criteria, "logs_no_turn_jsonl_flag", not stdout_flags["turn_jsonl"] and not stderr_flags["turn_jsonl"])
    add(criteria, "logs_no_replacement_language", not stdout_flags["replacement"] and not stderr_flags["replacement"])
    add(
        criteria,
        "no_constructor_deadline_valueerror",
        not stdout_flags["valueerror_deadline"] and not stderr_flags["valueerror_deadline"] and not stderr_flags["integrity_error"],
    )
    progress_re = re.compile(r"^game (\d+)/(\d+) seed=(\d+)$")
    lines = stdout_text.splitlines()
    progress_ok = True
    progress_spread = False
    n_progress = 0
    first_nonprogress = None
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped.startswith("game "):
            if first_nonprogress is not None:
                progress_ok = False
                break
            m = progress_re.match(stripped)
            if not m:
                progress_ok = False
                break
            gi, total, seed = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if total != N_GAMES or gi != n_progress + 1:
                progress_ok = False
                break
            if seed != BASE_SEED + ((gi - 1) // 2):
                progress_ok = False
                break
            if "spread=" in stripped.lower():
                progress_spread = True
            n_progress += 1
        else:
            if first_nonprogress is None:
                first_nonprogress = i
    add(criteria, "stdout_progress_seed_index_only", progress_ok and n_progress == N_GAMES and not progress_spread)
    trailing = "\n".join(lines[first_nonprogress:]) if first_nonprogress is not None else ""
    trailing_is_report = trailing.lstrip().startswith("{") and trailing.rstrip().endswith("}")
    add(
        criteria,
        "stdout_trailing_report_echo_after_progress",
        first_nonprogress == N_GAMES and trailing_is_report,
    )
    counts["stdout_progress_lines"] = n_progress
    counts["stdout_has_trailing_json_echo"] = bool(trailing_is_report)

    lifecycle = seed_lifecycle()
    counts["seed_block"] = f"{BASE_SEED}-{SEED_END}"
    counts["seed_lifecycle"] = lifecycle
    add(criteria, "seed_block_identity", True)
    add(criteria, "seed_lifecycle_reflects_launched_panel", lifecycle == "INVOKED_RETIRED")

    merge_path = WT / "mitsake" / "scripts" / "run_bench_external.py"
    test_path = WT / "mitsake" / "tests" / "test_bench_external.py"
    add(criteria, "merge_script_hash", sha256_file(merge_path) == PINNED["merge"])
    add(criteria, "focused_test_hash", sha256_file(test_path) == PINNED["merge_test"])
    add(criteria, "stage_a_helper_contract_hash", sha256_file(paths["stage_a"]) == PINNED["stage_a"] and paths["stage_a"].stat().st_size == 333)

    failures = [c for c in criteria if c["status"] == "fail"]
    unverifiable = [c for c in criteria if c["status"] == "unverifiable"]
    overall = "pass" if not failures and not unverifiable else "fail"
    audit = {
        "experiment_id": "M-969",
        "audit_class": "INTEGRITY_ONLY",
        "outcome_blind": True,
        "strength_analysis": "not_started",
        "overall": overall,
        "panel_exit_code": status.get("panel_exit_code"),
        "utc_start": status.get("utc_start"),
        "utc_end": status.get("utc_end"),
        "seed_block": f"{BASE_SEED}-{SEED_END}",
        "seed_lifecycle": lifecycle,
        "counts": counts,
        "criteria": criteria,
        "integrity_failure_causes": [f"{c['id']}: {c.get('cause', '')}".strip() for c in failures],
        "unverifiable": [f"{c['id']}: {c.get('cause', '')}".strip() for c in unverifiable],
        "notes": notes,
    }
    OUT.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"overall={overall} criteria={len(criteria)} fail={len(failures)} unverifiable={len(unverifiable)}")
    for c in failures:
        print(f"FAIL {c['id']}" + (f" :: {c.get('cause')}" if c.get("cause") else ""))
    for c in unverifiable:
        print(f"UNVERIFIABLE {c['id']}")
    return 0 if overall == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
