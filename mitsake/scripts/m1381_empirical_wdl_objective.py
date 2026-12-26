"""M1381: compare current depth-1, depth-2 spread, and empirical-WDL root choices."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import random
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402
import m1378_depth1_marginal_terminal as terminal  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1381_empirical_wdl_objective_preregistration.md"
FREEZE = EXP / "M1381_source_freeze.json"
STRATA = ("low_lead", "low_trail", "mid_lead", "mid_trail")
SMOKE_SEED = 138150001
PILOT_START, PILOT_N = 138110000, 24
CONFIRM_START, CONFIRM_N = 138120000, 96
WORLD_START, WORLD_N = 138130000, 384
BOOTSTRAP_SEED = 138140001
WORLD_PER_ROOT = 4
LEXICON: Lexicon | None = None


def sha_bytes(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def move_id(move: Any) -> str:
    payload = [move.kind, move.placement_key(), move.exchange]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def root_id(row: dict[str, Any]) -> str:
    return digest(json.dumps(row["public_view"], sort_keys=True, separators=(",", ":")))


def root_stratum(view: dict[str, Any]) -> str | None:
    bag = int(view["bag_count"])
    if not 7 <= bag <= 30:
        return None
    player = int(view["player"])
    margin = int(view["scores"][player]) - int(view["scores"][1 - player])
    return ("low_" if bag <= 14 else "mid_") + ("lead" if margin >= 0 else "trail")


def load_eligible() -> tuple[dict[str, list[dict[str, Any]]], dict[int, dict[str, Any]]]:
    if LEXICON is None:
        raise RuntimeError("lexicon not loaded")
    forbidden = {"opponent_rack", "opponent_tiles", "hidden_rack", "actual_rack", "ordered_bag", "bag_order"}
    by_stratum: dict[str, dict[int, dict[str, Any]]] = {s: {} for s in STRATA}
    smoke_by_seed: dict[int, dict[str, Any]] = {}
    with SOURCE.open(encoding="utf-8") as source:
        for line in source:
            raw = json.loads(line)
            # Cohort construction reads only the public view and routing identifiers.
            view_data = raw.get("public_view_before")
            if (raw.get("event_type") != "completed_decision" or not isinstance(view_data, dict)
                    or int(raw.get("player", -1)) != int(raw.get("search_seat", -2))):
                continue
            if forbidden.intersection(view_data):
                raise ValueError("public view contains forbidden hidden-state fields")
            view = serialize_view(deserialize_view(view_data, LEXICON))
            stratum = root_stratum(view)
            if stratum is None:
                continue
            seed = int(raw["seed"])
            if seed == 20303149:
                continue
            turn = int(raw["turn_index"])
            row = {"source_cluster": seed, "source_turn": turn,
                   "public_view": view, "stratum": stratum}
            old = smoke_by_seed.get(seed)
            if old is None or digest(f"M1381|smoke|{seed}|{turn}") < digest(
                    f"M1381|smoke|{seed}|{old['source_turn']}"):
                smoke_by_seed[seed] = row
            old = by_stratum[stratum].get(seed)
            key = digest(f"M1381|{seed}|{turn}|{stratum}")
            if old is None or key < digest(f"M1381|{seed}|{old['source_turn']}|{stratum}"):
                by_stratum[stratum][seed] = row
    strata = {
        s: sorted(rows.values(), key=lambda r: digest(f"M1381|cluster|{r['source_cluster']}"))
        for s, rows in by_stratum.items()
    }
    return strata, smoke_by_seed


def select_cohorts(strata: dict[str, list[dict[str, Any]]],
                   smoke_by_seed: dict[int, dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    smoke = min(smoke_by_seed.values(), key=lambda r: digest(f"M1381|smoke-cluster|{r['source_cluster']}"))
    used = {int(smoke["source_cluster"])}
    pilot: list[dict[str, Any]] = []
    for stratum in STRATA:
        got = 0
        for row in strata[stratum]:
            seed = int(row["source_cluster"])
            if seed in used:
                continue
            pilot.append(row)
            used.add(seed)
            got += 1
            if got == 6:
                break
        if got != 6:
            raise ValueError(f"pilot stratum infeasible: {stratum} {got}/6")
    confirm: list[dict[str, Any]] = []
    for stratum in STRATA:
        got = 0
        for row in strata[stratum]:
            seed = int(row["source_cluster"])
            if seed in used:
                continue
            confirm.append(row)
            used.add(seed)
            got += 1
            if got == 24:
                break
        if got != 24:
            raise ValueError(f"confirmation stratum infeasible: {stratum} {got}/24")
    return smoke, pilot, confirm


def load_freeze(*, require_model: bool) -> dict[str, Any]:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["hashes"].items():
        if sha_bytes(ROOT / relative).lower() != str(expected).lower():
            raise ValueError(f"M1381 frozen input changed: {relative}")
    native_path = Path(importlib.util.find_spec("scrabble_native").origin).parent
    native_bins = list(native_path.glob("*.pyd"))
    if len(native_bins) != 1 or sha_bytes(native_bins[0]).lower() != freeze["native_binary_sha256"].lower():
        raise ValueError("M1381 native extension hash mismatch")
    if require_model:
        raise ValueError("M1381 has no learned model; this mode is not used")
    return freeze


def load_lexicon() -> None:
    global LEXICON
    path = default_lexicon_path()
    LEXICON = Lexicon(path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)
    terminal.LEXICON = LEXICON


def choose_one(view, seed: int, objective: str) -> dict[str, Any]:
    depth = 1 if objective == "current_d1" else 2
    kwargs: dict[str, Any] = {}
    if objective == "d2_wdl":
        kwargs["depth2_objective"] = "empirical_win_prob"
    elif objective == "d2_spread":
        kwargs["depth2_objective"] = "spread"
    agent = SearchAgent(
        seed=seed, candidates=6, trials=4, exact_endgame=True,
        exact_endgame_tile_threshold=6, reply_eval="max_score", rollout_depth=depth,
        rollout_depth_ms_cap=1800.0, reject_score_sacrifice_override=True,
        candidate_pool="equity", **kwargs,
    )
    support_rows = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    support = list(support_rows)
    start = time.perf_counter_ns()
    move = agent.choose(view)
    elapsed = (time.perf_counter_ns() - start) / 1_000_000.0
    if not any(move == candidate for candidate in support):
        raise ValueError(f"{objective} selected outside native equity top-six")
    stats = agent.last_stats
    return {
        "action": move_id(move), "legal_in_top6": True,
        "decision_ms": elapsed,
        "completed_trials": int(getattr(stats, "simulations", 0)),
        "depth2_full_calls": int(getattr(stats, "depth2_trials_full", 0)),
        "depth2_cap_hits": int(getattr(stats, "depth2_cap_hits", 0)),
        "move": move,
    }


def decide_roots(roots: list[dict[str, Any]], seed_start: int) -> list[dict[str, Any]]:
    decided = []
    for index, root in enumerate(roots):
        view = deserialize_view(root["public_view"], LEXICON)
        engine_seed = seed_start + index
        policies = {name: choose_one(view, engine_seed, name)
                    for name in ("current_d1", "d2_spread", "d2_wdl")}
        record = {"index": index, "source_cluster": root["source_cluster"],
                  "source_turn": root["source_turn"], "stratum": root["stratum"],
                  "public_root_sha256": root_id(root),
                  "policies": {k: {f: v for f, v in result.items() if f != "move"}
                               for k, result in policies.items()}}
        record["_moves"] = {k: v["move"] for k, v in policies.items()}
        decided.append(record)
    return decided


def public_actions(decided: list[dict[str, Any]], stage: str) -> dict[str, Any]:
    rows = []
    for row in decided:
        rows.append({k: v for k, v in row.items() if k != "_moves"})
    return {"experiment": "M1381", "stage": stage, "roots": rows,
            "source_turns_sha256": sha_bytes(SOURCE),
            "depth2_objectives": {"control": "spread", "candidate": "empirical_win_prob"}}


def audit_cohorts(smoke: dict[str, Any], pilot: list[dict[str, Any]], confirm: list[dict[str, Any]]) -> None:
    smoke_seed = int(smoke["source_cluster"])
    p = {int(r["source_cluster"]) for r in pilot}
    c = {int(r["source_cluster"]) for r in confirm}
    if len(p) != 24 or len(c) != 96 or smoke_seed in p | c or p & c or len(p | c) != 120:
        raise ValueError("M1381 source-cluster disjointness failed")
    if 20303149 in {smoke_seed} | p | c:
        raise ValueError("M1381 excluded exposed cluster was selected")


def smoke() -> None:
    load_freeze(require_model=False)
    strata, candidates = load_eligible()
    root, pilot, confirm = select_cohorts(strata, candidates)
    audit_cohorts(root, pilot, confirm)
    decided = decide_roots([root], SMOKE_SEED)
    record = public_actions(decided, "smoke_actions_locked")
    record["root_disjoint_from_cohorts"] = True
    record["terminal_outcomes_opened"] = False
    record["strata_eligible_clusters"] = {k: len(v) for k, v in strata.items()}
    path = EXP / "M1381_smoke.json"
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"seed_cluster": root["source_cluster"], "stratum": root["stratum"],
                      "policies": record["roots"][0]["policies"],
                      "strata_eligible_clusters": record["strata_eligible_clusters"]}, indent=2))


def pilot() -> None:
    load_freeze(require_model=False)
    strata, candidates = load_eligible()
    smoke_root, roots, confirm = select_cohorts(strata, candidates)
    audit_cohorts(smoke_root, roots, confirm)
    if len(roots) != PILOT_N:
        raise ValueError("M1381 pilot cohort size mismatch")
    decided = decide_roots(roots, PILOT_START)
    actions_path = EXP / "M1381_pilot_actions_locked.json"
    result_path = EXP / "M1381_pilot.json"
    if actions_path.exists() or result_path.exists():
        raise FileExistsError("M1381 pilot outputs already exist")
    actions_path.write_text(json.dumps(public_actions(decided, "pilot_actions_locked"), indent=2,
                                       allow_nan=False) + "\n", encoding="utf-8")
    wdl_changed = sum(r["policies"]["d2_wdl"]["action"] != r["policies"]["d2_spread"]["action"]
                      for r in decided)
    result = {"experiment": "M1381", "stage": "pilot_complete", "roots": len(decided),
              "d2_wdl_vs_spread_changed": wdl_changed,
              "root_latency_ms": {name: {"p95": float(np.percentile([r["policies"][name]["decision_ms"] for r in decided], 95)),
                                          "max": max(r["policies"][name]["decision_ms"] for r in decided)}
                                  for name in ("current_d1", "d2_spread", "d2_wdl")},
              "terminal_outcomes_opened": False,
              "advance": bool(wdl_changed >= 4 and all(
                  max(r["policies"][name]["decision_ms"] for r in decided) <= 2050.0
                  and np.percentile([r["policies"][name]["decision_ms"] for r in decided], 95) <= 2000.0
                  for name in ("current_d1", "d2_spread", "d2_wdl")))}
    result_path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def points(diff: int) -> float:
    return 1.0 if diff > 0 else (0.5 if diff == 0 else 0.0)


def class_name(value: float) -> str:
    return "W" if value == 1.0 else "D" if value == 0.5 else "L"


def confirm() -> None:
    load_freeze(require_model=False)
    strata, candidates = load_eligible()
    smoke_root, pilot_roots, roots = select_cohorts(strata, candidates)
    audit_cohorts(smoke_root, pilot_roots, roots)
    pilot_result = json.loads((EXP / "M1381_pilot.json").read_text(encoding="utf-8-sig"))
    if not pilot_result.get("advance"):
        raise ValueError("M1381 registered pilot gate did not pass")
    if len(roots) != CONFIRM_N:
        raise ValueError("M1381 confirmation cohort size mismatch")
    actions_path = EXP / "M1381_confirm_actions_locked.json"
    progress_path = EXP / "M1381_confirm_progress.jsonl"
    output_path = EXP / "M1381_confirm.json"
    if any(p.exists() for p in (actions_path, progress_path, output_path)):
        raise FileExistsError("M1381 confirmation output already exists")
    decided = decide_roots(roots, CONFIRM_START)
    lock = public_actions(decided, "confirm_actions_locked")
    lock["world_seed_range"] = [WORLD_START, WORLD_START + WORLD_N - 1]
    lock["worlds_per_root"] = WORLD_PER_ROOT
    actions_path.write_text(json.dumps(lock, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    rows: list[dict[str, Any]] = []
    with progress_path.open("x", encoding="utf-8", newline="\n") as progress:
        for root_index, (root, action_row) in enumerate(zip(roots, decided)):
            view = deserialize_view(root["public_view"], LEXICON)
            actor = int(view.player)
            for world_index in range(WORLD_PER_ROOT):
                world_seed = WORLD_START + root_index * WORLD_PER_ROOT + world_index
                world_results: dict[str, tuple[float, int]] = {}
                for name in ("current_d1", "d2_spread", "d2_wdl"):
                    game = terminal.make_world(view, world_seed)
                    game.apply(action_row["_moves"][name])
                    scores = terminal.finish(game, random.Random(world_seed ^ 0x4D31333831))
                    diff = int(scores[actor] - scores[1 - actor])
                    world_results[name] = (points(diff), diff)
                row = {"root_index": root_index, "source_cluster": root["source_cluster"],
                       "world_index": world_index, "world_seed": world_seed,
                       "public_root_sha256": action_row["public_root_sha256"],
                       "stratum": root["stratum"],
                       "mp": {k: v[0] for k, v in world_results.items()},
                       "spread": {k: v[1] for k, v in world_results.items()}}
                rows.append(row)
                progress.write(json.dumps(row, allow_nan=False) + "\n")
                progress.flush()
    by_root: dict[int, list[dict[str, Any]]] = {i: [] for i in range(CONFIRM_N)}
    for row in rows:
        by_root[int(row["root_index"])].append(row)
    root_deltas = {
        "d2_wdl_vs_spread": [float(np.mean([r["mp"]["d2_wdl"] - r["mp"]["d2_spread"] for r in by_root[i]]))
                             for i in range(CONFIRM_N)],
        "d2_wdl_vs_current_d1": [float(np.mean([r["mp"]["d2_wdl"] - r["mp"]["current_d1"] for r in by_root[i]]))
                                  for i in range(CONFIRM_N)],
        "d2_spread_vs_current_d1": [float(np.mean([r["mp"]["d2_spread"] - r["mp"]["current_d1"] for r in by_root[i]]))
                                    for i in range(CONFIRM_N)],
    }
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    intervals = {}
    for key, values in root_deltas.items():
        arr = np.asarray(values, dtype=np.float64)
        boots = np.asarray([rng.choice(arr, size=CONFIRM_N, replace=True).mean() for _ in range(20000)])
        intervals[key] = {"mean": float(arr.mean()),
                          "ci95": [float(v) for v in np.percentile(boots, [2.5, 97.5])],
                          "roots_positive": int(np.sum(arr > 0)),
                          "roots_negative": int(np.sum(arr < 0))}
    result = {"experiment": "M1381", "stage": "terminal_complete", "roots": CONFIRM_N,
              "worlds": len(rows), "policies": {}, "paired_mp": intervals,
              "action_changes": {
                  "d2_wdl_vs_spread": sum(r["policies"]["d2_wdl"]["action"] != r["policies"]["d2_spread"]["action"] for r in decided),
                  "d2_spread_vs_current_d1": sum(r["policies"]["d2_spread"]["action"] != r["policies"]["current_d1"]["action"] for r in decided),
                  "d2_wdl_vs_current_d1": sum(r["policies"]["d2_wdl"]["action"] != r["policies"]["current_d1"]["action"] for r in decided)},
              "spread_mean_delta": {
                  key: float(np.mean([r["spread"][left] - r["spread"][right] for r in rows]))
                  for key, (left, right) in {
                      "d2_wdl_vs_spread": ("d2_wdl", "d2_spread"),
                      "d2_wdl_vs_current_d1": ("d2_wdl", "current_d1"),
                      "d2_spread_vs_current_d1": ("d2_spread", "current_d1"),
                  }.items()},
              "bootstrap_seed": BOOTSTRAP_SEED,
              "world_seed_range": [WORLD_START, WORLD_START + WORLD_N - 1],
              "outcome_data_source_for_root_selection": False,
              "advance": bool(intervals["d2_wdl_vs_spread"]["mean"] >= 0.02
                              and intervals["d2_wdl_vs_spread"]["ci95"][0] > 0),
              "root_actions": [{k: v for k, v in r.items() if k != "_moves"} for r in decided],
              "root_decision_latency_ms": {
                  name: {"p50": float(np.percentile([r["policies"][name]["decision_ms"] for r in decided], 50)),
                         "p95": float(np.percentile([r["policies"][name]["decision_ms"] for r in decided], 95)),
                         "max": max(r["policies"][name]["decision_ms"] for r in decided),
                         "projected_12_307_decisions_ms": float(np.mean([r["policies"][name]["decision_ms"] for r in decided]) * 12.307)}
                  for name in ("current_d1", "d2_spread", "d2_wdl")},
              "source_turns_sha256": sha_bytes(SOURCE)}
    for name in ("current_d1", "d2_spread", "d2_wdl"):
        result["policies"][name] = {
            "wdl": {label: sum(row["mp"][name] == value for row in rows)
                    for label, value in (("W", 1.0), ("D", 0.5), ("L", 0.0))},
            "mean_spread": float(np.mean([row["spread"][name] for row in rows])),
            "decision_time_ms": result["root_decision_latency_ms"][name],
        }
    output_path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "root_actions"}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("smoke", "pilot", "confirm"), required=True)
    args = parser.parse_args()
    load_lexicon()
    if args.mode == "smoke":
        smoke()
    elif args.mode == "pilot":
        pilot()
    else:
        confirm()


if __name__ == "__main__":
    main()
