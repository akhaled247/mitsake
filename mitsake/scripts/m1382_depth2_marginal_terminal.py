"""M1382: measure marginal terminal value of depth-2 reply search."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1382_depth2_marginal_terminal_preregistration.md"
FREEZE = EXP / "M1382_source_freeze.json"
LOCK = EXP / "M1382_actions_locked.json"
PROGRESS = EXP / "M1382_terminal_progress_attempt02.jsonl"
RESULT = EXP / "M1382_terminal_results.json"
ENGINE_START = 138220000
WORLD_START = 138231000
BOOTSTRAP_SEED = 138240001
NROOTS = 96
NWORLDS = 4


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def actions() -> None:
    if any(p.exists() for p in (LOCK, PROGRESS, RESULT)):
        raise FileExistsError("M1382 durable output already exists")
    m1381.load_freeze(require_model=False)
    strata, candidate_rows = m1381.load_eligible()
    smoke, pilot, roots = m1381.select_cohorts(strata, candidate_rows)
    m1381.audit_cohorts(smoke, pilot, roots)
    if len(roots) != NROOTS or any(sum(r["stratum"] == s for r in roots) != 24
                                   for s in m1381.STRATA):
        raise RuntimeError("registered root quota failed")
    decided = []
    for i, root in enumerate(roots):
        view = deserialize_view(root["public_view"], m1381.LEXICON)
        seed = ENGINE_START + i
        a = m1381.choose_one(view, seed, "current_d1")
        b = m1381.choose_one(view, seed, "d2_spread")
        decided.append({
            "index": i, "source_cluster": int(root["source_cluster"]),
            "source_turn": int(root["source_turn"]), "stratum": root["stratum"],
            "public_root_sha256": m1381.root_id(root),
            "policies": {name: {k: value for k, value in obj.items() if k != "move"}
                         for name, obj in (("current_d1", a), ("d2_spread", b))},
            "_moves": {"current_d1": a["move"], "d2_spread": b["move"]},
        })
    latency = {name: [r["policies"][name]["decision_ms"] for r in decided]
               for name in ("current_d1", "d2_spread")}
    timing = {name: {"p50_ms": float(np.percentile(vals, 50)),
                     "p95_ms": float(np.percentile(vals, 95)), "max_ms": float(max(vals)),
                     "mean_ms": float(np.mean(vals)),
                     "projected_12_307_decisions_ms": float(np.mean(vals) * 12.307)}
              for name, vals in latency.items()}
    changed = sum(r["policies"]["current_d1"]["action"] != r["policies"]["d2_spread"]["action"]
                  for r in decided)
    gate = all(v["p95_ms"] <= 2000 and v["max_ms"] <= 2050 for v in timing.values())
    record = {
        "experiment": "M1382", "stage": "actions_locked" if gate else "stopped_clock_gate",
        "preregistration_sha256": sha_file(PREREG),
        "source_turns_sha256": sha_file(m1381.SOURCE),
        "source_freeze_sha256": sha_file(m1381.FREEZE),
        "engine_seed_range": [ENGINE_START, ENGINE_START + NROOTS - 1],
        "world_seed_range": [WORLD_START, WORLD_START + NROOTS * NWORLDS - 1],
        "worlds_per_root": NWORLDS, "action_changes": changed,
        "clock_gate_passed": gate, "latency": timing,
        "roots": [{k: v for k, v in r.items() if k != "_moves"} for r in decided],
    }
    LOCK.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "roots"}, indent=2))


def points(diff: int) -> float:
    return 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0


def confirm() -> None:
    m1381.load_freeze(require_model=False)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["files"].items():
        if sha_file(ROOT / relative) != expected:
            raise RuntimeError(f"M1382 frozen source changed: {relative}")
    lock = json.loads(LOCK.read_text(encoding="utf-8-sig"))
    if lock.get("stage") != "actions_locked" or not lock.get("clock_gate_passed"):
        raise RuntimeError("M1382 action lock/clock gate is not eligible")
    if lock["preregistration_sha256"] != sha_file(PREREG):
        raise RuntimeError("preregistration changed after action lock")
    if sha_file(m1381.SOURCE) != lock["source_turns_sha256"]:
        raise RuntimeError("source changed after action lock")
    if any(p.exists() for p in (PROGRESS, RESULT)):
        raise FileExistsError("M1382 terminal output already exists")
    strata, candidates = m1381.load_eligible()
    smoke, pilot, roots = m1381.select_cohorts(strata, candidates)
    m1381.audit_cohorts(smoke, pilot, roots)
    if len(roots) != NROOTS or len(lock["roots"]) != NROOTS:
        raise RuntimeError("locked root count mismatch")
    for i, (root, locked) in enumerate(zip(roots, lock["roots"])):
        if (locked["index"] != i or locked["source_cluster"] != root["source_cluster"]
                or locked["public_root_sha256"] != m1381.root_id(root)):
            raise RuntimeError(f"root lock mismatch at {i}")
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    root_mp: list[float] = []
    root_spread: list[float] = []
    arms = {name: {"W": 0, "D": 0, "L": 0} for name in ("current_d1", "d2_spread")}
    spread_values = {name: [] for name in arms}
    deltas_mp: list[float] = []
    deltas_spread: list[float] = []
    moves_by_root = []
    # Reconstruct fixed actions from the locked hashes only after re-running the
    # frozen policy with identical seeds; refuse any mismatch before evaluation.
    for i, root in enumerate(roots):
        view = deserialize_view(root["public_view"], m1381.LEXICON)
        chosen = {name: m1381.choose_one(view, ENGINE_START + i, name)
                  for name in ("current_d1", "d2_spread")}
        for name, obj in chosen.items():
            if obj["action"] != lock["roots"][i]["policies"][name]["action"]:
                raise RuntimeError(f"action replay mismatch at root {i}, {name}")
        moves_by_root.append({name: obj["move"] for name, obj in chosen.items()})
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for i, (root, locked) in enumerate(zip(roots, lock["roots"])):
            view = deserialize_view(root["public_view"], m1381.LEXICON)
            actor = int(view.player)
            per_mp, per_spread = [], []
            for wi in range(NWORLDS):
                world_seed = WORLD_START + i * NWORLDS + wi
                branch = {}
                for name in ("current_d1", "d2_spread"):
                    game = m1381.terminal.make_world(view, world_seed)
                    game.apply(moves_by_root[i][name])
                    scores = m1381.terminal.finish(game, random.Random(world_seed ^ 0x4D31333832))
                    diff = int(scores[actor] - scores[1 - actor])
                    branch[name] = {"mp": points(diff), "spread": diff}
                    arms[name]["W" if diff > 0 else "D" if diff == 0 else "L"] += 1
                    spread_values[name].append(diff)
                dm = branch["d2_spread"]["mp"] - branch["current_d1"]["mp"]
                ds = branch["d2_spread"]["spread"] - branch["current_d1"]["spread"]
                per_mp.append(dm); per_spread.append(ds)
                progress.write(json.dumps({"root_index": i, "world_index": wi,
                    "world_seed": world_seed, "source_cluster": root["source_cluster"],
                    "public_root_sha256": locked["public_root_sha256"],
                    "mp_delta_d2_minus_d1": dm, "spread_delta_d2_minus_d1": ds},
                    allow_nan=False) + "\n")
                progress.flush()
            root_mp.append(float(np.mean(per_mp)))
            root_spread.append(float(np.mean(per_spread)))
    for vals, dst in ((root_mp, deltas_mp), (root_spread, deltas_spread)):
        sample = np.asarray(vals, dtype=np.float64)
        boots = rng.choice(sample, size=(20000, NROOTS), replace=True).mean(axis=1)
        dst.extend(float(x) for x in np.percentile(boots, [2.5, 97.5]))
    mp_mean, spread_mean = float(np.mean(root_mp)), float(np.mean(root_spread))
    latency = lock["latency"]
    result = {
        "experiment": "M1382", "stage": "terminal_complete", "roots": NROOTS,
        "paired_worlds": NROOTS * NWORLDS,
        "mp_delta_depth2_minus_depth1": {"mean_per_root": mp_mean, "cluster_bootstrap_ci95": deltas_mp,
                                           "roots_positive": sum(v > 0 for v in root_mp),
                                           "roots_negative": sum(v < 0 for v in root_mp)},
        "spread_delta_depth2_minus_depth1": {"mean_per_root": spread_mean,
                                               "cluster_bootstrap_ci95": deltas_spread},
        "policy_wdl": arms,
        "policy_mean_spread": {k: float(np.mean(v)) for k, v in spread_values.items()},
        "action_changes": lock["action_changes"], "latency": latency,
        "projected_game_total_chooser_ms": {k: v["projected_12_307_decisions_ms"]
                                              for k, v in latency.items()},
        "bootstrap_seed": BOOTSTRAP_SEED, "decision_gate_passed": bool(mp_mean >= 0.02 and deltas_mp[0] > 0),
        "preregistration_sha256": lock["preregistration_sha256"],
        "source_turns_sha256": lock["source_turns_sha256"],
    }
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("actions", "confirm"))
    mode = parser.parse_args().mode
    m1381.load_lexicon()
    # M1378 references this bridge function without importing it.
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    actions() if mode == "actions" else confirm()
