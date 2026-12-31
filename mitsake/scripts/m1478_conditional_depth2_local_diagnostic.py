"""M1478: fresh local conditional-depth-2 terminal proxy diagnostic."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_topk_static_equity,
    native_rank_search_candidates,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1476_main_control_turns.jsonl"
OUT = EXP / "M1478_development_diagnostic.json"
STRATA = ("low_lead", "low_trail", "mid_lead", "mid_trail")
PER_STRATUM = 25
ENGINE_START = 147810000
WORLD_START = 147820000
BOOTSTRAP_SEED = 14780123
NWORLDS = 4
ARMS = ("current_d1", "conditional_d2")


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def move_key(move) -> str:
    return digest(json.dumps([move.kind, move.placement_key(), move.exchange],
                             separators=(",", ":")))


def root_hash(view) -> str:
    return digest(json.dumps(view, sort_keys=True, separators=(",", ":")))


def load_lexicon() -> Lexicon:
    path = default_lexicon_path()
    lex = Lexicon(path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)
    m1381.LEXICON = lex
    m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    return lex


def collect_roots(lex: Lexicon):
    by_stratum = {s: {} for s in STRATA}
    with SOURCE.open(encoding="utf-8") as f:
        for line in f:
            raw = json.loads(line)
            if (raw.get("event_type") != "completed_decision"
                    or raw.get("agent_id") != "search"):
                continue
            view = raw.get("public_view_before")
            if not isinstance(view, dict):
                continue
            bag = int(view.get("bag_count", -1))
            if not 7 <= bag <= 30:
                continue
            player = int(view["player"])
            scores = view["scores"]
            margin = int(scores[player]) - int(scores[1 - player])
            stratum = ("low_" if bag <= 14 else "mid_") + ("lead" if margin >= 0 else "trail")
            seed = int(raw["seed"])
            turn = int(raw["turn_index"])
            key = digest(f"M1478|{seed}|{turn}|{stratum}")
            old = by_stratum[stratum].get(seed)
            if old is None or key < old["key"]:
                by_stratum[stratum][seed] = {
                    "source_cluster": seed, "source_turn": turn, "stratum": stratum,
                    "public_view": view, "key": key,
                }
    # Deterministic max-flow assignment of distinct source clusters to strata.
    options = {}
    for s in STRATA:
        for seed, row in by_stratum[s].items():
            options.setdefault(seed, {})[s] = row
    clusters = sorted(options, key=lambda c: digest(f"M1478|cluster|{c}"))
    source, c0 = 0, 1
    s0, sink = c0 + len(clusters), c0 + len(clusters) + len(STRATA)
    graph = [[] for _ in range(sink + 1)]

    def edge(a, b, cap):
        graph[a].append([b, cap, len(graph[b])])
        graph[b].append([a, 0, len(graph[a]) - 1])

    for ci, cluster in enumerate(clusters):
        edge(source, c0 + ci, 1)
        for si, s in enumerate(STRATA):
            if s in options[cluster]:
                edge(c0 + ci, s0 + si, 1)
    for si in range(len(STRATA)):
        edge(s0 + si, sink, PER_STRATUM)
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
    if flow != len(STRATA) * PER_STRATUM:
        raise RuntimeError(f"M1478 max-flow infeasible: {flow}/{len(STRATA)*PER_STRATUM}")
    roots = []
    for ci, cluster in enumerate(clusters):
        node = c0 + ci
        for to, cap, _ in graph[node]:
            if s0 <= to < sink and cap == 0:
                stratum = STRATA[to - s0]
                roots.append(options[cluster][stratum])
                break
    roots.sort(key=lambda r: r["stratum"])
    if len(roots) != 100 or len({r["source_cluster"] for r in roots}) != 100:
        raise RuntimeError("M1478 root count/uniqueness failed")
    return roots


def choose_action(lex, view, seed: int, depth: int):
    agent = SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=depth,
        rollout_depth_ms_cap=2500.0 if depth == 1 else 1800.0,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0, search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    support = list(native_rank_search_candidates(view, candidates=6,
                                                 candidate_pool="equity"))
    t0 = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter() - t0) * 1000.0
    if not any(move == candidate for candidate in support):
        raise RuntimeError("M1478 action escaped equity top-six")
    return move, elapsed, int(getattr(agent.last_stats, "simulations", 0))


def finish(game, lex: Lexicon, seed: int):
    return m1381.terminal.finish(game, random.Random(seed ^ 0x4D313438))


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex = load_lexicon()
    roots = collect_roots(lex)
    rows = []
    progress_start = time.perf_counter()
    for i, root in enumerate(roots):
        raw_view = root["public_view"]
        view = deserialize_view(raw_view, lex)
        actor = int(view.player)
        seed = ENGINE_START + i
        is_conditional = (int(view.bag_count) <= 14
                          or (int(view.scores[actor]) - int(view.scores[1 - actor]) < 0))
        base_move, base_ms, base_trials = choose_action(lex, view, seed, 1)
        if is_conditional:
            cand_move, cand_ms, cand_trials = choose_action(lex, view, seed, 2)
        else:
            cand_move, cand_ms, cand_trials = base_move, base_ms, base_trials
        changed = move_key(base_move) != move_key(cand_move)
        mp_deltas, spread_deltas = [], []
        for wi in range(NWORLDS):
            wseed = WORLD_START + i * NWORLDS + wi
            vals = {}
            for arm, move in (("current_d1", base_move), ("conditional_d2", cand_move)):
                game = m1381.terminal.make_world(view, wseed)
                game.apply(move)
                scores = finish(game, lex, wseed)
                diff = int(scores[actor] - scores[1 - actor])
                mp = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
                vals[arm] = (mp, diff)
            mp_deltas.append(vals["conditional_d2"][0] - vals["current_d1"][0])
            spread_deltas.append(vals["conditional_d2"][1] - vals["current_d1"][1])
        rows.append({
            "index": i, "source_cluster": root["source_cluster"],
            "source_turn": root["source_turn"], "stratum": root["stratum"],
            "public_root_sha256": root_hash(raw_view),
            "conditional_depth2": is_conditional,
            "action_changed": changed,
            "base_action": move_key(base_move), "candidate_action": move_key(cand_move),
            "base_ms": round(base_ms, 3), "candidate_ms": round(cand_ms, 3),
            "base_trials": base_trials, "candidate_trials": cand_trials,
            "mp_delta": statistics.fmean(mp_deltas),
            "spread_delta": statistics.fmean(spread_deltas),
            "mp_worlds": mp_deltas, "spread_worlds": spread_deltas,
        })
        print(json.dumps({"root": i, "stratum": root["stratum"],
                          "conditional": is_conditional, "changed": changed}), flush=True)

    def boot_ci(values, seed):
        rng = random.Random(seed)
        n = len(values)
        means = sorted(statistics.fmean(rng.choice(values) for _ in range(n))
                       for _ in range(20_000))
        return [means[499], means[19_499]]

    base_ms = [r["base_ms"] for r in rows]
    cand_ms = [r["candidate_ms"] for r in rows]
    mp = [r["mp_delta"] for r in rows]
    sp = [r["spread_delta"] for r in rows]
    by_stratum = {}
    for s in STRATA:
        vals = [r for r in rows if r["stratum"] == s]
        by_stratum[s] = {
            "n": len(vals), "changed": sum(r["action_changed"] for r in vals),
            "mp_delta": statistics.fmean(r["mp_delta"] for r in vals),
            "spread_delta": statistics.fmean(r["spread_delta"] for r in vals),
        }
    clock_ok = (sorted(cand_ms)[int(0.95 * (len(cand_ms) - 1))] <= 2000.0
                and max(cand_ms) <= 2050.0)
    result = {
        "experiment": "M1478", "stage": "development_terminal_proxy_diagnostic",
        "source": SOURCE.name, "source_fields": "public public_view_before only; no outcome fields",
        "roots": len(rows), "paired_worlds": len(rows) * NWORLDS,
        "conditional_roots": sum(r["conditional_depth2"] for r in rows),
        "action_changes": sum(r["action_changed"] for r in rows),
        "mp_delta_mean": statistics.fmean(mp),
        "mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED),
        "spread_delta_mean": statistics.fmean(sp),
        "spread_delta_ci95": boot_ci(sp, BOOTSTRAP_SEED + 1),
        "base_ms": {"mean": round(statistics.fmean(base_ms), 3),
                    "max": round(max(base_ms), 3)},
        "candidate_ms": {"mean": round(statistics.fmean(cand_ms), 3),
                         "p95": round(sorted(cand_ms)[int(0.95 * (len(cand_ms) - 1))], 3),
                         "max": round(max(cand_ms), 3)},
        "clock_gate_passed": clock_ok,
        "by_stratum": by_stratum,
        "official_seeds_used": False,
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - progress_start, 2),
        "rows": rows,
    }
    result["advance_to_official_panel"] = (
        result["action_changes"] >= 10
        and clock_ok
        and result["mp_delta_mean"] > 0.0
        and result["mp_delta_ci95"][0] > 0.0
    )
    result["gate"] = {
        "action_changes_at_least_10": result["action_changes"] >= 10,
        "clock_ok": clock_ok,
        "mp_mean_positive": result["mp_delta_mean"] > 0.0,
        "mp_ci_lower_positive": result["mp_delta_ci95"][0] > 0.0,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_official_panel"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
