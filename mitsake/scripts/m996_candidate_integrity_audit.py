"""Outcome-blind artifact integrity audit for completed M-996 candidate arm only.

Never prints or persists scores, spreads, W-D-L, move choices, timing magnitudes, or other
outcome-derived metrics. Exposes only PASS/FAIL, structural counts, and error categories.
Does not open stdout/stderr logs, GCG, or NWL23 text files.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SCRIPTS = ROOT / "mitsake" / "scripts"

EXPERIMENT_ID = "M-996-candidate"
ARM_LABEL = "candidate"
BASE_SEED = 20301075
SEED_LAST = 20301094
N_CLUSTERS = 20
N_GAMES = 40
DEADLINE_MS = 2500
CANDIDATE_TRIALS = 64
CANDIDATE_COUNT = 6
REQUIRED_HEAD = "cf6cd80f7ba9545256b1a399a4bfde6c51121958"
WT = Path(r"C:\GitHub\scrabble-wt-m964-helper-deadline")

PINNED = {
    "prereg": "0e221c02afd385c5143d3247df345e498f38a20cc2da5cae6ccf49101c407db2",
    "manifest": "329ee78e0e9648ac4bc9a14016042e08249a09dd1a23a93a375df9601606813c",
    "launcher": "e66d2b7b6d072f2c14c6365a6f04a72c896311bcd1d03e2e0e8386e989fd9bdf",
    "m996_wrapper": "3b7b80d74ae4ce9e57d1fa94da0514af9962c108aa2013c4d7e1e4cbeeae7f25",
    "reference_wrapper": "01c35edf2e741215e23d90d53845d2786d652d3e7e1bd8113b2b3e4d96e9de1a",
    "pyd": "f5e2e43cb543b582fa65d1a954e3d4486193510ff88ce802ef37871661ecbf85",
    "helper": "5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54",
    "helper_m963": "a71a1a830d35479bdce880bac6b5ecd2b51d14b1fe61564ad9c6f8c7b7267e7d",
    "macondo": "25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070",
    "kwg": "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba",
    "klv2": "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa",
    "merge": "3f67e6957dddd72c0143a15e7e0cdcf4bba326c21994d81ac477595dc7ed93fa",
    "merge_test": "6ff85107df358cc7d5b25a6081ad186e15dc5b1b957467fc60fe9d3783da640c",
}
HELPER_EXE_NAME = "macondo-cgp-bot-v0.13.9-context-bound-m964.exe"
ILLEGAL_END = frozenset(
    {
        "illegal",
        "abort",
        "error",
        "timeout",
        "watchdog",
        "crash",
        "",
    }
)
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
ALLOWED_CONTEXT = frozenset({"", "context deadline exceeded"})
MACONDO_AGENT_IDS = frozenset({"macondo", "macondo-elite"})
PRIVATE_RACK_FIELDS = frozenset(
    {
        "acting_rack_before",
        "macondo_rack",
        "opponent_rack",
        "hidden_rack",
        "rack_contents",
        "private_view",
        "bag_order",
    }
)
SEARCH_ROOT_FIELDS = ("public_view_before", "acting_rack_before", "move_before")

PATHS = {
    "results": EXP / "M-996_candidate_results.json",
    "turns": EXP / "M-996_candidate_turns.jsonl",
    "trace": EXP / "M-996_candidate_helper_trace.jsonl",
    "status": EXP / "M-996_candidate_process_status.json",
    "prereg": EXP / "M-996_search_budget_paired_screen_preregistration.md",
    "manifest": EXP / "M-996_source_freeze_manifest.json",
    "launcher": SCRIPTS / "m996_run_arm.ps1",
    "wrapper": SCRIPTS / "m996_paired_panel.py",
}


def _load_scripts_module(name: str, filename: str) -> Any:
    path = SCRIPTS / filename
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_text_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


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


def add_failure(failures: list[str], message: str) -> None:
    failures.append(message)


def parse_utc(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def _final_scores_present(row: dict[str, Any]) -> bool:
    score_a = row.get("score_a")
    score_b = row.get("score_b")
    if isinstance(score_a, int) and not isinstance(score_a, bool):
        if isinstance(score_b, int) and not isinstance(score_b, bool):
            return True
    score_search = row.get("score_search")
    score_opponent = row.get("score_opponent")
    if isinstance(score_search, int) and not isinstance(score_search, bool):
        if isinstance(score_opponent, int) and not isinstance(score_opponent, bool):
            return True
    scores = row.get("scores")
    if isinstance(scores, list) and len(scores) >= 2:
        if all(isinstance(x, int) and not isinstance(x, bool) for x in scores[:2]):
            return True
    return False


def _paths_match(left: Path, right: Path) -> bool:
    try:
        return left.resolve() == right.resolve()
    except OSError:
        return left.name == right.name


def seed_lifecycle() -> str:
    text = (ROOT / "docs" / "plan" / "benchmark-seeds.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith(f"| {BASE_SEED} |"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            return parts[3] if len(parts) > 3 else "MISSING"
    return "MISSING"


def _candidate_arm_manifest_ok(candidate_arm: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    expected_triplets = (
        ("candidates", CANDIDATE_COUNT),
        ("trials", CANDIDATE_TRIALS),
        ("rollout_depth", 1),
        ("total_decision_deadline_ms", DEADLINE_MS),
    )
    for key, expected in expected_triplets:
        if candidate_arm.get(key) != expected:
            errors.append(f"freeze manifest candidate.{key} != preregistered")
    for key, expected in (
        ("rollout_utility", "legacy"),
        ("reply_eval", "max_score"),
    ):
        if candidate_arm.get(key) != expected:
            errors.append(f"freeze manifest candidate.{key} != preregistered")
    return errors


def audit_freeze_and_pins(failures: list[str], counts: dict[str, Any]) -> None:
    required = [
        PATHS["results"],
        PATHS["turns"],
        PATHS["trace"],
        PATHS["status"],
        PATHS["prereg"],
        PATHS["manifest"],
        PATHS["launcher"],
        PATHS["wrapper"],
    ]
    if not all(p.is_file() for p in required):
        missing = [str(p) for p in required if not p.is_file()]
        add_failure(failures, f"missing required artifact(s): {', '.join(missing)}")
        return

    checked = 0
    pin_specs = [
        (PATHS["prereg"], PINNED["prereg"]),
        (PATHS["manifest"], PINNED["manifest"]),
        (PATHS["launcher"], PINNED["launcher"]),
        (PATHS["wrapper"], PINNED["m996_wrapper"]),
    ]
    for path, expected in pin_specs:
        checked += 1
        if sha256_file(path) != expected:
            add_failure(failures, f"pin hash mismatch: {path.name}")

    manifest = read_text_json(PATHS["manifest"])
    native = manifest.get("native_extension") if isinstance(manifest.get("native_extension"), dict) else {}
    native_path = Path(str(native.get("path") or ""))
    checked += 1
    if not native_path.is_file() or sha256_file(native_path) != PINNED["pyd"]:
        add_failure(failures, "native extension hash mismatch vs freeze manifest")
    opp = manifest.get("opponent_and_lexicon") if isinstance(manifest.get("opponent_and_lexicon"), dict) else {}
    for key, pinned in (
        ("macondo_sha256", PINNED["macondo"]),
        ("helper_sha256", PINNED["helper"]),
        ("nwl23_kwg_sha256", PINNED["kwg"]),
        ("nwl23_klv2_sha256", PINNED["klv2"]),
    ):
        checked += 1
        if opp.get(key) != pinned:
            add_failure(failures, f"freeze manifest {key} != pinned")

    inst = manifest.get("instrumentation") if isinstance(manifest.get("instrumentation"), dict) else {}
    checked += 1
    if inst.get("m996_panel_wrapper_sha256") != PINNED["m996_wrapper"]:
        add_failure(failures, "freeze manifest m996_panel_wrapper_sha256 mismatch")
    checked += 1
    if inst.get("m966_reference_wrapper_sha256") != PINNED["reference_wrapper"]:
        add_failure(failures, "freeze manifest reference wrapper sha256 mismatch")
    seeds = manifest.get("seeds") if isinstance(manifest.get("seeds"), dict) else {}
    if seeds.get("base_seed") != BASE_SEED or seeds.get("last_seed") != SEED_LAST or seeds.get("clusters") != N_CLUSTERS:
        add_failure(failures, "freeze manifest seed block does not match prereg")
    candidate_arm = (manifest.get("arms") or {}).get("candidate") if isinstance(manifest.get("arms"), dict) else {}
    if not isinstance(candidate_arm, dict):
        add_failure(failures, "freeze manifest candidate arm missing")
    else:
        for msg in _candidate_arm_manifest_ok(candidate_arm):
            add_failure(failures, msg)

    workers = manifest.get("workers_and_clock") if isinstance(manifest.get("workers_and_clock"), dict) else {}
    if workers.get("MITSAKE_SEARCH_PARALLEL_WORKERS") != "1":
        add_failure(failures, "freeze manifest MITSAKE_SEARCH_PARALLEL_WORKERS != 1")

    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=WT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    if head != REQUIRED_HEAD:
        add_failure(failures, f"worktree HEAD {head!r} != {REQUIRED_HEAD}")

    ref_wrapper = WT / "mitsake" / "scripts" / "m962_outcome_blind_panel.py"
    checked += 1
    if not ref_wrapper.is_file() or sha256_file(ref_wrapper) != PINNED["reference_wrapper"]:
        add_failure(failures, "frozen reference wrapper hash mismatch")

    merge_path = WT / "mitsake" / "scripts" / "run_bench_external.py"
    test_path = WT / "mitsake" / "tests" / "test_bench_external.py"
    checked += 2
    if sha256_file(merge_path) != PINNED["merge"]:
        add_failure(failures, "run_bench_external.py hash mismatch")
    if sha256_file(test_path) != PINNED["merge_test"]:
        add_failure(failures, "test_bench_external.py hash mismatch")

    counts["freeze_paths_checked"] = checked
    counts["seed_lifecycle"] = seed_lifecycle()
    if counts["seed_lifecycle"] not in ("INVOKED_RETIRED", "CONSUMED"):
        add_failure(
            failures,
            f"seed lifecycle {counts['seed_lifecycle']!r} expected INVOKED_RETIRED or CONSUMED",
        )


def audit_process_status(failures: list[str], counts: dict[str, Any]) -> None:
    status = read_text_json(PATHS["status"])
    if status.get("exit_code") != 0:
        add_failure(failures, f"launcher exit_code {status.get('exit_code')!r} != 0")
    for key in (
        "results_json_exists",
        "turns_jsonl_exists",
        "helper_trace_jsonl_exists",
    ):
        if status.get(key) is not True:
            add_failure(failures, f"process_status {key} is not true")
    try:
        start = parse_utc(str(status["utc_start"]))
        end = parse_utc(str(status["utc_end"]))
        if end < start:
            add_failure(failures, "process_status utc_end before utc_start")
    except (KeyError, ValueError):
        add_failure(failures, "process_status utc window not parseable")


def audit_panel_and_games(failures: list[str], counts: dict[str, Any]) -> dict[str, Any] | None:
    analysis = _load_scripts_module("m996_paired_strength_analysis", "m996_paired_strength_analysis.py")
    panel = read_text_json(PATHS["results"])
    if panel.get("experiment_id") != EXPERIMENT_ID:
        add_failure(failures, f"experiment_id {panel.get('experiment_id')!r} != {EXPERIMENT_ID!r}")

    try:
        analysis.validate_m996_arm_panel(panel, label=ARM_LABEL, expected_trials=CANDIDATE_TRIALS)
    except analysis.AnalysisError as exc:
        add_failure(failures, f"arm panel package/provenance: {exc}")

    try:
        games_detail = analysis.validate_panel_structure(
            panel,
            label=ARM_LABEL,
            base_seed=BASE_SEED,
            games=N_GAMES,
        )
    except analysis.AnalysisError as exc:
        add_failure(failures, f"games_detail structure: {exc}")
        games_detail = panel.get("games_detail") if isinstance(panel.get("games_detail"), list) else []

    turn_registered = panel.get("turn_telemetry_jsonl")
    if not isinstance(turn_registered, str) or not turn_registered.strip():
        add_failure(failures, "turn_telemetry_jsonl missing on panel JSON")
    elif not _paths_match(Path(turn_registered), PATHS["turns"]):
        add_failure(failures, "panel turn_telemetry_jsonl path != audit turns path")

    m996_prov = panel.get("m996_provenance")
    if not isinstance(m996_prov, dict):
        add_failure(failures, "m996_provenance missing")
    else:
        prov_turn = m996_prov.get("turn_telemetry_jsonl")
        if not isinstance(prov_turn, str) or not _paths_match(Path(prov_turn), PATHS["turns"]):
            add_failure(failures, "m996_provenance.turn_telemetry_jsonl path mismatch")
        if m996_prov.get("wrapper_sha256") != PINNED["m996_wrapper"]:
            add_failure(failures, "m996_provenance.wrapper_sha256 != pinned m996 wrapper")
        if sha256_file(PATHS["wrapper"]) != m996_prov.get("wrapper_sha256"):
            add_failure(failures, "live m996 wrapper file hash != panel m996_provenance.wrapper_sha256")
        if m996_prov.get("reference_wrapper_sha256") != PINNED["reference_wrapper"]:
            add_failure(failures, "m996_provenance.reference_wrapper_sha256 mismatch")
        if m996_prov.get("required_head") != REQUIRED_HEAD:
            add_failure(failures, "m996_provenance.required_head mismatch")

    if panel.get("truncated_games") not in (0, None):
        add_failure(failures, f"truncated_games={panel.get('truncated_games')!r}")

    seat_ok = True
    pair_ok = True
    seed_counts: Counter[int] = Counter()
    end_reasons: set[str] = set()
    mitsake_decisions = 0
    macondo_decisions = 0
    persisted_telemetry_games = 0

    if isinstance(games_detail, list) and len(games_detail) == N_GAMES:
        for i, row in enumerate(games_detail):
            if not isinstance(row, dict):
                add_failure(failures, f"games_detail row {i} not an object")
                continue
            if row.get("index") != i:
                add_failure(failures, f"games_detail index {row.get('index')!r} != positional {i}")
            seed = row.get("seed")
            if isinstance(seed, int):
                seed_counts[seed] += 1
            end_reason = str(row.get("end_reason") or "")
            end_reasons.add(end_reason)
            if row.get("truncated") is True or row.get("truncated") not in (False, None):
                add_failure(failures, f"game_index {i}: truncated field invalid")
            if not end_reason.strip() or end_reason.lower() in ILLEGAL_END:
                add_failure(failures, f"game_index {i}: illegal or missing end_reason")
            if not _final_scores_present(row):
                add_failure(failures, f"game_index {i}: missing final integer scores")
            if row.get("external_source") in {"replacement", "retry"}:
                add_failure(failures, f"game_index {i}: replacement/retry external_source")

            missing = [k for k in REQUIRED_TELEMETRY if k not in row]
            if missing:
                add_failure(failures, f"game_index {i}: missing telemetry keys {missing}")
            else:
                persisted_telemetry_games += 1

            walls_m = row.get("full_decision_wall_ms_by_decision")
            total_m = finite_number(row.get("full_decision_wall_ms_total"))
            search_n = row.get("search_decisions")
            if not isinstance(walls_m, list) or not walls_m:
                add_failure(failures, f"game_index {i}: missing Mitsake per-decision wall list")
            else:
                mitsake_decisions += len(walls_m)
                if isinstance(search_n, int) and search_n != len(walls_m):
                    add_failure(
                        failures,
                        f"game_index {i}: search_decisions {search_n} != wall list length {len(walls_m)}",
                    )
                summed = 0.0
                for w in walls_m:
                    num = finite_number(w)
                    if num is None or num <= 0:
                        add_failure(failures, f"game_index {i}: non-positive Mitsake decision wall entry")
                    else:
                        summed += num
                if total_m is None or total_m <= 0:
                    add_failure(failures, f"game_index {i}: non-positive Mitsake wall total")
                elif not math.isclose(summed, total_m, rel_tol=0.0, abs_tol=1e-6):
                    add_failure(failures, f"game_index {i}: Mitsake wall total != by-decision sum")

            mac_walls = row.get("macondo_bestplay_wall_ms_by_decision")
            errors = row.get("macondo_bestplay_context_errors")
            mac_total = finite_number(row.get("macondo_bestplay_wall_ms_total"))
            if not isinstance(mac_walls, list) or not isinstance(errors, list):
                add_failure(failures, f"game_index {i}: Macondo BestPlay lists missing")
            else:
                macondo_decisions += len(mac_walls)
                if len(mac_walls) != len(errors):
                    add_failure(failures, f"game_index {i}: BestPlay wall/context length mismatch")
                if row.get("macondo_helper_call_count") != len(mac_walls):
                    add_failure(failures, f"game_index {i}: helper_call_count != BestPlay decisions")
                summed_mac = 0.0
                for w, err in zip(mac_walls, errors):
                    num = finite_number(w)
                    if num is None or num < 0:
                        add_failure(failures, f"game_index {i}: invalid Macondo BestPlay elapsed")
                    else:
                        summed_mac += num
                    if not isinstance(err, str) or err not in ALLOWED_CONTEXT:
                        add_failure(failures, f"game_index {i}: disallowed context_error value")
                if mac_total is None or mac_total <= 0:
                    add_failure(failures, f"game_index {i}: non-positive Macondo wall total")
                elif not math.isclose(summed_mac, mac_total, rel_tol=0.0, abs_tol=1e-6):
                    add_failure(failures, f"game_index {i}: Macondo wall total != by-decision sum")
                if row.get("macondo_helper_timed_out") is not False or row.get("macondo_helper_cpu_limit_fired") is not False:
                    add_failure(failures, f"game_index {i}: helper timeout/cpu-limit flag set")

            wall_game = finite_number(row.get("wall_seconds"))
            if wall_game is None or wall_game <= 0:
                add_failure(failures, f"game_index {i}: wall_seconds missing or non-positive")

            if i % 2 == 0:
                mate = games_detail[i + 1] if i + 1 < len(games_detail) else None
                if not isinstance(mate, dict):
                    pair_ok = False
                else:
                    if mate.get("seed") != row.get("seed"):
                        pair_ok = False
                    a0 = row.get("agent_a_starts")
                    a1 = mate.get("agent_a_starts")
                    if a0 == a1 or a0 not in (True, False) or a1 not in (True, False):
                        seat_ok = False

    else:
        add_failure(failures, f"games_detail length != {N_GAMES}")

    expected_seeds = set(range(BASE_SEED, SEED_LAST + 1))
    found_seeds = set(seed_counts)
    if found_seeds != expected_seeds:
        add_failure(
            failures,
            f"seed cluster set mismatch expected {BASE_SEED}-{SEED_LAST} got {sorted(found_seeds)}",
        )
    if any(count != 2 for count in seed_counts.values()):
        dup = {s: c for s, c in seed_counts.items() if c != 2}
        add_failure(failures, f"seat-swap seed multiplicity != 2 per cluster: {dup}")
    if not seat_ok:
        add_failure(failures, "seat_swap_within_pairs failed")
    if not pair_ok:
        add_failure(failures, "adjacent seat-swap pair seed alignment failed")

    counts["complete_games"] = len(games_detail) if isinstance(games_detail, list) else 0
    counts["seed_clusters"] = len(seed_counts)
    counts["distinct_end_reason_count"] = len(end_reasons)
    counts["end_reason_labels"] = sorted(end_reasons)
    counts["games_with_persisted_telemetry"] = persisted_telemetry_games
    counts["mitsake_decision_count"] = mitsake_decisions
    counts["macondo_decision_count"] = macondo_decisions
    return panel


def audit_turn_telemetry(failures: list[str], counts: dict[str, Any], panel: dict[str, Any] | None) -> list[dict[str, Any]]:
    diag = _load_scripts_module("m996_turn_diagnostic", "m996_turn_diagnostic.py")
    panel_errors = diag.validate_panel(
        panel or {},
        experiment_id=EXPERIMENT_ID,
        base_seed=BASE_SEED,
        games=N_GAMES,
    )
    for err in panel_errors:
        add_failure(failures, f"turn panel flags: {err}")

    events, turn_errors = diag.load_turn_jsonl(PATHS["turns"], base_seed=BASE_SEED, games=N_GAMES)
    for err in turn_errors:
        add_failure(failures, f"turn jsonl: {err}")

    raw = PATHS["turns"].read_bytes()
    if not raw.endswith(b"\n"):
        add_failure(failures, "turn jsonl missing trailing newline")

    search_rows = 0
    macondo_rows = 0
    by_game_search: dict[int, int] = defaultdict(int)
    by_game_mac: dict[int, int] = defaultdict(int)
    schema_versions: Counter[Any] = Counter()
    exp_ids: Counter[Any] = Counter()

    for line_no, row in enumerate(events, start=1):
        schema_versions[row.get("schema_version")] += 1
        exp_ids[row.get("experiment_id")] += 1
        if row.get("experiment_id") != EXPERIMENT_ID:
            add_failure(failures, f"turn line {line_no}: experiment_id mismatch")
        agent = row.get("agent_id")
        game_index = int(row["game_index"])
        elapsed = finite_number(row.get("decision_elapsed_ms"))
        if elapsed is None or elapsed <= 0:
            add_failure(failures, f"turn line {line_no}: decision_elapsed_ms not positive finite")

        if agent == "search":
            search_rows += 1
            by_game_search[game_index] += 1
            for field in SEARCH_ROOT_FIELDS:
                if field not in row:
                    add_failure(failures, f"turn line {line_no}: search turn missing {field}")
            if row.get("macondo_rack") is not None:
                add_failure(failures, f"turn line {line_no}: macondo_rack on search turn")
            view = row.get("public_view_before")
            if not isinstance(view, dict):
                add_failure(failures, f"turn line {line_no}: public_view_before missing on search turn")
            else:
                try:
                    diag.sanitize_public_view(view)
                except ValueError as exc:
                    add_failure(failures, f"turn line {line_no}: public_view_before invalid ({exc})")
        elif agent in MACONDO_AGENT_IDS:
            macondo_rows += 1
            by_game_mac[game_index] += 1
            leaked = PRIVATE_RACK_FIELDS.intersection(row)
            if leaked:
                add_failure(failures, f"turn line {line_no}: Macondo turn leaks private fields {sorted(leaked)}")
        else:
            add_failure(failures, f"turn line {line_no}: unexpected agent_id {agent!r}")

    if schema_versions != Counter({1: len(events)}):
        add_failure(failures, f"turn schema_version counts unexpected: {dict(schema_versions)}")
    if exp_ids != Counter({EXPERIMENT_ID: len(events)}):
        add_failure(failures, "turn experiment_id counts inconsistent")

    games_detail = (panel or {}).get("games_detail")
    if isinstance(games_detail, list):
        for row in games_detail:
            if not isinstance(row, dict):
                continue
            gi = int(row["index"])
            expected_search = len(row.get("full_decision_wall_ms_by_decision") or [])
            if by_game_search.get(gi, 0) != expected_search:
                add_failure(
                    failures,
                    f"game_index {gi}: search turn rows {by_game_search.get(gi, 0)} != Mitsake decisions {expected_search}",
                )
            expected_mac = len(row.get("macondo_bestplay_wall_ms_by_decision") or [])
            if by_game_mac.get(gi, 0) != expected_mac:
                add_failure(
                    failures,
                    f"game_index {gi}: Macondo turn rows {by_game_mac.get(gi, 0)} != BestPlay decisions {expected_mac}",
                )

    counts["turn_jsonl_lines"] = len(events)
    counts["search_turn_rows"] = search_rows
    counts["macondo_turn_rows"] = macondo_rows
    return events


def audit_helper_trace(failures: list[str], counts: dict[str, Any], macondo_decision_count: int) -> None:
    raw = PATHS["trace"].read_bytes()
    if not raw.endswith(b"\n"):
        add_failure(failures, "helper trace missing trailing newline")
    records: list[dict[str, Any]] = []
    for line_no, line in enumerate(raw.decode("utf-8").splitlines(), start=1):
        if not line.strip():
            add_failure(failures, f"helper trace blank line {line_no}")
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            add_failure(failures, f"helper trace non-JSON line {line_no}")
            continue
        if not isinstance(rec, dict):
            add_failure(failures, f"helper trace non-object line {line_no}")
            continue
        records.append(rec)
        if rec.get("returncode") != 0:
            add_failure(failures, f"helper trace line {line_no}: returncode != 0")
        if rec.get("timed_out") is not False or rec.get("cpu_limit_fired") is not False:
            add_failure(failures, f"helper trace line {line_no}: watchdog/timeout flag set")
        exe = Path(str(rec.get("executable") or "")).name.lower()
        if exe != HELPER_EXE_NAME.lower():
            add_failure(failures, f"helper trace line {line_no}: unexpected executable name")
        digest = str(rec.get("executable_sha256") or rec.get("sha256") or "")
        if digest and digest != PINNED["helper"]:
            add_failure(failures, f"helper trace line {line_no}: helper sha mismatch")
        if PINNED["helper_m963"] in str(rec.get("executable") or "").lower():
            add_failure(failures, f"helper trace line {line_no}: m963 helper path used")
        for field in ("wall_seconds", "user_cpu_seconds", "kernel_cpu_seconds"):
            num = finite_number(rec.get(field))
            if num is None or num < 0:
                add_failure(failures, f"helper trace line {line_no}: {field} invalid")

    if len(records) != macondo_decision_count:
        add_failure(
            failures,
            f"helper trace records {len(records)} != macondo_decision_count {macondo_decision_count}",
        )
    counts["helper_trace_records"] = len(records)


def main() -> int:
    mitsake_root = ROOT / "mitsake"
    if str(mitsake_root) not in sys.path:
        sys.path.insert(0, str(mitsake_root))

    failures: list[str] = []
    counts: dict[str, Any] = {"arm": ARM_LABEL, "experiment_id": EXPERIMENT_ID}

    audit_freeze_and_pins(failures, counts)
    audit_process_status(failures, counts)
    panel = audit_panel_and_games(failures, counts)
    audit_turn_telemetry(failures, counts, panel)
    audit_helper_trace(failures, counts, int(counts.get("macondo_decision_count") or 0))

    if failures:
        print("M-996 candidate integrity FAIL")
        for cause in failures:
            print(cause)
        return 1

    print("M-996 candidate integrity PASS")
    print(
        "counts: "
        + json.dumps(
            {
                "complete_games": counts["complete_games"],
                "seed_clusters": counts["seed_clusters"],
                "seed_block": f"{BASE_SEED}-{SEED_LAST}",
                "seed_lifecycle": counts.get("seed_lifecycle"),
                "turn_jsonl_lines": counts["turn_jsonl_lines"],
                "search_turn_rows": counts["search_turn_rows"],
                "macondo_turn_rows": counts["macondo_turn_rows"],
                "mitsake_decision_count": counts["mitsake_decision_count"],
                "macondo_decision_count": counts["macondo_decision_count"],
                "helper_trace_records": counts["helper_trace_records"],
                "games_with_persisted_telemetry": counts["games_with_persisted_telemetry"],
                "distinct_end_reason_count": counts["distinct_end_reason_count"],
                "end_reason_labels": counts["end_reason_labels"],
                "freeze_paths_checked": counts["freeze_paths_checked"],
                "candidate_trials": CANDIDATE_TRIALS,
                "candidate_count": CANDIDATE_COUNT,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())