"""M1450 outcome-blind integrity and paired analysis for the opponent-leave utility screen."""
from __future__ import annotations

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
N = 20
BASE = 20303648
SMOKE = 20303668
RESAMPLES = 20_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paths(prefix: str, arm: str) -> dict[str, Path]:
    stem = f"M1450_{prefix}_{arm}"
    return {k: EXP / f"{stem}_{s}" for k, s in (
        ("panel", "panel.json"), ("progress", "progress.jsonl"),
        ("turns", "turns.jsonl"), ("stdout", "stdout.log"),
        ("stderr", "stderr.log"), ("exit", "exit.json"), ("audit", "audit.json"))}


def audit(prefix: str, arm: str, base: int, clusters: int) -> dict:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts import m1247_view_generation_audit as replay

    ps = paths(prefix, arm)
    replay.EXPERIMENT_ID, replay.BASE_SEED = f"M1450_{prefix}_{arm}", base
    replay.CLUSTERS, replay.GAMES = clusters, 2 * clusters
    replay.DECISION_LIMIT_MS = 2100.0
    replay.EXPECTED_WORKERS, replay.EXPECTED_SIU_MODEL = 4, "macondo-tf"
    panel = json.loads(ps["panel"].read_text(encoding="utf-8-sig"))
    progress = replay._read_jsonl(ps["progress"])
    turns = replay._read_jsonl(ps["turns"])
    result = replay.audit_records(panel, progress, turns)
    expected = {
        "candidates": 6,
        "trials": 4,
        "search_reply_eval": "max_score",
        "search_rollout_utility": (
            "legacy_minus_opponent_leave" if arm == "candidate" else "legacy"
        ),
        "search_rollout_depth": 1,
        "search_candidate_pool": "equity",
        "search_pair_trial_samples": False,
        "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 20.0,
        "search_reject_score_sacrifice_override": True,
        "search_endgame_aware_eval": False,
        "search_pre_endgame_aware_eval": False,
        "search_cooperative_movegen_deadline": True,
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
    report = json.loads(ps["audit"].read_text(encoding="utf-8-sig"))
    if report.get("stage") != "integrity_pass" or report.get("outcome_fields_excluded") is not True:
        raise SystemExit(f"{arm} audit is not a blind integrity pass")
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


def analyze(prefix: str = "main") -> dict:
    c_panel, cg, ct = audited(prefix, "control")
    t_panel, tg, tt = audited(prefix, "candidate")
    for i in range(len(cg)):
        a = [e for e in ct if int(e["game_index"]) == i]
        b = [e for e in tt if int(e["game_index"]) == i]
        fp = ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
              "initial_remaining_bag_fingerprint")
        if not a or not b or tuple(a[0].get(k) for k in fp) != tuple(b[0].get(k) for k in fp):
            raise SystemExit(f"cross-arm initial deal mismatch at game {i}")
    clusters = len(cg) // 2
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

    mp_ci = ci(dm, 14500101)
    spread_ci = ci(ds, 14500102)
    summary = {
        "experiment": "M1450", "prefix": prefix, "clusters": clusters,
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
        "clusters": rows, "integrity": "PASS_BEFORE_OUTCOME_ANALYSIS",
        "advance_screen": statistics.fmean(dm) >= 0.02 and statistics.fmean(ds) > 0,
        "adoption_authorized": False,
    }
    out = EXP / "M1450_summary.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=2, allow_nan=False); f.write("\n")
    md = [
        "# M1450 results - opponent-leave rollout utility screen vs Macondo go auto",
        "",
        f"Both arms passed outcome-excluding integrity/clock audits on {clusters} fresh clusters ({2*clusters} games per arm).",
        f"Control W-D-L {summary['control_wdl']['wins']}-{summary['control_wdl']['draws']}-{summary['control_wdl']['losses']}; candidate W-D-L {summary['candidate_wdl']['wins']}-{summary['candidate_wdl']['draws']}-{summary['candidate_wdl']['losses']}.",
        f"Paired candidate-minus-control match points {summary['paired_delta_mp']:.4f} (95% cluster CI [{mp_ci[0]:.4f}, {mp_ci[1]:.4f}]); mean spread delta {summary['paired_delta_spread']:.3f} ([{spread_ci[0]:.3f}, {spread_ci[1]:.3f}]).",
        f"Mean game-total SearchAgent time control/candidate {summary['game_total_search_wall_ms_mean_control']:.1f}/{summary['game_total_search_wall_ms_mean_candidate']:.1f} ms; Macondo {summary['game_total_macondo_wall_ms_mean_control']:.1f}/{summary['game_total_macondo_wall_ms_mean_candidate']:.1f} ms.",
        f"Registered screen gate (delta MP >= +0.02 and spread delta > 0): {summary['advance_screen']}. No adoption or default change.",
        "",
        "Artifacts: both arm panels/progress/turns/audits, `M1450_summary.json`, preregistration, and source freeze.",
    ]
    (EXP / "M1450_results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "clusters"}, indent=2))
    return summary


def freeze() -> dict:
    macondo = REPO / ".tools" / "macondo-v1.0.8" / "unpacked"
    outputs = [paths("smoke", arm)[k] for arm in ("control", "candidate") for k in paths("smoke", arm)]
    outputs += [paths("main", arm)[k] for arm in ("control", "candidate") for k in paths("main", arm)]
    outputs += [EXP / "M1450_summary.json", EXP / "M1450_results.md", EXP / "M1450_smoke_audit.json"]
    if any(p.exists() for p in outputs):
        raise SystemExit("M1450 output path collision")
    files = set()
    for base in (ROOT / "scrabble_engine", ROOT / "scrabble_native" / "src", ROOT / "scripts"):
        files.update(str(p.relative_to(REPO)).replace("\\", "/") for p in base.rglob("*")
                     if p.is_file() and p.suffix in (".py", ".rs"))
    files.update({
        "mitsake/scripts/m1450_panel_tools.py", "mitsake/lexicons/nwl23.txt",
                "ai-vault-scrabble/AI_Vault/experiments/M1450_opponent_leave_utility_macondo_screen_preregistration.md",
        "mitsake/pyproject.toml", "mitsake/scripts/ex043_macondo_panel.py",
        "mitsake/scripts/m1247_view_generation_audit.py",
    })
    import scrabble_native
    native = Path(scrabble_native.__file__).resolve()
    files.add(str(native.relative_to(REPO)).replace("\\", "/"))
    files.add(str((macondo / "macondo-zig.exe").relative_to(REPO)).replace("\\", "/"))
    for base in (macondo / "data",):
        files.update(str(p.relative_to(REPO)).replace("\\", "/") for p in base.rglob("*") if p.is_file())
    missing = [x for x in files if not (REPO / x).is_file()]
    if missing:
        raise SystemExit(f"freeze inputs missing: {missing[:8]}")
    pip = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                         check=True, capture_output=True, text=True).stdout
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
                          capture_output=True, text=True).stdout.strip()
    manifest = {
        "experiment": "M1450", "stage": "frozen_before_smoke_invocation",
        "git_head": head, "main_seed_block": "20303648-20303667 RESERVED_NOT_INVOKED",
        "smoke_seed": SMOKE, "created_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "outputs_absent": True, "source_sha256": {p: sha(REPO / p) for p in sorted(files)},
        "pip_freeze_sha256": hashlib.sha256(pip.encode()).hexdigest(),
        "python": sys.version, "platform": platform.platform(),
    }
    path = EXP / "M1450_source_freeze.json"
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2); f.write("\n")
    print(json.dumps({"files": len(files), "source_freeze_sha256": sha(path)}, indent=2))
    verify()
    return manifest


def verify() -> None:
    record = json.loads((EXP / "M1450_source_freeze.json").read_text(encoding="utf-8-sig"))
    errors = [rel for rel, expected in record["source_sha256"].items()
              if not (REPO / rel).is_file() or sha(REPO / rel) != expected]
    if errors:
        raise SystemExit(f"M1450 freeze verification failed: {errors[:8]}")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "freeze":
        freeze()
    elif len(sys.argv) == 2 and sys.argv[1] == "verify":
        verify(); print("M1450 source freeze verified")
    elif len(sys.argv) == 2 and sys.argv[1] == "analyze":
        analyze()
    elif len(sys.argv) == 6 and sys.argv[1] == "audit":
        audit(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    else:
        raise SystemExit("usage: m1450_panel_tools.py freeze|verify|analyze|audit PREFIX ARM BASE CLUSTERS")

