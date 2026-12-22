from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1286_audited_game_loss_decision_diagnostic as prior
from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
M1286 = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
M1287 = EXP / "M1287_late_root_omission_replication.json"
PREREG = EXP / "M1289_late_root_replacement_unstratified_preregistration.md"
OUTPUT = EXP / "M1289_late_root_replacement_unstratified.json"
SEED = 128909041
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mid(move) -> str:
    return prior.root_key(move)


def selected_rows() -> list[dict]:
    records, _ = prior.load_games()
    by_seed: dict[int, set[int]] = defaultdict(set)
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in records:
        by_seed[int(row["seed"])].add(int(row["game_index"]))
        by_game[int(row["game_index"])].append(row)
    excluded = set(map(int, json.loads(M1286.read_text(encoding="utf-8-sig"))["selected_clusters"]))
    excluded |= set(map(int, json.loads(M1287.read_text(encoding="utf-8-sig"))["selected_clusters"]))
    selected = []
    for cluster, games in by_seed.items():
        if cluster in excluded:
            continue
        game = min(games)
        plays = [r for r in by_game[game] if r.get("agent_id") == "search" and
                 r.get("move_kind") == "play" and 7 <= int(r["bag_count_before"]) <= 19]
        if not plays:
            continue
        row = min(plays, key=lambda r: (abs(int(r["bag_count_before"]) - 13), int(r["turn_index"])))
        selected.append({"phase": "late", "outcome": "unstratified", "cluster": cluster, "row": row})
    selected.sort(key=lambda x: hashlib.sha256(f"M1289:{x['cluster']}".encode()).digest())
    if len(selected) != 12 or len({x["cluster"] for x in selected}) != 12:
        raise RuntimeError(f"M1289 requires its preflight cohort of 12; found {len(selected)}")
    if {x["cluster"] for x in selected} & excluded:
        raise RuntimeError("M1289 cluster overlap")
    return selected


def bootstrap(rows: list[dict]) -> tuple[float, list[float]]:
    differences = [float(r["control_regret"]) - float(r["candidate_regret"]) for r in rows]
    rng = random.Random(128909042)
    values = sorted(statistics.fmean(differences[rng.randrange(len(differences))] for _ in differences)
                    for _ in range(BOOTSTRAPS))
    return statistics.fmean(differences), [values[499], values[19_499]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if OUTPUT.exists() and not args.preflight:
        raise SystemExit(f"refusing overwrite: {OUTPUT}")
    selected = selected_rows()
    if args.preflight:
        print(json.dumps([{"cluster": int(x["cluster"]), "game": int(x["row"]["game_index"]),
                           "turn": int(x["row"]["turn_index"]),
                           "bag_count": int(x["row"]["bag_count_before"])} for x in selected], indent=2))
        return 0
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = prior.get_cached_lexicon(str(prior.default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for vi, item in enumerate(selected):
        row = item["row"]
        view = prior.codec.parse_view(row["public_view_before"], lexicon)
        equity_roots = _rank_search_candidates(
            prior.generate_plays(view.board, view.rack, view.lexicon), view, candidates=6, candidate_pool="equity")
        candidate_roots = _rank_search_candidates(
            prior.generate_plays(view.board, view.rack, view.lexicon), view, candidates=6,
            candidate_pool="late_score_replacement")
        rust_roots = native_rank_search_candidates(view, candidates=6, candidate_pool="late_score_replacement")
        if [mid(x) for x in candidate_roots] != [mid(x) for x in rust_roots]:
            raise RuntimeError(f"Python/Rust root parity failure on cluster {item['cluster']}")
        value = prior.values_for_position(item, lexicon, SEED, reps=1)
        d2 = dict(zip(value["root_ids"], value["d2_means"], strict=True))
        union_best = max(d2.values())
        roots = {"equity": [mid(x) for x in equity_roots],
                 "late_score_replacement": [mid(x) for x in candidate_roots]}
        choices = {pool: [] for pool in roots}
        times = {pool: [] for pool in roots}
        work = {pool: [] for pool in roots}
        for rep in range(16):
            seed = SEED ^ (int(item["cluster"]) << 12) ^ rep
            for pool in roots:
                agent = SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                                    candidate_pool=pool, exact_endgame=True,
                                    total_decision_deadline_ms=2000,
                                    search_decision_deadline_reserve_ms=20)
                start = time.perf_counter()
                chosen = agent.choose(view)
                times[pool].append((time.perf_counter() - start) * 1000)
                choices[pool].append(mid(chosen))
                work[pool].append(int(agent.last_stats.simulations if agent.last_stats else 0))
        if any(w != 24 for pool in work.values() for w in pool):
            raise RuntimeError(f"M1289 invalid: incomplete 6x4 work at cluster {item['cluster']}")
        if any(choice not in d2 for pool in choices.values() for choice in pool):
            raise RuntimeError(f"M1289 selected action missing from independent D2 root union at {item['cluster']}")
        control_regret = statistics.fmean(union_best - d2[action] for action in choices["equity"])
        candidate_regret = statistics.fmean(union_best - d2[action] for action in choices["late_score_replacement"])
        record = {"cluster": int(item["cluster"]), "game_index": int(row["game_index"]),
                  "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
                  "equity_root_ids": roots["equity"], "candidate_root_ids": roots["late_score_replacement"],
                  "d2_reference_by_root": d2, "union_best_d2": union_best,
                  "control_choices": choices["equity"], "candidate_choices": choices["late_score_replacement"],
                  "control_regret": control_regret, "candidate_regret": candidate_regret,
                  "control_ms": times["equity"], "candidate_ms": times["late_score_replacement"],
                  "control_completed_trials": work["equity"], "candidate_completed_trials": work["late_score_replacement"],
                  "changed_choice_rate": sum(a != b for a, b in zip(choices["equity"],
                                                                          choices["late_score_replacement"],
                                                                          strict=True)) / 16}
        rows.append(record)
        print(f"view={vi+1}/12 cluster={item['cluster']} regret_delta={control_regret-candidate_regret:+.3f} "
              f"changes={record['changed_choice_rate']:.2f}", flush=True)
    effect, ci = bootstrap(rows)
    native = Path(__import__("scrabble_native").__file__).resolve()
    output = {"experiment": "M1289", "status": "COMPLETE_UNSTRATIFIED_DEVELOPMENT_SCREEN",
              "source_sha256": sha(SOURCE), "m1286_sha256": sha(M1286), "m1287_sha256": sha(M1287),
              "preregistration_sha256": sha(PREREG), "runner_sha256": sha(Path(__file__)),
              "native_binary_path": str(native), "native_binary_sha256": sha(native),
              "selected_clusters": [int(x["cluster"]) for x in selected], "seed_namespace": SEED,
              "worlds_per_root": 32, "choices_per_arm_per_view": 16, "trials_per_choice": 4, "workers": 4,
              "control_minus_candidate_mean_regret": effect, "cluster_bootstrap_ci95": ci,
              "pass": effect >= 0.5 and ci[0] > 0,
              "mean_changed_choice_rate": statistics.fmean(x["changed_choice_rate"] for x in rows),
              "mean_control_ms": statistics.fmean(v for x in rows for v in x["control_ms"]),
              "mean_candidate_ms": statistics.fmean(v for x in rows for v in x["candidate_ms"]),
              "rows": rows,
              "limitations": ["M1284 public positions are development data; outcome labels were not used.",
                              "D2 legacy is a policy-dependent diagnostic proxy, not terminal truth.",
                              "A pass permits only a fresh-seed serious-opponent panel proposal."]}
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(output, f, indent=2, allow_nan=False); f.write("\n")
    print(json.dumps({k: output[k] for k in ("control_minus_candidate_mean_regret", "cluster_bootstrap_ci95", "pass",
                                              "mean_changed_choice_rate", "mean_control_ms", "mean_candidate_ms")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
