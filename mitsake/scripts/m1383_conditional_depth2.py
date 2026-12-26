"""M1383: fresh confirmation of phase-gated depth-2 search."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1383_conditional_depth2_preregistration.md"
FREEZE = EXP / "M1383_source_freeze.json"
LOCK = EXP / "M1383_actions_locked.json"
PROGRESS = EXP / "M1383_terminal_progress.jsonl"
RESULT = EXP / "M1383_terminal_results.json"
ENGINE_START, WORLD_START, BOOTSTRAP_SEED = 138330000, 138340000, 138350001
NROOTS, NWORLDS, ROOTS_PER_STRATUM = 100, 4, 25
ARMS = ("current_d1", "conditional_d2")


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cohorts():
    strata, available = m1381.load_eligible()
    smoke, pilot, confirm = m1381.select_cohorts(strata, available)
    m1381.audit_cohorts(smoke, pilot, confirm)
    used = {int(smoke["source_cluster"])} | {
        int(r["source_cluster"]) for r in pilot + confirm
    }
    # Deterministic max-flow assigns each game cluster to at most one stratum;
    # greedy per-stratum selection can consume scarce cross-stratum clusters.
    options: dict[int, dict[str, dict]] = {}
    for stratum in m1381.STRATA:
        for row in strata[stratum]:
            cluster = int(row["source_cluster"])
            if cluster not in used:
                options.setdefault(cluster, {})[stratum] = row
    clusters = sorted(options, key=lambda c: hashlib.sha256(f"M1383|cluster|{c}".encode()).hexdigest())
    source, c0 = 0, 1
    s0, sink = c0 + len(clusters), c0 + len(clusters) + len(m1381.STRATA)
    graph: list[list[list[int]]] = [[] for _ in range(sink + 1)]
    def edge(a: int, b: int, cap: int) -> None:
        graph[a].append([b, cap, len(graph[b])])
        graph[b].append([a, 0, len(graph[a]) - 1])
    for ci, cluster in enumerate(clusters):
        edge(source, c0 + ci, 1)
        for si, stratum in enumerate(m1381.STRATA):
            if stratum in options[cluster]:
                edge(c0 + ci, s0 + si, 1)
    for si in range(len(m1381.STRATA)):
        edge(s0 + si, sink, ROOTS_PER_STRATUM)
    flow = 0
    while True:
        parent = [None] * len(graph)
        parent[source] = (-1, -1)
        queue = [source]
        for node in queue:
            for ei, (to, cap, _) in enumerate(graph[node]):
                if cap > 0 and parent[to] is None:
                    parent[to] = (node, ei)
                    queue.append(to)
                    if to == sink:
                        break
            if parent[sink] is not None:
                break
        if parent[sink] is None:
            break
        node = sink
        while node != source:
            prev, ei = parent[node]
            arc = graph[prev][ei]
            arc[1] -= 1
            graph[node][arc[2]][1] += 1
            node = prev
        flow += 1
    if flow != NROOTS:
        raise RuntimeError(f"M1383 disjoint stratum assignment infeasible: max flow {flow}/{NROOTS}")
    roots = []
    for ci, cluster in enumerate(clusters):
        node = c0 + ci
        for to, cap, _ in graph[node]:
            if s0 <= to < sink and cap == 0:
                stratum = m1381.STRATA[to - s0]
                roots.append(options[cluster][stratum])
                break
    if len({int(r["source_cluster"]) for r in roots}) != NROOTS:
        raise RuntimeError("M1383 source clusters overlap")
    return roots


def conditional(root: dict) -> bool:
    return root["stratum"] != "mid_lead"


def decide(root: dict, index: int):
    view = deserialize_view(root["public_view"], m1381.LEXICON)
    seed = ENGINE_START + index
    base = m1381.choose_one(view, seed, "current_d1")
    cand = m1381.choose_one(view, seed, "d2_spread") if conditional(root) else base
    if not base["legal_in_top6"] or not cand["legal_in_top6"]:
        raise RuntimeError("M1383 action escaped legal equity top-six")
    return base, cand


def actions() -> None:
    if any(p.exists() for p in (LOCK, PROGRESS, RESULT)):
        raise FileExistsError("M1383 output already exists")
    m1381.load_freeze(require_model=False)
    roots = cohorts()
    rows = []
    actions_obj = []
    for i, root in enumerate(roots):
        base, cand = decide(root, i)
        actions_obj.append((base["move"], cand["move"]))
        rows.append({
            "index": i, "source_cluster": int(root["source_cluster"]),
            "source_turn": int(root["source_turn"]), "stratum": root["stratum"],
            "conditional_depth2": conditional(root),
            "public_root_sha256": m1381.root_id(root),
            "policies": {"current_d1": {k: v for k, v in base.items() if k != "move"},
                         "conditional_d2": {k: v for k, v in cand.items() if k != "move"}},
        })
    latency = {}
    for arm in ARMS:
        values = [r["policies"][arm]["decision_ms"] for r in rows]
        latency[arm] = {"p50_ms": float(np.percentile(values, 50)),
                        "p95_ms": float(np.percentile(values, 95)), "max_ms": float(max(values)),
                        "mean_ms": float(np.mean(values)),
                        "projected_game_chooser_ms": float(np.mean(values) * 12.307)}
    gate = all(x["p95_ms"] <= 2000 and x["max_ms"] <= 2050 for x in latency.values())
    result = {"experiment": "M1383", "stage": "actions_locked" if gate else "stopped_clock_gate",
              "preregistration_sha256": file_sha(PREREG), "source_turns_sha256": file_sha(m1381.SOURCE),
              "engine_seed_range": [ENGINE_START, ENGINE_START + NROOTS - 1],
              "world_seed_range": [WORLD_START, WORLD_START + NROOTS * NWORLDS - 1],
              "worlds_per_root": NWORLDS, "clock_gate_passed": gate,
              "action_changes": sum(r["policies"]["current_d1"]["action"] !=
                                     r["policies"]["conditional_d2"]["action"] for r in rows),
              "latency": latency, "roots": rows}
    LOCK.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "roots"}, indent=2))


def confirm() -> None:
    m1381.load_freeze(require_model=False)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["files"].items():
        if file_sha(ROOT / relative) != expected:
            raise RuntimeError(f"M1383 frozen source changed: {relative}")
    lock = json.loads(LOCK.read_text(encoding="utf-8-sig"))
    if lock.get("stage") != "actions_locked" or not lock.get("clock_gate_passed"):
        raise RuntimeError("M1383 action/clock gate did not pass")
    if lock["preregistration_sha256"] != file_sha(PREREG):
        raise RuntimeError("M1383 preregistration changed")
    if file_sha(m1381.SOURCE) != lock["source_turns_sha256"]:
        raise RuntimeError("M1383 source turns changed")
    if any(p.exists() for p in (PROGRESS, RESULT)):
        raise FileExistsError("M1383 terminal outputs already exist")
    roots = cohorts()
    if len(roots) != NROOTS or len(lock["roots"]) != NROOTS:
        raise RuntimeError("M1383 root count mismatch")
    # Recompute and verify every action before drawing any hidden world.
    moves = []
    for i, (root, locked) in enumerate(zip(roots, lock["roots"])):
        if (locked["index"] != i or locked["source_cluster"] != root["source_cluster"]
                or locked["public_root_sha256"] != m1381.root_id(root)):
            raise RuntimeError(f"M1383 root mismatch at {i}")
        base, cand = decide(root, i)
        for arm, obj in (("current_d1", base), ("conditional_d2", cand)):
            if obj["action"] != locked["policies"][arm]["action"]:
                raise RuntimeError(f"M1383 action replay mismatch at {i}/{arm}")
        moves.append((base["move"], cand["move"]))
    wdl = {a: {"W": 0, "D": 0, "L": 0} for a in ARMS}
    spreads = {a: [] for a in ARMS}
    root_mp, root_spread = [], []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as f:
        for i, (root, locked) in enumerate(zip(roots, lock["roots"])):
            view = deserialize_view(root["public_view"], m1381.LEXICON)
            actor = int(view.player)
            mp_delta, spread_delta = [], []
            for wi in range(NWORLDS):
                seed = WORLD_START + i * NWORLDS + wi
                world = {}
                for arm_i, arm in enumerate(ARMS):
                    game = m1381.terminal.make_world(view, seed)
                    game.apply(moves[i][arm_i])
                    scores = m1381.terminal.finish(game, random.Random(seed ^ 0x4D31333833))
                    diff = int(scores[actor] - scores[1 - actor])
                    mp = 1.0 if diff > 0 else .5 if diff == 0 else 0.0
                    world[arm] = (mp, diff)
                    wdl[arm]["W" if diff > 0 else "D" if diff == 0 else "L"] += 1
                    spreads[arm].append(diff)
                dm, ds = world[ARMS[1]][0] - world[ARMS[0]][0], world[ARMS[1]][1] - world[ARMS[0]][1]
                mp_delta.append(dm); spread_delta.append(ds)
                f.write(json.dumps({"root_index": i, "world_index": wi, "world_seed": seed,
                    "source_cluster": root["source_cluster"], "stratum": root["stratum"],
                    "public_root_sha256": locked["public_root_sha256"],
                    "mp_delta_candidate_minus_d1": dm, "spread_delta_candidate_minus_d1": ds},
                    allow_nan=False) + "\n")
                f.flush()
            root_mp.append(float(np.mean(mp_delta)))
            root_spread.append(float(np.mean(spread_delta)))
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    ci = []
    for values in (root_mp, root_spread):
        sample = np.asarray(values)
        boot = rng.choice(sample, size=(20000, NROOTS), replace=True).mean(axis=1)
        ci.append([float(x) for x in np.percentile(boot, [2.5, 97.5])])
    mean_mp = float(np.mean(root_mp))
    result = {"experiment": "M1383", "stage": "terminal_complete", "roots": NROOTS,
              "paired_worlds": NROOTS * NWORLDS, "action_changes": lock["action_changes"],
              "mp_delta_candidate_minus_d1": {"mean_per_root": mean_mp, "cluster_bootstrap_ci95": ci[0]},
              "spread_delta_candidate_minus_d1": {"mean_per_root": float(np.mean(root_spread)),
                                                   "cluster_bootstrap_ci95": ci[1]},
              "policy_wdl": wdl, "policy_mean_spread": {a: float(np.mean(spreads[a])) for a in ARMS},
              "latency": lock["latency"], "bootstrap_seed": BOOTSTRAP_SEED,
              "advance": bool(mean_mp >= .02 and ci[0][0] > 0),
              "preregistration_sha256": lock["preregistration_sha256"],
              "source_turns_sha256": lock["source_turns_sha256"]}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("actions", "confirm"))
    mode = parser.parse_args().mode
    m1381.load_lexicon()
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    actions() if mode == "actions" else confirm()
