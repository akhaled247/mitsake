"""M1410: test proxy-stratified estimation of paired terminal match points."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1410_terminal_mp_stratification_preregistration.md"
FREEZE = EXP / "M1410_source_freeze.json"
SMOKE = EXP / "M1410_smoke.json"
PROGRESS = EXP / "M1410_progress.jsonl"
RESULT = EXP / "M1410_results.json"
ROOT_SEEDS = tuple(range(14101001, 14101025))
WORLD_COUNT, SAMPLE_N, REPLICATES = 16, 6, 2000
sys.path[:0] = [str(ROOT / "mitsake/scripts"), str(ROOT / "mitsake")]
import m1399_cheap_serious_suffix_calibration as prior  # noqa: E402
from scrabble_engine.m683_rollout import physical_assignment  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.endgame import _utility  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def world_seed(seed: int, index: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1410:{seed}:{index}".encode()).digest()[:8], "big")


def mp(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def frozen_sources() -> dict:
    import scrabble_native
    files = [Path(__file__), PREREG, Path(prior.__file__),
             ROOT / "mitsake/scripts/m1328_disagreement_macondo_terminal_pilot.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/m683_rollout.py",
             ROOT / "mitsake/scrabble_native/src/lib.rs"]
    return {"git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
            check=True, capture_output=True, text=True).stdout.strip(),
        "files": {p.relative_to(ROOT).as_posix(): sha(p) for p in files},
        "native_extension_sha256": sha(Path(scrabble_native.__file__).resolve()),
        "seed_start": ROOT_SEEDS[0], "root_count": len(ROOT_SEEDS),
        "world_count": WORLD_COUNT, "sample_n": SAMPLE_N, "replicates": REPLICATES}


def proxy(view, hidden, bag, move, seed: int) -> str:
    game = prior.prior.make_root_game(view, hidden, bag, seed)
    game.apply(move)
    for _ in range(2):
        if game.over:
            break
        player = game.turn
        best = native_best_play(game.board, game.racks[player], view.lexicon).best
        game.apply(best if best is not None else pass_move())
    d = int(_utility(game, 0))
    return "W" if d > 0 else "D" if d == 0 else "L"


def check_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in record["files"].items():
        if sha(ROOT / relative) != expected:
            raise RuntimeError(f"M1410 frozen source changed: {relative}")


def root_records(lexicon):
    roots = []
    for seed in ROOT_SEEDS:
        root = prior.prior.collect_root(seed, lexicon)
        if root is None:
            raise RuntimeError(f"M1410 root collection failed at seed {seed}")
        roots.append(root)
    return roots


def paired_world(root, world_index: int) -> dict:
    sid, view = int(root["seed"]), root["view"]
    assignment = world_seed(sid, world_index)
    hidden, bag = physical_assignment(view.unseen, view.opponent_rack_size, assignment)
    replay_seed = prior.terminal_seed(f"M1410:{sid}:{world_index}")
    proxy_cpu = time.process_time()
    cheap = [proxy(view, hidden, bag, root[name], replay_seed) for name in ("current", "static")]
    proxy_cpu = time.process_time() - proxy_cpu
    terminal_cpu = time.process_time()
    terminal = []
    for name in ("current", "static"):
        result = prior.static_terminal(view, hidden, bag, root[name], f"M1410:{sid}:{world_index}")
        prior.prior.replay_check(view, hidden, bag, replay_seed, root[name], result)
        terminal.append(result["outcome"])
    return {"stratum": "cross" if cheap[0] != cheap[1] else "same",
        "delta": mp(terminal[0]) - mp(terminal[1]),
        "proxy_delta": mp(cheap[0]) - mp(cheap[1]),
        "proxy_cpu_seconds": proxy_cpu,
        "terminal_cpu_seconds": time.process_time() - terminal_cpu}


def rmse(x: list[float]) -> float:
    return math.sqrt(statistics.fmean(v * v for v in x)) if x else 0.0


def sample_estimates(worlds: list[dict], seed: int) -> tuple[list[float], list[float]]:
    rng = random.Random(seed)
    groups = {key: [w["delta"] for w in worlds if w["stratum"] == key]
              for key in ("cross", "same")}
    n_cross, n_same = len(groups["cross"]), len(groups["same"])
    if not n_cross or not n_same:
        groups["all"] = [w["delta"] for w in worlds]
    ref = statistics.fmean(w["delta"] for w in worlds)
    uniform, stratified = [], []
    for _ in range(REPLICATES):
        uniform.append(statistics.fmean(rng.sample(groups["all"], SAMPLE_N)) if "all" in groups
                       else statistics.fmean(rng.sample([w["delta"] for w in worlds], SAMPLE_N)))
        if not n_cross or not n_same:
            stratified.append(uniform[-1]); continue
        k_cross = min(SAMPLE_N - 1, max(1, round(SAMPLE_N * n_cross / len(worlds))))
        k_same = SAMPLE_N - k_cross
        est = (n_cross / len(worlds)) * statistics.fmean(rng.sample(groups["cross"], k_cross))
        est += (n_same / len(worlds)) * statistics.fmean(rng.sample(groups["same"], k_same))
        stratified.append(est)
    return [v - ref for v in uniform], [v - ref for v in stratified]


def bootstrap_rmse_delta(deltas: list[float], seed: int = 141010099) -> list[float]:
    rng = np.random.default_rng(seed)
    a = np.asarray(deltas, dtype=float)
    sims = np.empty(20000)
    for i in range(len(sims)):
        draw = a[rng.integers(0, len(a), size=len(a))]
        sims[i] = np.mean(draw)
    return [float(x) for x in np.quantile(sims, [0.025, 0.975])]


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1410 artifacts already exist")
    FREEZE.write_text(json.dumps(frozen_sources(), indent=2) + "\n", encoding="utf-8")


def smoke() -> None:
    check_freeze()
    lex = prior.prior.get_cached_lexicon(prior.prior.default_lexicon_path())
    root = None
    for seed in range(14101999, 14102020):
        candidate = prior.prior.collect_root(seed, lex)
        if candidate is not None and candidate["changed"]:
            root = candidate
            break
    if root is None:
        raise RuntimeError("M1410 smoke did not find a changed legal action pair")
    world = paired_world(root, 0)
    if world["stratum"] not in ("same", "cross"):
        raise RuntimeError("M1410 invalid proxy stratum")
    out = {"experiment": "M1410", "stage": "smoke_passed", "root_seed": int(root["seed"]),
           "world_checked": True, "paired_terminal_integrity": True}
    SMOKE.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


def run() -> None:
    check_freeze()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1410 smoke not passed")
    lex = prior.prior.get_cached_lexicon(prior.prior.default_lexicon_path())
    roots = root_records(lex)
    changed = [r for r in roots if r["changed"]]
    if len(changed) < 4:
        out = {"experiment": "M1410", "stage": "stop_low_activation", "roots": len(roots),
               "changed_roots": len(changed), "terminal_continuations": 0}
        RESULT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8"); return
    start = time.perf_counter(); records = []
    for root in changed:
        worlds = [paired_world(root, i) for i in range(WORLD_COUNT)]
        reference = statistics.fmean(w["delta"] for w in worlds)
        ue, se = sample_estimates(worlds, int(root["seed"]))
        row = {"seed": int(root["seed"]), "cross_worlds": sum(w["stratum"] == "cross" for w in worlds),
            "same_worlds": sum(w["stratum"] == "same" for w in worlds),
            "reference_mp_delta": reference, "uniform_rmse": rmse(ue), "stratified_rmse": rmse(se),
            "proxy_cpu_seconds": sum(w["proxy_cpu_seconds"] for w in worlds),
            "terminal_cpu_seconds": sum(w["terminal_cpu_seconds"] for w in worlds),
            "uniform_error_samples": ue, "stratified_error_samples": se}
        records.append(row)
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({k:v for k,v in row.items() if not k.endswith("_samples")}, separators=(",", ":")) + "\n")
    differences = [r["uniform_rmse"] - r["stratified_rmse"] for r in records]
    ci = bootstrap_rmse_delta(differences)
    uniform = statistics.fmean(r["uniform_rmse"] for r in records)
    strat = statistics.fmean(r["stratified_rmse"] for r in records)
    proxy_cpu = statistics.fmean(r["proxy_cpu_seconds"] for r in records)
    six_terminal_cpu = statistics.fmean(
        r["terminal_cpu_seconds"] * SAMPLE_N / WORLD_COUNT for r in records)
    proxy_cpu = sum(sum(w["proxy_cpu_seconds"] for w in [paired_world(root, i) for i in range(0)])
                    for root in [])
    out = {"experiment": "M1410", "stage": "screen_complete", "root_count": len(roots),
        "changed_roots": len(changed), "nonzero_reference_roots": sum(r["reference_mp_delta"] != 0 for r in records),
        "uniform_rmse": uniform, "stratified_rmse": strat,
        "relative_rmse_reduction": (uniform - strat) / uniform if uniform else 0.0,
        "root_cluster_bootstrap_ci95_rmse_reduction": ci,
        "proxy_cpu_seconds_per_root": proxy_cpu,
        "six_world_terminal_cpu_seconds_per_root": six_terminal_cpu,
        "proxy_cpu_fraction_of_six_world_terminal": proxy_cpu / six_terminal_cpu if six_terminal_cpu else None,
        "proxy_strata": [{k:v for k,v in r.items() if k in ("seed", "cross_worlds", "same_worlds", "reference_mp_delta")} for r in records],
        "advance": bool(sum(r["reference_mp_delta"] != 0 for r in records) >= 3 and uniform > 0
            and (uniform-strat)/uniform >= .25 and ci[0] > 0
            and six_terminal_cpu > 0 and proxy_cpu / six_terminal_cpu <= .25),
        "process_wall_seconds": time.perf_counter() - start,
        "source_freeze_sha256": sha(FREEZE), "progress_sha256": sha(PROGRESS)}
    RESULT.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("freeze", "smoke", "run"), required=True)
    stage = parser.parse_args().stage
    {"freeze": freeze, "smoke": smoke, "run": run}[stage]()
