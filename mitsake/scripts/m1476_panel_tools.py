"""M1476 outcome-blind integrity, lifecycle, and paired analysis tools."""
from __future__ import annotations

import datetime
import hashlib
import json
import platform
import random
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"
N = 100
BASE = 20304456
SMOKE = 20304556
RESAMPLES = 20_000

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paths(prefix: str, arm: str) -> dict[str, Path]:
    stem = f"M1476_{prefix}_{arm}"
    return {k: EXP / f"{stem}_{s}" for k, s in (
        ("panel", "panel.json"), ("progress", "progress.jsonl"),
        ("turns", "turns.jsonl"), ("stdout", "stdout.log"),
        ("stderr", "stderr.log"), ("exit", "exit.json"), ("audit", "audit.json"))}


def ledger_status(seed: int) -> str:
    prefix = f"| {seed} |"
    for line in LEDGER.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith(prefix):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 5:
                return cells[3]
    raise SystemExit(f"M1476 ledger row {seed} missing")


def set_ledger_status(seed: int, new_status: str, required_from: str) -> str:
    lines = LEDGER.read_text(encoding="utf-8-sig").splitlines()
    prefix = f"| {seed} |"
    found = False
    old_status = ""
    for index, line in enumerate(lines):
        if not line.startswith(prefix):
            continue
        cells = [cell for cell in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            raise SystemExit(f"M1476 ledger row {seed} malformed")
        current = cells[3].strip()
        if current != required_from:
            raise SystemExit(
                f"M1476 ledger row {seed} status {current!r}, expected {required_from!r}"
            )
        old_status = current
        cells[3] = f" {new_status} "
        lines[index] = "|" + "|".join(cells) + "|"
        found = True
        break
    if not found:
        raise SystemExit(f"M1476 ledger row {seed} missing")
    LEDGER.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return old_status


def check_ledger_initial() -> None:
    if ledger_status(BASE) != "RESERVED_NOT_INVOKED":
        raise SystemExit("M1476 main ledger row is not RESERVED_NOT_INVOKED")
    if ledger_status(SMOKE) != "RESERVED_NOT_INVOKED":
        raise SystemExit("M1476 smoke ledger row is not RESERVED_NOT_INVOKED")


def require_audit(prefix: str, arm: str) -> dict:
    path = paths(prefix, arm)["audit"]
    if not path.is_file():
        raise SystemExit(f"M1476 {prefix} {arm} audit missing")
    report = json.loads(path.read_text(encoding="utf-8-sig"))
    if report.get("stage") != "integrity_pass" or report.get("outcome_fields_excluded") is not True:
        raise SystemExit(f"M1476 {prefix} {arm} audit is not a blind pass")
    return report


def invoke_smoke() -> None:
    verify()
    check_ledger_initial()
    for arm in ("control", "candidate"):
        for key in ("panel", "progress", "turns", "stdout", "stderr", "exit", "audit"):
            if paths("smoke", arm)[key].exists():
                raise SystemExit(f"M1476 smoke output already exists: {paths('smoke', arm)[key].name}")
    set_ledger_status(SMOKE, "INVOKED_RETIRED", "RESERVED_NOT_INVOKED")
    print(json.dumps({"smoke_seed": SMOKE, "status": "INVOKED_RETIRED"}))


def invoke_main() -> None:
    require_audit("smoke", "control")
    require_audit("smoke", "candidate")
    if ledger_status(SMOKE) != "INVOKED_RETIRED":
        raise SystemExit("M1476 smoke row is not INVOKED_RETIRED")
    verify()
    for arm in ("control", "candidate"):
        for key in ("panel", "progress", "turns", "stdout", "stderr", "exit", "audit"):
            path = paths("main", arm)[key]
            if path.exists():
                raise SystemExit(f"M1476 main output already exists: {path.name}")
    for path in (EXP / "M1476_summary.json", EXP / "M1476_results.md"):
        if path.exists():
            raise SystemExit(f"M1476 main output already exists: {path.name}")
    set_ledger_status(BASE, "INVOKED_RETIRED", "RESERVED_NOT_INVOKED")
    print(json.dumps({"main_block": [BASE, BASE + N - 1], "status": "INVOKED_RETIRED"}))


def consume_main() -> None:
    verify()
    require_audit("main", "control")
    require_audit("main", "candidate")
    summary = EXP / "M1476_summary.json"
    if not summary.is_file():
        raise SystemExit("M1476 main summary missing")
    data = json.loads(summary.read_text(encoding="utf-8-sig"))
    if data.get("integrity") != "PASS_BEFORE_OUTCOME_ANALYSIS":
        raise SystemExit("M1476 summary integrity is not PASS_BEFORE_OUTCOME_ANALYSIS")
    set_ledger_status(BASE, "CONSUMED", "INVOKED_RETIRED")
    print(json.dumps({"main_block": [BASE, BASE + N - 1], "status": "CONSUMED"}))


def audit(prefix: str, arm: str, base: int, clusters: int) -> dict:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts import m1247_view_generation_audit as replay

    ps = paths(prefix, arm)
    replay.EXPERIMENT_ID, replay.BASE_SEED = f"M1476_{prefix}_{arm}", base
    replay.CLUSTERS, replay.GAMES = clusters, 2 * clusters
    replay.DECISION_LIMIT_MS = 2100.0
    replay.EXPECTED_WORKERS, replay.EXPECTED_SIU_MODEL = 4, "macondo-tf"
    panel = json.loads(ps["panel"].read_text(encoding="utf-8-sig"))
    progress = replay._read_jsonl(ps["progress"])
    turns = replay._read_jsonl(ps["turns"])
    result = replay.audit_records(panel, progress, turns)
    freeze_manifest = json.loads(
        (EXP / "M1476_source_freeze.json").read_text(encoding="utf-8-sig")
    )
    klv2_rel = ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2"
    expected = {
        "candidates": 6,
        "trials": 4,
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_canonical_unseen_order": None,
        "canonical_unseen_patch_module": None,
        "search_rollout_depth": 2 if arm == "candidate" else 1,
        "search_rollout_depth_ms_cap": 1800.0 if arm == "candidate" else 2500.0,
        "search_depth2_inner_eval": "static_equity" if arm == "candidate" else "score",
        "search_candidate_pool": "equity",
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_depth2_rack_sampling": "uniform",
        "search_depth2_allocator": "uniform",
        "search_depth2_sequential_halving": False,
        "search_depth2_pure_trials": False,
        "search_depth2_stop99": False,
        "search_pair_trial_samples": False,
        "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 20.0,
        "search_reject_score_sacrifice_override": True,
        "search_endgame_aware_eval": False,
        "search_pre_endgame_aware_eval": False,
        "search_cooperative_movegen_deadline": True,
        "search_exact_endgame_tile_threshold": 6,
        "search_exact_endgame_keep_completed_action": False,
        "search_exact_endgame_root_order": 0,
        "search_opponent_rack_model": "uniform",
        "search_equity_lead_floor": None,
        "search_immediate_rackout_override": False,
        "search_skip_sole_feasible_guard": False,
        "search_consider_exchanges": False,
        "search_cached_equity_rank_keys": True,
        "search_bagless_horizon_endgame": False,
        "search_bagless_horizon_workers": 1,
        "search_adaptive_late_game_depth": False,
        "search_parallel_rollouts": False,
        "search_complete_game_rollouts": False,
        "search_gumbel_root_policy_improvement": False,
        "search_depth2_symmetric_root_support": False,
        "search_incremental_cross_masks": False,
        "search_bingo_quiescence_extension": False,
        "search_bingo_threat_extension": False,
        "search_lead_flip_extension": False,
        "search_nwl23_klv2_loaded": True,
        "search_nwl23_klv2_sha256": freeze_manifest["source_sha256"][klv2_rel],
    }
    for key, value in expected.items():
        if panel.get(key) != value:
            result["integrity_errors"].append(
                f"{key}: expected {value!r}, got {panel.get(key)!r}")
    result["stage"] = "integrity_pass" if not result["integrity_errors"] else "integrity_failed"
    result["outcome_fields_excluded"] = True
    result["input_sha256"] = {p.name: sha(p) for k, p in ps.items() if k != "audit"}
    with ps["audit"].open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"arm": arm, "stage": result["stage"],
                      "games": result.get("games_completed"),
                      "errors": result["integrity_errors"]}, indent=2), flush=True)
    if result["stage"] != "integrity_pass":
        raise SystemExit(2)
    return result


def audited(prefix: str, arm: str) -> tuple[dict, list[dict], list[dict]]:
    ps = paths(prefix, arm)
    report = require_audit(prefix, arm)
    for p in (ps["panel"], ps["progress"], ps["turns"]):
        if report["input_sha256"].get(p.name) != sha(p):
            raise SystemExit(f"audited input changed: {p.name}")
    panel = json.loads(ps["panel"].read_text(encoding="utf-8-sig"))
    turns = [json.loads(x) for x in ps["turns"].read_text(encoding="utf-8-sig").splitlines() if x]
    by_game: dict[int, dict[str, float]] = {}
    for e in turns:
        actor = "search" if e.get("agent_id") == "search" else "macondo" if e.get("agent_id") == "macondo-zig-auto" else None
        if actor is None:
            raise SystemExit(f"unknown actor {e.get('agent_id')}")
        by_game.setdefault(int(e["game_index"]), {"search": 0.0, "macondo": 0.0})[actor] += float(e["decision_elapsed_ms"])
    games = []
    for d in sorted(panel["games_detail"], key=lambda x: int(x["index"])):
        i, spread = int(d["index"]), float(d["spread_search"])
        if i not in by_game or min(by_game[i].values()) <= 0:
            raise SystemExit(f"missing actor game-total time for {arm} game {i}")
        games.append({"index": i, "seed": int(d["seed"]), "spread": spread,
                      "mp": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
                      **by_game[i]})
    return panel, games, turns


def clock_stats(turns: list[dict]) -> dict:
    out = {}
    for actor, key in (("search", "search"), ("macondo-zig-auto", "macondo")):
        values = [float(e["decision_elapsed_ms"]) for e in turns if e.get("agent_id") == actor]
        if not values:
            raise SystemExit(f"missing {actor} clock rows")
        out[key] = {
            "decisions": len(values),
            "max_ms": max(values),
            "over_2000": sum(v > 2000.0 for v in values),
            "over_2050": sum(v > 2050.0 for v in values),
            "over_2100": sum(v > 2100.0 for v in values),
        }
    return out


def action_difference_stats(control_turns: list[dict], candidate_turns: list[dict], games: int) -> dict:
    def by_game(turns):
        grouped = {}
        for e in turns:
            grouped.setdefault(int(e["game_index"]), []).append(e)
        for events in grouped.values():
            events.sort(key=lambda e: int(e.get("turn_index", 0)))
        return grouped

    cg = by_game(control_turns)
    tg = by_game(candidate_turns)
    identical = 0
    first_actor: dict[str, int] = {}
    search_diff = 0
    for game_index in range(games):
        a = cg.get(game_index, [])
        b = tg.get(game_index, [])
        a_seq = [(e.get("agent_id"), e.get("move_notation")) for e in a]
        b_seq = [(e.get("agent_id"), e.get("move_notation")) for e in b]
        if a_seq == b_seq:
            identical += 1
        else:
            for left, right in zip(a_seq, b_seq):
                if left != right:
                    actor = str(left[0])
                    first_actor[actor] = first_actor.get(actor, 0) + 1
                    break
        a_search = [e.get("move_notation") for e in a if e.get("agent_id") == "search"]
        b_search = [e.get("move_notation") for e in b if e.get("agent_id") == "search"]
        if a_search != b_search:
            search_diff += 1
    return {
        "identical_game_move_sequences": identical,
        "different_game_move_sequences": games - identical,
        "first_divergence_actor_counts": first_actor,
        "games_with_search_action_difference": search_diff,
    }


def analyze(prefix: str = "main") -> dict:
    verify()
    c_panel, cg, ct = audited(prefix, "control")
    t_panel, tg, tt = audited(prefix, "candidate")
    if len(cg) != 2 * N or len(tg) != 2 * N:
        raise SystemExit(f"M1476 expected {2 * N} games per arm, got {len(cg)}/{len(tg)}")
    if c_panel.get("scheduled_games") != 2 * N or t_panel.get("scheduled_games") != 2 * N:
        raise SystemExit("M1476 scheduled_games does not match registered N")
    for i in range(len(cg)):
        a = [e for e in ct if int(e["game_index"]) == i]
        b = [e for e in tt if int(e["game_index"]) == i]
        fp = ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
              "initial_remaining_bag_fingerprint")
        if not a or not b or tuple(a[0].get(k) for k in fp) != tuple(b[0].get(k) for k in fp):
            raise SystemExit(f"cross-arm initial deal mismatch at game {i}")
    clusters = len(cg) // 2
    if clusters != N:
        raise SystemExit("M1476 cluster count mismatch")
    dm, ds, rows = [], [], []
    for j in range(clusters):
        c, t = cg[2*j:2*j+2], tg[2*j:2*j+2]
        seed = BASE + j
        if any(g["seed"] != seed or g["index"] != 2*j+k for arm in (c, t) for k, g in enumerate(arm)):
            raise SystemExit(f"seat pair mismatch at cluster {j}")
        dmp = statistics.fmean(g["mp"] for g in t) - statistics.fmean(g["mp"] for g in c)
        dsp = statistics.fmean(g["spread"] for g in t) - statistics.fmean(g["spread"] for g in c)
        dm.append(dmp); ds.append(dsp)
        rows.append({"seed": seed, "delta_mp": dmp, "delta_spread": dsp})

    def ci(values: list[float], seed: int) -> list[float]:
        rng = random.Random(seed)
        samples = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                         for _ in range(RESAMPLES))
        return [samples[499], samples[19499]]

    mp_ci = ci(dm, 14760101)
    spread_ci = ci(ds, 14760102)
    summary = {
        "experiment": "M1476", "prefix": prefix, "clusters": clusters,
        "games_per_arm": 2 * clusters,
        "control_wdl": {k: sum(g["mp"] == v for g in cg) for k, v in (("wins", 1.0), ("draws", 0.5), ("losses", 0.0))},
        "candidate_wdl": {k: sum(g["mp"] == v for g in tg) for k, v in (("wins", 1.0), ("draws", 0.5), ("losses", 0.0))},
        "control_match_points": statistics.fmean(g["mp"] for g in cg),
        "candidate_match_points": statistics.fmean(g["mp"] for g in tg),
        "paired_delta_mp": statistics.fmean(dm), "paired_delta_mp_ci95": mp_ci,
        "paired_delta_spread": statistics.fmean(ds), "paired_delta_spread_ci95": spread_ci,
        "game_total_search_wall_ms_mean_control": statistics.fmean(g["search"] for g in cg),
        "game_total_search_wall_ms_mean_candidate": statistics.fmean(g["search"] for g in tg),
        "game_total_macondo_wall_ms_mean_control": statistics.fmean(g["macondo"] for g in cg),
        "game_total_macondo_wall_ms_mean_candidate": statistics.fmean(g["macondo"] for g in tg),
        "decision_clock_statistics": {
            "control": clock_stats(ct), "candidate": clock_stats(tt),
        },
        "action_differences": action_difference_stats(ct, tt, 2 * N),
        "clusters": rows, "integrity": "PASS_BEFORE_OUTCOME_ANALYSIS",
        "depth2_gate_passed": (
            statistics.fmean(dm) >= 0.03 and mp_ci[0] > 0.0
            and statistics.fmean(ds) > 0.0
        ),
        "adoption_authorized": False,
    }
    out = EXP / "M1476_summary.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=2, allow_nan=False); f.write("\n")
    md = [
        "# M1476 results - full depth-2 static-equity inner evaluation vs Macondo go auto",
        "",
        f"Both arms passed outcome-excluding integrity/clock audits on {clusters} fresh clusters ({2*clusters} games per arm).",
        f"Control W-D-L {summary['control_wdl']['wins']}-{summary['control_wdl']['draws']}-{summary['control_wdl']['losses']}; candidate W-D-L {summary['candidate_wdl']['wins']}-{summary['candidate_wdl']['draws']}-{summary['candidate_wdl']['losses']}.",
        f"Paired candidate-minus-control match points {summary['paired_delta_mp']:.4f} (95% cluster CI [{mp_ci[0]:.4f}, {mp_ci[1]:.4f}]); mean spread delta {summary['paired_delta_spread']:.3f} ([{spread_ci[0]:.3f}, {spread_ci[1]:.3f}]).",
        f"Mean game-total SearchAgent time control/candidate {summary['game_total_search_wall_ms_mean_control']:.1f}/{summary['game_total_search_wall_ms_mean_candidate']:.1f} ms; Macondo {summary['game_total_macondo_wall_ms_mean_control']:.1f}/{summary['game_total_macondo_wall_ms_mean_candidate']:.1f} ms.",
        f"Clock maxima/search-over-2000: control {summary['decision_clock_statistics']['control']['search']['max_ms']:.3f}ms/{summary['decision_clock_statistics']['control']['search']['over_2000']}, candidate {summary['decision_clock_statistics']['candidate']['search']['max_ms']:.3f}ms/{summary['decision_clock_statistics']['candidate']['search']['over_2000']}.",
        f"Action differences: {json.dumps(summary['action_differences'], sort_keys=True)}.",
        f"Registered M1476 gate (delta MP >= +0.03, 95% CI lower > 0, spread delta > 0): {summary['depth2_gate_passed']}. No adoption or default change.",
        "",
        "Artifacts: both arm panels/progress/turns/audits, `M1476_summary.json`, preregistration, and source freeze.",
    ]
    (EXP / "M1476_results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "clusters"}, indent=2))
    return summary


def freeze() -> dict:
    check_ledger_initial()
    macondo = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
    outputs = [paths("smoke", arm)[k] for arm in ("control", "candidate") for k in paths("smoke", arm)]
    outputs += [paths("main", arm)[k] for arm in ("control", "candidate") for k in paths("main", arm)]
    outputs += [EXP / "M1476_summary.json", EXP / "M1476_results.md"]
    if any(p.exists() for p in outputs):
        raise SystemExit("M1476 output path collision")
    files = set()
    for base in (ROOT / "scrabble_engine", ROOT / "scrabble_native" / "src"):
        files.update(str(p.relative_to(REPO)).replace("\\", "/") for p in base.rglob("*")
                     if p.is_file() and p.suffix in (".py", ".rs"))
    for rel in (
        "mitsake/scripts/m1476_panel_tools.py",
        "mitsake/scripts/m1476_depth2_static_equity_preflight.py",
        "mitsake/scripts/ex043_macondo_panel.py",
        "mitsake/scripts/m1247_view_generation_audit.py",
        "mitsake/scripts/run_bench_external.py",
        "mitsake/lexicons/nwl23.txt",
        "ai-vault-scrabble/AI_Vault/experiments/M1476_depth2_static_equity_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M1476_development_preflight.json",
        "mitsake/pyproject.toml",
    ):
        files.add(rel)
    import scrabble_native
    from scrabble_engine.klv2_reader import configured_klv2_path

    native = Path(scrabble_native.scrabble_native.__file__).resolve()
    files.add(str(native.relative_to(REPO)).replace("\\", "/"))
    native_init = Path(scrabble_native.__file__).resolve()
    files.add(str(native_init.relative_to(REPO)).replace("\\", "/"))
    klv2_path = configured_klv2_path()
    if not klv2_path.is_file():
        raise SystemExit(f"M1476 KLV2 table missing: {klv2_path}")
    files.add(str(klv2_path.relative_to(REPO)).replace("\\", "/"))
    files.add(str((macondo / "macondo-zig.exe").relative_to(REPO)).replace("\\", "/"))
    for base in (macondo / "data",):
        files.update(
            str(p.relative_to(REPO)).replace("\\", "/")
            for p in base.rglob("*")
            if p.is_file() and not p.name.startswith("temp-")
        )
    missing = [x for x in files if not (REPO / x).is_file()]
    if missing:
        raise SystemExit(f"freeze inputs missing: {missing[:8]}")
    pip = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                         check=True, capture_output=True, text=True).stdout
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
                          capture_output=True, text=True).stdout.strip()
    manifest = {
        "experiment": "M1476", "stage": "frozen_before_smoke_invocation",
        "git_head": head, "main_seed_block": f"{BASE}-{BASE + N - 1} RESERVED_NOT_INVOKED",
        "smoke_seed": SMOKE, "created_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "outputs_absent": True, "source_sha256": {p: sha(REPO / p) for p in sorted(files)},
        "pip_freeze_sha256": hashlib.sha256(pip.encode()).hexdigest(),
        "python": sys.version, "platform": platform.platform(),
    }
    path = EXP / "M1476_source_freeze.json"
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2); f.write("\n")
    print(json.dumps({"files": len(files), "source_freeze_sha256": sha(path)}, indent=2))
    verify()
    return manifest


def verify() -> None:
    record = json.loads((EXP / "M1476_source_freeze.json").read_text(encoding="utf-8-sig"))
    errors = [rel for rel, expected in record["source_sha256"].items()
              if not (REPO / rel).is_file() or sha(REPO / rel) != expected]
    if errors:
        raise SystemExit(f"M1476 freeze verification failed: {errors[:8]}")


def panel_command(prefix: str, arm: str) -> list[str]:
    if prefix not in ("smoke", "main") or arm not in ("control", "candidate"):
        raise SystemExit("unknown panel prefix/arm")
    seed = SMOKE if prefix == "smoke" else BASE
    games = 2 if prefix == "smoke" else 2 * N
    pool = "equity"
    ps = paths(prefix, arm)
    macondo_dir = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
    return [
        sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--experiment-id", f"M1476_{prefix}_{arm}",
        "--base-seed", str(seed), "--games", str(games),
        "--seat-swap-pairs", "--preserve-agent-racks",
        "--macondo-dir", str(macondo_dir),
        "--macondo-exe", str(macondo_dir / "macondo-zig.exe"),
        "--opponent-version", "macondo-zig-v1.0.8+NWL23",
        "--macondo-opponent", "macondo-zig-auto",
        "--siu-model", "macondo-tf",
        "--siu-threads", "4", "--siu-onnx-threads", "1",
        "--siu-movetime-ms", "2000",
        "--search-workers", "4", "--search-trials", "4",
        "--search-candidates", "6",
        "--search-rollout-depth", "2" if arm == "candidate" else "1",
        "--search-rollout-depth-ms-cap", "1800" if arm == "candidate" else "2500",
        *(["--search-depth2-inner-eval", "static_equity"] if arm == "candidate" else []),
        "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy",
        "--search-candidate-pool", pool,
        "--search-exact-endgame-tile-threshold", "6",
        "--search-opponent-rack-model", "uniform",
        "--search-total-decision-deadline-ms", "2000",
        "--search-decision-deadline-reserve-ms", "20",
        "--search-cooperative-movegen-deadline",
        "--search-warmup-native",
        "--json-out", str(ps["panel"]),
        "--progress-jsonl-out", str(ps["progress"]),
        "--turn-jsonl-out", str(ps["turns"]),
        "--include-search-public-views-in-turns",
    ]


def run_panel(prefix: str, arm: str) -> None:
    verify()
    seed = SMOKE if prefix == "smoke" else BASE
    if ledger_status(seed) != "INVOKED_RETIRED":
        raise SystemExit(f"M1476 ledger row {seed} is not INVOKED_RETIRED")
    ps = paths(prefix, arm)
    for key in ("panel", "progress", "turns", "stdout", "stderr", "exit", "audit"):
        if ps[key].exists():
            raise SystemExit(f"M1476 output existing before launch: {ps[key].name}")
    command = panel_command(prefix, arm)
    with ps["stdout"].open("w", encoding="utf-8", newline="\n") as out, ps["stderr"].open(
        "w", encoding="utf-8", newline="\n"
    ) as err:
        proc = subprocess.run(command, cwd=ROOT, stdout=out, stderr=err)
    with ps["exit"].open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(
            {
                "completed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "experiment": f"M1476_{prefix}_{arm}",
                "exit_code": proc.returncode,
                "command": command,
            },
            handle,
            indent=2,
        )
        handle.write("\n")
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "freeze":
        freeze()
    elif command == "verify":
        verify(); print("M1476 source freeze verified")
    elif command == "analyze":
        analyze()
    elif command == "invoke-smoke":
        invoke_smoke()
    elif command == "invoke-main":
        invoke_main()
    elif command == "consume-main":
        consume_main()
    elif command == "check-ledger":
        check_ledger_initial(); print("M1476 initial ledger rows verified")
    elif command == "audit" and len(sys.argv) == 6:
        audit(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    elif command == "run" and len(sys.argv) == 4:
        run_panel(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(
            "usage: m1476_panel_tools.py freeze|verify|analyze|invoke-smoke|invoke-main|"
            "consume-main|check-ledger|run PREFIX ARM|audit PREFIX ARM BASE CLUSTERS"
        )



