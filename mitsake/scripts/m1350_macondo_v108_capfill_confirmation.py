"""M1350 frozen two-arm panel runner, blind audit, and paired analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1350_macondo_v108_capfill_confirmation_preregistration.md"
FREEZE = EXP / "M1350_source_freeze_v02.json"
BASE_SEED = 20303052
CLUSTERS = 32
SMOKE_SEED = 20303084
BOOTSTRAP_SEED = 13500001
N_BOOT = 20_000
MACONDO = REPO / ".tools/macondo-v1.0.8/unpacked"
PYTHON = ROOT / ".venv/Scripts/python.exe"
EXT = ROOT / ".venv/Lib/site-packages/scrabble_native/scrabble_native.cp315-win_amd64.pyd"
ARMS = {"control": "equity_score_union", "treatment": "equity4_score8_capfill"}
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def stem(stage: str, arm: str) -> str:
    return f"M1350_{stage}_{arm}"


def artifact_paths(name: str) -> dict[str, Path]:
    return {key: EXP / f"{name}_{suffix}" for key, suffix in (
        ("panel", "panel.json"), ("progress", "progress.jsonl"),
        ("turns", "turns.jsonl"), ("audit", "audit.json"),
        ("stdout", "stdout.log"), ("stderr", "stderr.log"),
    )}


def freeze() -> None:
    import scrabble_native
    extension = sys.modules.get("scrabble_native.scrabble_native")
    extension_path = Path(getattr(extension, "__file__", ""))
    if extension_path.resolve() != EXT.resolve() or not EXT.is_file():
        raise SystemExit(f"loaded extension mismatch: {extension_path}")
    from scrabble_engine.lexicon import default_lexicon_path
    lexicon = default_lexicon_path()
    files = {
        PREREG, EXP / "M1350_protocol_amendment_01.md", Path(__file__).resolve(), ROOT / "scripts/ex043_macondo_panel.py",
        ROOT / "scripts/m1247_view_generation_audit.py", ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/macondo_match.py", ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_native/src/search.rs", ROOT / "scrabble_native/src/lib.rs",
        lexicon, Path(scrabble_native.__file__).resolve(), EXT,
        MACONDO / "macondo-zig.exe",
    }
    files.update(p for p in (MACONDO / "data").rglob("*") if p.is_file())
    outputs = [p for stage in ("smoke02", "main") for arm in ARMS for p in artifact_paths(stem(stage, arm)).values()]
    outputs += [EXP / "M1350_smoke02_summary.json", EXP / "M1350_summary.json"]
    present = [str(p) for p in outputs if p.exists()]
    if present:
        raise SystemExit(f"M1350 output collision: {present[:5]}")
    missing = [str(p) for p in files if not p.is_file()]
    if missing:
        raise SystemExit(f"M1350 freeze input missing: {missing[:8]}")
    payload = {
        "experiment": "M1350", "stage": "PRE_SMOKE_FROZEN",
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
                                   capture_output=True, text=True).stdout.strip(),
        "python": sys.version, "platform": platform.platform(),
        "seed_clusters": {"smoke": [SMOKE_SEED, SMOKE_SEED], "main": [BASE_SEED, BASE_SEED + CLUSTERS - 1]},
        "arms": ARMS, "output_paths_absent": True,
        "sha256": {str(p.relative_to(REPO)): sha(p) for p in sorted(files)},
    }
    with FREEZE.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    print(json.dumps({"stage": payload["stage"], "inputs": len(files), "outputs_absent": True,
                      "freeze_sha256": sha(FREEZE)}, indent=2))


def verify_freeze() -> dict:
    d = json.loads(FREEZE.read_text(encoding="utf-8"))
    bad = [p for p, digest in d["sha256"].items() if sha(REPO / p) != digest]
    if bad:
        raise SystemExit(f"M1350 freeze mismatch: {bad}")
    return d


def command(stage: str, arm: str) -> list[str]:
    base, clusters = (SMOKE_SEED, 1) if stage == "smoke02" else (BASE_SEED, CLUSTERS)
    args = [
        str(PYTHON), "scripts/ex043_macondo_panel.py", "--base-seed", str(base),
        "--games", str(2 * clusters), "--seat-swap-pairs", "--preserve-agent-racks",
        "--macondo-dir", str(MACONDO), "--macondo-exe", str(MACONDO / "macondo-zig.exe"),
        "--macondo-opponent", "macondo-zig-auto",
        "--opponent-version", "macondo-zig-v1.0.8+NWL23", "--siu-model", "macondo-tf",
        "--siu-threads", "4", "--siu-onnx-threads", "1", "--siu-movetime-ms", "2000",
        "--search-workers", "4", "--search-candidates", "12", "--search-trials", "8",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
        "--search-total-decision-deadline-ms", "2000", "--search-decision-deadline-reserve-ms", "20",
        "--search-cooperative-movegen-deadline", "--search-warmup-native",
        "--search-candidate-pool", ARMS[arm], "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy", "--search-depth2-inner-eval", "score",
        "--search-depth2-objective", "spread", "--search-depth2-transition", "legacy",
        "--search-depth2-rack-sampling", "uniform", "--search-depth2-allocator", "uniform",
        "--search-opponent-rack-model", "uniform", "--search-clock-policy", "flat",
        "--search-exact-endgame-tile-threshold", "6", "--experiment-id", stem(stage, arm),
    ]
    paths = artifact_paths(stem(stage, arm))
    args += ["--json-out", str(paths["panel"]), "--progress-jsonl-out", str(paths["progress"]),
             "--turn-jsonl-out", str(paths["turns"])]
    return args


def run_stage(stage: str) -> None:
    verify_freeze()
    if stage not in ("smoke02", "main"):
        raise SystemExit("stage must be smoke02 or main")
    arms = list(ARMS)
    started = time.monotonic()
    for arm in arms:
        paths = artifact_paths(stem(stage, arm))
        if any(p.exists() for p in paths.values()):
            raise SystemExit(f"M1350 {stage} {arm} output collision")
        with paths["stdout"].open("x", encoding="utf-8", newline="\n") as out, paths["stderr"].open("x", encoding="utf-8", newline="\n") as err:
            env = os.environ.copy()
            base = r"C:\Users\abdul\AppData\Local\Programs\Python\Python315"
            env["PYTHONHOME"] = base
            env["PATH"] = base + ";" + str(Path(base) / "DLLs") + ";" + env.get("PATH", "")
            remaining = (30 * 60 if stage == "smoke02" else 8 * 60 * 60) - (time.monotonic() - started)
            if remaining <= 0:
                raise SystemExit(f"M1350 {stage} combined wall cap exhausted")
            proc = subprocess.run(command(stage, arm), cwd=ROOT, env=env,
                                  stdout=out, stderr=err, timeout=remaining, check=False)
        if proc.returncode:
            raise SystemExit(f"M1350 {stage} {arm} exited {proc.returncode}; no retry or analysis")
    for arm in arms:
        audit_arm(stage, arm)
    if stage == "smoke02":
        summary = {"experiment": "M1350", "stage": "SMOKE_INTEGRITY_PASS",
                   "seed": SMOKE_SEED, "outcomes_read": False,
                   "audit_sha256": {arm: sha(artifact_paths(stem(stage, arm))["audit"]) for arm in arms}}
        with (EXP / "M1350_smoke02_summary.json").open("x", encoding="utf-8", newline="\n") as f:
            json.dump(summary, f, indent=2)
            f.write("\n")
        print(json.dumps(summary, indent=2))
    else:
        analyze()


def audit_arm(stage: str, arm: str) -> dict:
    from scripts import m1247_view_generation_audit as replay
    paths = artifact_paths(stem(stage, arm))
    if paths["audit"].exists():
        raise SystemExit(f"refusing to overwrite audit {paths['audit']}")
    base, clusters = (SMOKE_SEED, 1) if stage == "smoke02" else (BASE_SEED, CLUSTERS)
    replay.EXPERIMENT_ID, replay.BASE_SEED = stem(stage, arm), base
    replay.CLUSTERS, replay.GAMES, replay.DECISION_LIMIT_MS = clusters, clusters * 2, 2050.0
    replay.EXPECTED_WORKERS, replay.EXPECTED_SIU_MODEL = 4, "macondo-tf"
    panel = json.loads(paths["panel"].read_text(encoding="utf-8-sig"))
    report = replay.audit_records(panel, replay._read_jsonl(paths["progress"]), replay._read_jsonl(paths["turns"]))
    expected = {
        "candidates": 12, "trials": 8, "search_rollout_depth": 2,
        "search_rollout_depth_ms_cap": 1200.0, "search_candidate_pool": ARMS[arm],
        "search_total_decision_deadline_ms": 2000.0, "search_decision_deadline_reserve_ms": 20.0,
        "search_depth2_objective": "spread", "search_depth2_transition": "legacy",
        "search_depth2_rack_sampling": "uniform", "search_depth2_allocator": "uniform",
        "search_depth2_inner_eval": "score", "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy", "search_opponent_rack_model": "uniform",
        "search_clock_policy": "flat", "search_exact_endgame_tile_threshold": 6,
        "opponent_version": "macondo-zig-v1.0.8+NWL23", "siu_movetime_ms": 2000,
        "siu_threads": 4, "search_workers": 4,
    }
    for key, want in expected.items():
        if panel.get(key) != want:
            report["integrity_errors"].append(f"{key}: expected {want!r}, got {panel.get(key)!r}")
    report["stage"] = "integrity_pass" if not report["integrity_errors"] else "integrity_failed"
    report["input_sha256"] = {paths[k].name: sha(paths[k]) for k in ("panel", "progress", "turns")}
    with paths["audit"].open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"stage": stage, "arm": arm, "audit": report["stage"],
                      "games": report["games_completed"], "errors": report["integrity_errors"]}, indent=2))
    if report["stage"] != "integrity_pass" or report["outcome_fields_excluded"] is not True:
        raise SystemExit(f"M1350 blind integrity failure: {stage}/{arm}")
    return panel


def analyze() -> None:
    panels = {}
    for arm in ARMS:
        paths = artifact_paths(stem("main", arm))
        audit = json.loads(paths["audit"].read_text(encoding="utf-8"))
        if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
            raise SystemExit("both blind integrity passes are required before analysis")
        if any(audit["input_sha256"].get(paths[k].name) != sha(paths[k]) for k in ("panel", "progress", "turns")):
            raise SystemExit("audited input changed after blind audit")
        panels[arm] = json.loads(paths["panel"].read_text(encoding="utf-8-sig"))
    maps = {}
    for arm, panel in panels.items():
        by_seed = {}
        for row in panel["games_detail"]:
            by_seed.setdefault(int(row["seed"]), []).append(row)
        maps[arm] = by_seed
    seeds = list(range(BASE_SEED, BASE_SEED + CLUSTERS))
    if any(set(maps[a]) != set(seeds) or any(len(v) != 2 for v in maps[a].values()) for a in ARMS):
        raise SystemExit("validated arm seed coverage differs")
    def mp(spread: float) -> float:
        return 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0
    cl = {a: [statistics.mean(mp(float(r["spread_search"])) for r in maps[a][s]) for s in seeds] for a in ARMS}
    sp = {a: [statistics.mean(float(r["spread_search"]) for r in maps[a][s]) for s in seeds] for a in ARMS}
    dmp = [cl["treatment"][i] - cl["control"][i] for i in range(CLUSTERS)]
    dsp = [sp["treatment"][i] - sp["control"][i] for i in range(CLUSTERS)]
    rng = random.Random(BOOTSTRAP_SEED)
    samples = {"candidate_mp": [], "candidate_spread": [], "delta_mp": [], "delta_spread": []}
    for _ in range(N_BOOT):
        ix = [rng.randrange(CLUSTERS) for _ in range(CLUSTERS)]
        for key, values in (("candidate_mp", cl["treatment"]), ("candidate_spread", sp["treatment"]),
                            ("delta_mp", dmp), ("delta_spread", dsp)):
            samples[key].append(statistics.mean(values[i] for i in ix))
    def ci(values: list[float]) -> list[float]:
        values.sort()
        return [values[499], values[19499]]
    totals = {}
    for arm, panel in panels.items():
        rows = panel["games_detail"]
        totals[arm] = {
            "games": len(rows),
            "wins": sum(float(r["spread_search"]) > 0 for r in rows),
            "draws": sum(float(r["spread_search"]) == 0 for r in rows),
            "losses": sum(float(r["spread_search"]) < 0 for r in rows),
            "mean_game_spread": statistics.mean(float(r["spread_search"]) for r in rows),
        }
    times = {}
    for arm in ARMS:
        turns = artifact_paths(stem("main", arm))["turns"].read_text(encoding="utf-8-sig").splitlines()
        decision = [json.loads(x) for x in turns]
        times[arm] = {agent: sum(float(e["decision_elapsed_ms"]) for e in decision if e.get("agent_id") == agent)
                      for agent in ("search", "macondo-zig-auto")}
    absolute_spread = statistics.mean(sp["treatment"])
    absolute_ci = ci(samples["candidate_spread"])
    delta_mp_mean, delta_mp_ci = statistics.mean(dmp), ci(samples["delta_mp"])
    delta_spread_mean, delta_spread_ci = statistics.mean(dsp), ci(samples["delta_spread"])
    advance = bool(absolute_spread >= 8 and absolute_ci[0] > 0 and delta_mp_mean >= 0.05
                   and delta_mp_ci[0] > 0 and delta_spread_mean >= 8 and delta_spread_ci[0] > 0)
    result = {
        "experiment": "M1350", "stage": "ANALYZED_AFTER_BOTH_BLIND_AUDITS",
        "clusters": CLUSTERS, "games_per_arm": 2 * CLUSTERS, "arms": totals,
        "absolute_candidate_mean_spread": absolute_spread, "absolute_candidate_spread_ci95_cluster": absolute_ci,
        "candidate_minus_control_mean_match_points_per_cluster": delta_mp_mean,
        "candidate_minus_control_match_points_ci95_cluster": delta_mp_ci,
        "candidate_minus_control_mean_spread_per_cluster": delta_spread_mean,
        "candidate_minus_control_spread_ci95_cluster": delta_spread_ci,
        "search_and_opponent_total_decision_ms": times,
        "bootstrap_resamples": N_BOOT, "bootstrap_seed": BOOTSTRAP_SEED,
        "adoption_review_eligible": advance,
        "audit_sha256": {a: sha(artifact_paths(stem("main", a))["audit"]) for a in ARMS},
    }
    path = EXP / "M1350_summary.json"
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(result, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "smoke02", "main"))
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    else:
        run_stage(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
