from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1286_audited_game_loss_decision_diagnostic as prior
import m1287_late_root_omission_replication as m1287
from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
M1286 = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
M1287 = EXP / "M1287_late_root_omission_replication.json"
OUTPUT = EXP / "M1288_late_score_root_replacement_screen.json"
SEED = 128809041
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selected_rows() -> tuple[list[dict], dict]:
    records, outcomes = prior.load_games()
    by_seed: dict[int, set[int]] = {}
    by_game: dict[int, list[dict]] = {}
    for row in records:
        seed, game = int(row["seed"]), int(row["game_index"])
        by_seed.setdefault(seed, set()).add(game)
        by_game.setdefault(game, []).append(row)
    excluded = set(map(int, json.loads(M1286.read_text(encoding="utf-8-sig"))["selected_clusters"]))
    excluded |= set(map(int, json.loads(M1287.read_text(encoding="utf-8-sig"))["selected_clusters"]))
    cells = {"win": [], "loss": []}
    for seed, game_ids in by_seed.items():
        if seed in excluded:
            continue
        game = min(game_ids)
        label = outcomes[game]
        if label not in cells:
            continue
        plays = [r for r in by_game[game] if r.get("agent_id") == "search"
                 and r.get("move_kind") == "play" and 7 <= int(r["bag_count_before"]) <= 19]
        if plays:
            row = min(plays, key=lambda r: (abs(int(r["bag_count_before"]) - 13), int(r["turn_index"])))
            cells[label].append({"phase": "late", "outcome": label, "cluster": seed, "row": row})
    selected, smoke = [], []
    availability = {label: len(cells[label]) for label in ("win", "loss")}
    for label in ("win", "loss"):
        ordered = sorted(cells[label], key=lambda item: hashlib.sha256(
            f"M1288:{label}:{item['cluster']}".encode()).digest())
        selected.extend(ordered[:6])
        smoke.extend(ordered[6:7])
    ids = [int(x["cluster"]) for x in selected]
    if len(set(ids)) != len(ids) or set(ids) & excluded:
        raise RuntimeError("M1288 selected cluster overlap failure")
    return selected, {"rows": [x["row"] for x in smoke], "excluded": excluded,
                      "availability": availability}


def move_id(move) -> str:
    return prior.root_key(move)


def support(view, pool: str) -> list:
    legal = prior.generate_plays(view.board, view.rack, view.lexicon)
    return _rank_search_candidates(legal, view, candidates=6, candidate_pool=pool)


def bootstrap(rows: list[dict]) -> tuple[float, list[float]]:
    wins = [float(r["control_regret"]) - float(r["candidate_regret"]) for r in rows if r["outcome"] == "win"]
    losses = [float(r["control_regret"]) - float(r["candidate_regret"]) for r in rows if r["outcome"] == "loss"]
    if len(wins) != 6 or len(losses) != 6:
        raise RuntimeError("M1288 W/L balance mismatch")
    rng = random.Random(128809042)
    values = sorted(statistics.fmean(losses[rng.randrange(6)] for _ in range(6)) * .5
                    + statistics.fmean(wins[rng.randrange(6)] for _ in range(6)) * .5
                    for _ in range(BOOTSTRAPS))
    return statistics.fmean([*wins, *losses]), [values[499], values[19_499]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if OUTPUT.exists() and not (args.preflight or args.smoke):
        raise SystemExit(f"refusing overwrite: {OUTPUT}")
    selected, smoke = selected_rows()
    if args.preflight:
        print(json.dumps({"available_clusters": smoke["availability"],
                          "registered_cohort_feasible": len(selected) == 12 and
                          sum(x["outcome"] == "win" for x in selected) == 6 and
                          sum(x["outcome"] == "loss" for x in selected) == 6,
                          "selected": [{k: v for k, v in x.items() if k != "row"} for x in selected],
                          "smoke_clusters": [int(x["seed"]) for x in smoke["rows"]]}, indent=2))
        return 0
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = prior.get_cached_lexicon(str(prior.default_lexicon_path()))
    _ensure_trie(lexicon)
    if not args.smoke and (len(selected) != 12 or
                           sum(x["outcome"] == "win" for x in selected) != 6 or
                           sum(x["outcome"] == "loss" for x in selected) != 6):
        raise SystemExit("registered M1288 cohort infeasible; refusing to run a changed cohort")
    items = ([{"phase": "smoke", "outcome": "excluded", "cluster": int(smoke["rows"][0]["seed"]),
               "row": smoke["rows"][0]}] if args.smoke else selected)
    rows = []
    for vi, item in enumerate(items):
        view = prior.codec.parse_view(item["row"]["public_view_before"], lexicon)
        py_eq = support(view, "equity")
        py_new = support(view, "late_score_replacement")
        rust_new = native_rank_search_candidates(view, candidates=6, candidate_pool="late_score_replacement")
        if [move_id(x) for x in py_new] != [move_id(x) for x in rust_new]:
            raise RuntimeError(f"Python/Rust root support mismatch cluster={item['cluster']}")
        if int(item["row"]["bag_count_before"]) > 19 and [move_id(x) for x in py_eq] != [move_id(x) for x in py_new]:
            raise RuntimeError("late replacement activated above bag threshold")
        if args.smoke:
            print(json.dumps({"status": "EXCLUDED_SMOKE", "cluster": item["cluster"],
                              "root_count": len(py_new), "native_parity": True}))
            return 0
        value = prior.values_for_position(item, lexicon, SEED, reps=1)
        id_to_d2 = dict(zip(value["root_ids"], value["d2_means"], strict=True))
        union_best = max(id_to_d2.values())
        choices = {"equity": [], "late_score_replacement": []}
        elapsed = {"equity": [], "late_score_replacement": []}
        work = {"equity": [], "late_score_replacement": []}
        for rep in range(16):
            seed = SEED ^ (int(item["cluster"]) << 12) ^ rep
            for pool in choices:
                agent = SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                                    candidate_pool=pool, exact_endgame=True,
                                    total_decision_deadline_ms=2000,
                                    search_decision_deadline_reserve_ms=20)
                start = time.perf_counter()
                chosen = agent.choose(view)
                elapsed[pool].append((time.perf_counter() - start) * 1000.0)
                choices[pool].append(move_id(chosen))
                work[pool].append(int(agent.last_stats.simulations if agent.last_stats else 0))
        control_regret = statistics.fmean(union_best - id_to_d2[root] for root in choices["equity"])
        candidate_regret = statistics.fmean(union_best - id_to_d2[root] for root in choices["late_score_replacement"])
        rec = {"cluster": int(item["cluster"]), "outcome": item["outcome"], "bag_count": int(item["row"]["bag_count_before"]),
               "equity_root_ids": [move_id(x) for x in py_eq], "candidate_root_ids": [move_id(x) for x in py_new],
               "d2_reference_by_root": id_to_d2, "union_best_d2": union_best,
               "control_choices": choices["equity"], "candidate_choices": choices["late_score_replacement"],
               "control_regret": control_regret, "candidate_regret": candidate_regret,
               "control_ms": elapsed["equity"], "candidate_ms": elapsed["late_score_replacement"],
               "control_completed_trials": work["equity"], "candidate_completed_trials": work["late_score_replacement"],
               "changed_choice_rate": sum(a != b for a, b in zip(choices["equity"], choices["late_score_replacement"], strict=True)) / 16}
        rows.append(rec)
        print(f"view={vi+1}/{len(items)} {item['outcome']} cluster={item['cluster']} "
              f"regret_delta={control_regret-candidate_regret:+.3f} changed={rec['changed_choice_rate']:.2f}", flush=True)
    delta, ci = bootstrap(rows)
    native = Path(__import__("scrabble_native").__file__).resolve()
    output = {"experiment": "M1288", "status": "COMPLETE_FIXED_WORK_DEVELOPMENT_SCREEN",
              "source_sha256": sha(SOURCE), "m1286_sha256": sha(M1286), "m1287_sha256": sha(M1287),
              "runner_sha256": sha(Path(__file__)), "native_binary_path": str(native), "native_binary_sha256": sha(native),
              "selected_clusters": [int(x["cluster"]) for x in selected], "seed_namespace": SEED,
              "worlds_per_root": 32, "choices_per_arm_per_view": 16, "trials_per_choice": 4,
              "workers": 4, "control_minus_candidate_mean_regret": delta,
              "stratified_cluster_bootstrap_ci95": ci, "pass": delta >= .5 and ci[0] > 0,
              "mean_changed_choice_rate": statistics.fmean(r["changed_choice_rate"] for r in rows),
              "mean_control_ms": statistics.fmean(x for r in rows for x in r["control_ms"]),
              "mean_candidate_ms": statistics.fmean(x for r in rows for x in r["candidate_ms"]),
              "rows": rows,
              "limitations": ["M1284 outcomes and positions are development evidence only.",
                              "D2 legacy is a policy-dependent proxy, not terminal truth.",
                              "This screen permits only a fresh-seed serious-opponent panel proposal."]}
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(output, f, indent=2, allow_nan=False); f.write("\n")
    print(json.dumps({k: output[k] for k in ("control_minus_candidate_mean_regret", "stratified_cluster_bootstrap_ci95",
                                               "pass", "mean_changed_choice_rate", "mean_control_ms", "mean_candidate_ms")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
