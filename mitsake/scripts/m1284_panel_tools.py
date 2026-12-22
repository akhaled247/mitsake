from __future__ import annotations

import hashlib
import json
import platform
import random
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = REPO / "docs" / "plan" / "benchmark-seeds.md"
BASE = 20302867
CLUSTERS = 40
GAMES = CLUSTERS * 2
BOOT_SEED = 128409001
RESAMPLES = 20_000
SOURCE_FREEZE = EXP / "M1284_source_freeze.json"
DEPENDENCY_FREEZE = EXP / "M1284_dependency_freeze.json"
OUTPUTS = tuple(
    f"M1284_panel_{arm}_{suffix}"
    for arm in ("control", "paired")
    for suffix in ("panel.json", "progress.jsonl", "turns.jsonl", "stdout.log",
                   "stderr.log", "exit.json", "audit.json")
) + ("M1284_summary.json", "M1284_results.md", "M1284_launcher.process.json",
     SOURCE_FREEZE.name, DEPENDENCY_FREEZE.name)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_freeze() -> dict:
    source = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8-sig"))
    deps = json.loads(DEPENDENCY_FREEZE.read_text(encoding="utf-8-sig"))
    errors = []
    for category, entries in (("source", source["source_sha256"]), ("dependency", deps["files"])):
        for relative, digest in entries.items():
            path = REPO / relative
            if not path.is_file() or sha(path) != digest:
                errors.append(f"{category} mismatch: {relative}")
    if errors:
        raise SystemExit("M1284 freeze mismatch: " + "; ".join(errors[:20]))
    return {"source_freeze_sha256": sha(SOURCE_FREEZE),
            "dependency_freeze_sha256": sha(DEPENDENCY_FREEZE),
            "source_files": len(source["source_sha256"]),
            "dependency_files": len(deps["files"])}


def create_freeze() -> dict:
    collisions = [name for name in OUTPUTS if (EXP / name).exists()]
    if collisions:
        raise SystemExit(f"M1284 output collision: {collisions}")
    row = "| 20302867 | 40 | 20302906 | RESERVED_NOT_INVOKED |"
    if SEEDS.read_text(encoding="utf-8-sig").count(row) != 1:
        raise SystemExit("M1284 seed row must be uniquely reserved before freeze")
    paths = {
        "mitsake/scripts/m1284_panel_tools.py",
        "mitsake/scripts/ex043_macondo_panel.py",
        "mitsake/scripts/m1247_view_generation_audit.py",
        "mitsake/scrabble_engine/macondo_match.py",
        "ai-vault-scrabble/AI_Vault/experiments/M1284_paired_sampling_macondo_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M1284_launch.ps1",
    }
    for base in (ROOT / "scrabble_engine", ROOT / "scrabble_native" / "src"):
        paths.update(str(p.relative_to(REPO)).replace("\\", "/")
                     for p in base.rglob("*") if p.is_file() and p.suffix in (".py", ".rs"))
    source = {p: sha(REPO / p) for p in sorted(paths)}
    old_deps_path = EXP / "M1272_dependency_freeze.json"
    old_deps = json.loads(old_deps_path.read_text(encoding="utf-8-sig"))["files"]
    deps = {p: digest for p, digest in old_deps.items() if (REPO / p).is_file()}
    deps["mitsake/lexicons/nwl23.txt"] = sha(ROOT / "lexicons" / "nwl23.txt")
    for arm in ("control", "paired"):
        for suffix in ("panel.json", "progress.jsonl", "turns.jsonl", "audit.json"):
            relative = f"ai-vault-scrabble/AI_Vault/experiments/M1284_smoke2_{arm}_{suffix}"
            deps[relative] = sha(REPO / relative)
    import scrabble_native
    native = Path(scrabble_native.__file__).resolve()
    deps[str(native.relative_to(REPO)).replace("\\", "/")] = sha(native)
    for p in deps:
        if not (REPO / p).is_file():
            raise SystemExit(f"missing frozen dependency: {p}")
    freeze_text = subprocess.run([sys.executable, "-m", "pip", "freeze"], check=True,
                                 capture_output=True, text=True).stdout
    stamp = datetime.now(timezone.utc).isoformat()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
                          capture_output=True, text=True).stdout.strip()
    source_record = {"experiment": "M1284", "stage": "frozen_before_official_invocation",
                     "frozen_utc": stamp, "git_head": head,
                     "seed_block": "20302867-20302906 RESERVED_NOT_INVOKED",
                     "outputs_absent": True, "output_paths": list(OUTPUTS),
                     "source_sha256": source}
    dependency_record = {"experiment": "M1284", "stage": "frozen_before_official_invocation",
                         "frozen_utc": stamp, "files": {p: sha(REPO / p) for p in sorted(deps)},
                         "pip_freeze_sha256": hashlib.sha256(freeze_text.encode()).hexdigest(),
                         "python_version": sys.version, "platform": platform.platform(),
                         "inherited_manifest_sha256": sha(old_deps_path)}
    SOURCE_FREEZE.write_text(json.dumps(source_record, indent=2) + "\n", encoding="utf-8")
    DEPENDENCY_FREEZE.write_text(json.dumps(dependency_record, indent=2) + "\n", encoding="utf-8")
    return verify_freeze()


def audit_arm(prefix: str, arm: str, base_seed: int, clusters: int) -> dict:
    engine_path = str(ROOT)
    if engine_path not in sys.path:
        sys.path.insert(0, engine_path)
    from scripts import m1247_view_generation_audit as replay_audit

    experiment = f"M1284_{prefix}_{arm}"
    paths = {key: EXP / f"{experiment}_{suffix}" for key, suffix in (
        ("panel", "panel.json"), ("progress", "progress.jsonl"),
        ("turns", "turns.jsonl"), ("audit", "audit.json"))}
    if paths["audit"].exists():
        raise SystemExit(f"refusing to overwrite {paths['audit']}")
    replay_audit.EXPERIMENT_ID = experiment
    replay_audit.BASE_SEED = base_seed
    replay_audit.CLUSTERS = clusters
    replay_audit.GAMES = clusters * 2
    replay_audit.DECISION_LIMIT_MS = 2050.0
    replay_audit.EXPECTED_WORKERS = 4
    replay_audit.EXPECTED_SIU_MODEL = "macondo-tf"
    panel = json.loads(paths["panel"].read_text(encoding="utf-8-sig"))
    progress = replay_audit._read_jsonl(paths["progress"])
    turns = replay_audit._read_jsonl(paths["turns"])
    result = replay_audit.audit_records(panel, progress, turns)
    expected_pair = arm == "paired"
    settings = {
        "candidates": 6, "trials": 4, "search_rollout_depth": 1,
        "search_candidate_pool": "equity", "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy", "search_reject_score_sacrifice_override": True,
        "search_pair_trial_samples": expected_pair, "seed": base_seed,
    }
    for key, expected in settings.items():
        if panel.get(key) != expected:
            result["integrity_errors"].append(
                f"panel setting {key}: expected {expected!r}, got {panel.get(key)!r}")
    if result["integrity_errors"]:
        result["stage"] = "integrity_failed"
    result["input_sha256"] = {path.name: sha(path) for key, path in paths.items() if key != "audit"}
    with paths["audit"].open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"experiment": experiment, "stage": result["stage"],
                      "games_completed": result.get("games_completed"),
                      "integrity_error_count": len(result["integrity_errors"]),
                      "outcome_fields_excluded": True}, indent=2), flush=True)
    if result["stage"] != "integrity_pass":
        raise SystemExit(2)
    return result


def _interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(RESAMPLES))
    return [draws[499], draws[19_499]]


def _audited_arm(arm: str) -> tuple[dict, list[dict], list[dict]]:
    name = f"M1284_panel_{arm}"
    audit_path = EXP / f"{name}_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))
    if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise SystemExit(f"M1284 {arm} integrity gate failed; outcomes forbidden")
    paths = [EXP / f"{name}_panel.json", EXP / f"{name}_progress.jsonl", EXP / f"{name}_turns.jsonl"]
    if set(audit.get("input_sha256", {})) != {path.name for path in paths}:
        raise SystemExit(f"M1284 {arm} audit hash list mismatch")
    for path in paths:
        if audit["input_sha256"].get(path.name) != sha(path):
            raise SystemExit(f"M1284 {arm} audited input changed")
    panel = json.loads(paths[0].read_text(encoding="utf-8-sig"))
    turns = [json.loads(line) for line in paths[2].read_text(encoding="utf-8-sig").splitlines() if line]
    details = sorted(panel["games_detail"], key=lambda item: int(item["index"]))
    times: dict[int, dict[str, float]] = {}
    for event in turns:
        if event.get("event_type") != "completed_decision":
            raise SystemExit("unexpected turn telemetry record")
        game = int(event["game_index"])
        actor = "search" if event.get("agent_id") == "search" else "macondo" if event.get("agent_id") == "macondo-zig-auto" else None
        if actor is None:
            raise SystemExit(f"unknown actor {event.get('agent_id')!r}")
        times.setdefault(game, {"search": 0.0, "macondo": 0.0})[actor] += float(event["decision_elapsed_ms"])
    games = []
    for detail in details:
        index = int(detail["index"])
        if index not in times or min(times[index].values()) <= 0:
            raise SystemExit(f"missing game total for {arm} game {index}")
        spread = float(detail["spread_search"])
        games.append({"index": index, "seed": int(detail["seed"]), "spread": spread,
                      "mp": 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0,
                      **times[index]})
    return panel, games, turns


def analyze() -> dict:
    freeze = verify_freeze()
    if any((EXP / name).exists() for name in ("M1284_summary.json", "M1284_results.md")):
        raise SystemExit("M1284 summary already exists")
    # Both independent integrity audits and frozen-input hashes pass before outcome fields are read.
    control_panel, control_games, control_turns = _audited_arm("control")
    paired_panel, paired_games, paired_turns = _audited_arm("paired")
    for index in range(GAMES):
        left = [event for event in control_turns if int(event["game_index"]) == index]
        right = [event for event in paired_turns if int(event["game_index"]) == index]
        if not left or not right:
            raise SystemExit(f"cross-arm telemetry missing for game {index}")
        keys = ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
                "initial_remaining_bag_fingerprint")
        if tuple(left[0].get(key) for key in keys) != tuple(right[0].get(key) for key in keys):
            raise SystemExit(f"cross-arm deal mismatch at game {index}")
    deltas_mp, deltas_spread = [], []
    cluster_rows = []
    for start in range(0, GAMES, 2):
        c0, c1 = control_games[start:start + 2]
        p0, p1 = paired_games[start:start + 2]
        expected_seed = BASE + start // 2
        if any(g["index"] != expected_seed_index for g, expected_seed_index in
               ((c0, start), (c1, start + 1), (p0, start), (p1, start + 1))):
            raise SystemExit("game index/order mismatch")
        if any(g["seed"] != expected_seed for g in (c0, c1, p0, p1)):
            raise SystemExit("seat-swapped cluster seed mismatch")
        control_mp = statistics.fmean((c0["mp"], c1["mp"]))
        paired_mp = statistics.fmean((p0["mp"], p1["mp"]))
        control_spread = statistics.fmean((c0["spread"], c1["spread"]))
        paired_spread = statistics.fmean((p0["spread"], p1["spread"]))
        delta_mp = paired_mp - control_mp
        delta_spread = paired_spread - control_spread
        deltas_mp.append(delta_mp)
        deltas_spread.append(delta_spread)
        cluster_rows.append({"seed": expected_seed, "control_mp": control_mp,
                             "paired_mp": paired_mp, "delta_mp": delta_mp,
                             "delta_spread": delta_spread,
                             "control_search_ms": c0["search"] + c1["search"],
                             "paired_search_ms": p0["search"] + p1["search"],
                             "control_macondo_ms": c0["macondo"] + c1["macondo"],
                             "paired_macondo_ms": p0["macondo"] + p1["macondo"]})
    mp_ci = _interval(deltas_mp, BOOT_SEED)
    spread_ci = _interval(deltas_spread, BOOT_SEED + 1)

    def wdl(games: list[dict]) -> dict:
        return {"wins": sum(g["mp"] == 1 for g in games),
                "draws": sum(g["mp"] == .5 for g in games),
                "losses": sum(g["mp"] == 0 for g in games)}

    control_time = statistics.fmean(row["control_search_ms"] for row in cluster_rows)
    paired_time = statistics.fmean(row["paired_search_ms"] for row in cluster_rows)
    macondo_time = statistics.fmean(
        (row["control_macondo_ms"] + row["paired_macondo_ms"]) / 2 for row in cluster_rows)
    mean_delta = statistics.fmean(deltas_mp)
    result = {
        "experiment": "M1284", "stage": "analyzed_after_both_integrity_passes",
        "seed_base": BASE, "seed_clusters": CLUSTERS, "games_per_arm": GAMES,
        "control_pair_trial_samples": False, "candidate_pair_trial_samples": True,
        "control_wdl": wdl(control_games), "candidate_wdl": wdl(paired_games),
        "control_match_points": statistics.fmean(g["mp"] for g in control_games),
        "candidate_match_points": statistics.fmean(g["mp"] for g in paired_games),
        "paired_match_point_delta_candidate_minus_control": mean_delta,
        "paired_match_point_delta_ci95": mp_ci,
        "control_mean_spread": statistics.fmean(g["spread"] for g in control_games),
        "candidate_mean_spread": statistics.fmean(g["spread"] for g in paired_games),
        "paired_spread_delta_candidate_minus_control": statistics.fmean(deltas_spread),
        "paired_spread_delta_ci95": spread_ci,
        "mean_game_total_search_ms_control": control_time,
        "mean_game_total_search_ms_candidate": paired_time,
        "mean_game_total_macondo_ms": macondo_time,
        "candidate_over_control_search_time_ratio": paired_time / control_time,
        "registered_strength_signal": mean_delta > 0 and mp_ci[0] > 0,
        "bootstrap_seed": BOOT_SEED, "bootstrap_resamples": RESAMPLES,
        "source_freeze_sha256": freeze["source_freeze_sha256"],
        "dependency_freeze_sha256": freeze["dependency_freeze_sha256"],
        "clusters": cluster_rows,
    }
    with (EXP / "M1284_summary.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    md = f"""# M1284 paired-sampling Macondo panel

- Integrity: both 80-game / 40-cluster arms passed independent legal replay and 2,050ms decision audits.
- Setup: NWL23/WESPA; Macondo Zig v1.0.8 `go auto` / `macondo-tf`; four workers; both arms requested 2,000ms/decision; same seed block {BASE}-{BASE + CLUSTERS - 1}.
- Control champion W-D-L: {result['control_wdl']['wins']}-{result['control_wdl']['draws']}-{result['control_wdl']['losses']}.
- Paired-sampling candidate W-D-L: {result['candidate_wdl']['wins']}-{result['candidate_wdl']['draws']}-{result['candidate_wdl']['losses']}.
- Primary candidate-minus-control paired MP delta: {mean_delta:.4f}, 95% cluster CI [{mp_ci[0]:.4f},{mp_ci[1]:.4f}]. Registered signal passed: {result['registered_strength_signal']}.
- Supporting spread delta: {result['paired_spread_delta_candidate_minus_control']:.2f}, 95% cluster CI [{spread_ci[0]:.2f},{spread_ci[1]:.2f}].
- Mean game-total SearchAgent thinking: control {control_time:.1f}ms; candidate {paired_time:.1f}ms. Mean Macondo game total {macondo_time:.1f}ms.

No champion default or promotion change follows from this panel. Both arms' audited artifacts and freeze manifests are stored with `M1284_summary.json`.
"""
    with (EXP / "M1284_results.md").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(md)
    seed_text = SEEDS.read_text(encoding="utf-8-sig")
    old = "| 20302867 | 40 | 20302906 | INVOKED_RETIRED |"
    new = "| 20302867 | 40 | 20302906 | CONSUMED |"
    if seed_text.count(old) != 1:
        raise SystemExit("cannot consume M1284 seed row; outcomes and summary preserved")
    SEEDS.write_text(seed_text.replace(old, new, 1), encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "control_wdl", "candidate_wdl", "paired_match_point_delta_candidate_minus_control",
        "paired_match_point_delta_ci95", "paired_spread_delta_candidate_minus_control",
        "paired_spread_delta_ci95", "mean_game_total_search_ms_control",
        "mean_game_total_search_ms_candidate", "registered_strength_signal")}, indent=2))
    return result


def main() -> int:
    if len(sys.argv) < 2:
        raise SystemExit("usage: m1284_panel_tools.py freeze|audit|analyze [args]")
    command = sys.argv[1]
    if command == "freeze":
        print(json.dumps(create_freeze(), indent=2))
    elif command == "audit" and len(sys.argv) == 6:
        audit_arm(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    elif command == "analyze" and len(sys.argv) == 2:
        analyze()
    else:
        raise SystemExit("usage: freeze | audit <prefix> <control|paired> <base-seed> <clusters> | analyze")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
