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

import M1127_static_exchange_opportunity_diagnostic as codec
import m1280_external_view_root_error_diagnostic as m1280
import m1282_depth1_sampling_bias_decomposition as m1282
from scrabble_engine.agents import diagnostic_shared_trial_racks
from scrabble_engine.evaluate import equity, leave_value, remaining_letters, tie_key
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value, native_max_play_score_batch
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
OUTPUT = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
SEED = 128609041
WORLDS = 32
REPS = 64
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def root_key(move) -> str:
    if isinstance(move, dict):
        kind = move["kind"]
        placements = move.get("placements", [])
        parts = [(int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"])) for p in placements]
    else:
        kind = move.kind
        parts = [(p.row, p.col, p.letter, p.is_blank) for p in move.placements]
    return json.dumps([kind, sorted(parts)], separators=(",", ":"))


def load_games() -> tuple[list[dict], dict[int, str]]:
    records = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    games: dict[int, list[dict]] = defaultdict(list)
    for row in records:
        games[int(row["game_index"])].append(row)
    outcomes: dict[int, str] = {}
    for game, rows in games.items():
        last = max(rows, key=lambda row: int(row["turn_index"]))
        score = list(map(int, last["scores_after"]))
        seat = int(last["search_seat"])
        delta = score[seat] - score[1 - seat]
        outcomes[game] = "win" if delta > 0 else "loss" if delta < 0 else "draw"
    return records, outcomes


def select_rows() -> tuple[list[dict], list[dict]]:
    records, outcomes = load_games()
    games: dict[int, list[dict]] = defaultdict(list)
    by_seed: dict[int, list[int]] = defaultdict(list)
    for row in records:
        game = int(row["game_index"])
        games[game].append(row)
        by_seed[int(row["seed"])].append(game)
    phase_def = (("early", 65, lambda b: b >= 45),
                 ("middle", 32, lambda b: 20 <= b < 45),
                 ("late", 13, lambda b: 7 <= b <= 19))
    first_game: dict[int, int] = {seed: min(set(game_ids)) for seed, game_ids in by_seed.items()}
    cells: dict[tuple[str, str], list[tuple[int, dict]]] = defaultdict(list)
    for seed, game in first_game.items():
        label = outcomes[game]
        if label not in ("win", "loss"):
            continue
        rows = [r for r in games[game] if r.get("agent_id") == "search" and r.get("move_kind") == "play"]
        for phase, target, predicate in phase_def:
            phase_rows = [r for r in rows if predicate(int(r["bag_count_before"]))]
            if phase_rows:
                chosen = min(phase_rows, key=lambda r: (
                    abs(int(r["bag_count_before"]) - target), int(r["turn_index"])
                ))
                cells[(phase, label)].append((seed, chosen))
    selected: list[dict] = []
    smoke_candidates: list[dict] = []
    used_clusters: set[int] = set()
    for phase, _, _ in phase_def:
        for label in ("win", "loss"):
            candidates = sorted((pair for pair in cells[(phase, label)] if pair[0] not in used_clusters), key=lambda pair: hashlib.sha256(
                f"M1286:{phase}:{label}:{pair[0]}".encode()
            ).digest())
            if len(candidates) < 2:
                raise RuntimeError(f"M1286 needs two {label} clusters in {phase}; found {len(candidates)}")
            for seed, row in candidates[:2]:
                selected.append({"phase": phase, "outcome": label, "cluster": int(seed), "row": row})
                used_clusters.add(int(seed))
            smoke_candidates.extend(row for _, row in candidates[2:])
    selected_ids = {item["cluster"] for item in selected}
    smoke_candidates = [row for row in smoke_candidates if int(row["seed"]) not in selected_ids]
    if not smoke_candidates:
        raise RuntimeError("M1286 requires an unselected cluster for the excluded smoke")
    smoke = min(smoke_candidates, key=lambda row: hashlib.sha256(
        f"M1286-smoke:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode()
    ).digest())
    if len(selected) != 12 or len(selected_ids) != 12:
        raise RuntimeError("M1286 cohort must contain exactly 12 distinct clusters")
    if any(sum(item["phase"] == phase and item["outcome"] == label for item in selected) != 2
           for phase, _, _ in phase_def for label in ("win", "loss")):
        raise RuntimeError("M1286 cohort outcome/phase balance mismatch")
    return selected, [smoke]


def values_for_position(item: dict, lexicon, namespace: int, reps: int) -> dict:
    raw = item["row"]
    view = codec.parse_view(raw["public_view_before"], lexicon)
    legal = generate_plays(view.board, view.rack, view.lexicon)
    equity_roots = m1280._rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    score_roots = sorted(legal, key=lambda move: (
        move.score, equity(view.board, view.rack, move, lexicon_name=view.lexicon.name), tie_key(move)
    ), reverse=True)[:6]
    actual_id = root_key(raw["move_before"])
    legal_by_id = {root_key(move): move for move in legal}
    if actual_id not in legal_by_id:
        raise RuntimeError(f"M1286 recorded legal action absent from generated plays: {item['cluster']}")
    roots, seen = [], set()
    for move in [*equity_roots, *score_roots, legal_by_id[actual_id]]:
        key = root_key(move)
        if key not in seen:
            roots.append(move)
            seen.add(key)
    ids = [root_key(move) for move in roots]
    eq_ids = [root_key(move) for move in equity_roots]
    cluster, bag = int(item["cluster"]), int(raw["bag_count_before"])
    base_seed = (int(namespace) << 32) | (cluster << 16) | (bag << 8)
    racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, WORLDS, base_seed)
    d1, d2 = [], []
    for move in roots:
        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        leave = leave_value(remaining_letters(view.rack, move.placements), lexicon_name=view.lexicon.name)
        replies = native_max_play_score_batch(after, racks, view.lexicon)
        d1.append([float(move.score) + float(leave) - float(reply.max_score) for reply in replies])
        d2.append([float(native_diagnostic_depth2_trial_value(
            view, move, rack, seed=base_seed ^ 0x5A5A0000 ^ j, transition="legacy"
        )) for j, rack in enumerate(racks)])
    d1_mean = [statistics.fmean(v) for v in d1]
    d2_mean = [statistics.fmean(v) for v in d2]
    index = {key: i for i, key in enumerate(ids)}
    eq_idx = [index[key] for key in eq_ids]
    actual_idx = index[actual_id]
    full_best = max(range(len(roots)), key=lambda i: (d2_mean[i], -i))
    d1_best = max(eq_idx, key=lambda i: (d1_mean[i], -i))
    d2_eq_best = max(eq_idx, key=lambda i: (d2_mean[i], -i))
    pair_gaps1 = [d1_mean[a] - d1_mean[b] for x, a in enumerate(eq_idx) for b in eq_idx[x + 1:]]
    pair_gaps2 = [d2_mean[a] - d2_mean[b] for x, a in enumerate(eq_idx) for b in eq_idx[x + 1:]]
    corr = statistics.correlation(pair_gaps1, pair_gaps2) if statistics.pstdev(pair_gaps1) and statistics.pstdev(pair_gaps2) else 0.0
    rng = random.Random(base_seed ^ 0x1286)
    sampling_regrets, schedules = [], []
    for _ in range(reps):
        indices = rng.sample(range(WORLDS), 4)
        estimates = [statistics.fmean(d1[i][j] for j in indices) for i in eq_idx]
        chosen = eq_idx[max(range(len(eq_idx)), key=lambda x: (estimates[x], -x))]
        full_d1_best = max(eq_idx, key=lambda i: (d1_mean[i], -i))
        sampling_regrets.append(d1_mean[full_d1_best] - d1_mean[chosen])
        schedules.append(indices)
    return {
        "cluster": cluster, "phase": item["phase"], "outcome": item["outcome"],
        "game_index": int(raw["game_index"]), "turn_index": int(raw["turn_index"]),
        "bag_count": bag, "actual_root_id": actual_id, "root_ids": ids,
        "equity_root_ids": eq_ids, "actual_root_index": actual_idx,
        "d1_values_by_world": d1, "d2_values_by_world": d2,
        "d1_means": d1_mean, "d2_means": d2_mean,
        "d1_best_equity_index": d1_best, "d2_best_equity_index": d2_eq_best,
        "d2_best_union_index": full_best,
        "actual_root_in_equity6": actual_id in set(eq_ids),
        "actual_d2_reference_regret": d2_mean[full_best] - d2_mean[actual_idx],
        "d1_best_d2_reference_regret": d2_mean[full_best] - d2_mean[d1_best],
        "depth2_omission_delta": d2_mean[full_best] - d2_mean[d2_eq_best],
        "depth1_depth2_gap_correlation": corr,
        "four_trial_sampling_regret": statistics.fmean(sampling_regrets),
        "four_trial_world_schedules": schedules,
    }


def stratified_bootstrap(rows: list[dict], metric: str, seed: int) -> tuple[float, list[float]]:
    rng = random.Random(seed)
    phases = ("early", "middle", "late")
    difference = statistics.fmean(
        statistics.fmean(float(r[metric]) for r in rows if r["phase"] == phase and r["outcome"] == "loss")
        - statistics.fmean(float(r[metric]) for r in rows if r["phase"] == phase and r["outcome"] == "win")
        for phase in phases
    )
    boot = []
    for _ in range(BOOTSTRAPS):
        phase_diffs = []
        for phase in phases:
            losses = [r for r in rows if r["phase"] == phase and r["outcome"] == "loss"]
            wins = [r for r in rows if r["phase"] == phase and r["outcome"] == "win"]
            loss_sample = [losses[rng.randrange(len(losses))] for _ in losses]
            win_sample = [wins[rng.randrange(len(wins))] for _ in wins]
            phase_diffs.append(statistics.fmean(float(r[metric]) for r in loss_sample)
                               - statistics.fmean(float(r[metric]) for r in win_sample))
        boot.append(statistics.fmean(phase_diffs))
    boot.sort()
    return difference, [boot[499], boot[19_499]]


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not SOURCE.is_file():
        raise SystemExit(f"missing audited source: {SOURCE}")
    if OUTPUT.exists() and not (args.preflight or args.smoke):
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    selected, smoke = select_rows()
    if args.preflight:
        print(json.dumps({"selected": [{k: v for k, v in item.items() if k != "row"} for item in selected],
                          "smoke_cluster": smoke[0]["seed"]}, indent=2))
        return 0
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    if args.smoke:
        row = {"phase": "smoke", "outcome": "excluded", "cluster": int(smoke[0]["seed"]), "row": smoke[0]}
        result = values_for_position(row, lexicon, SEED ^ 0x7F000000, reps=2)
        print(json.dumps({"status": "EXCLUDED_SMOKE", "cluster": result["cluster"],
                          "roots": len(result["root_ids"]), "worlds": WORLDS}))
        return 0
    rows = []
    for i, item in enumerate(selected):
        result = values_for_position(item, lexicon, SEED, REPS)
        rows.append(result)
        print(f"view={i+1}/12 {item['phase']} {item['outcome']} cluster={item['cluster']} "
              f"actual-regret={result['actual_d2_reference_regret']:.3f} "
              f"d1-sample-regret={result['four_trial_sampling_regret']:.3f} "
              f"outside={result['d2_best_union_index'] not in [result['root_ids'].index(x) for x in result['equity_root_ids']]}",
              flush=True)
    metric_names = ("actual_d2_reference_regret", "d1_best_d2_reference_regret",
                    "depth2_omission_delta", "four_trial_sampling_regret")
    differences = {name: stratified_bootstrap(rows, name, 128609042) for name in metric_names}
    output = {
        "experiment": "M1286", "status": "COMPLETE_OUTCOME_STRATIFIED_DEVELOPMENT_DIAGNOSTIC",
        "source_sha256": sha(SOURCE), "runner_sha256": sha(Path(__file__)),
        "native_binary_path": str(Path(__import__("scrabble_native").__file__).resolve()),
        "native_binary_sha256": sha(Path(__import__("scrabble_native").__file__).resolve()),
        "selected_clusters": [int(item["cluster"]) for item in selected],
        "seed_namespace": SEED, "worlds_per_root": WORLDS,
        "repetitions_per_view": REPS, "bootstrap_resamples": BOOTSTRAPS,
        "loss_minus_win_stratified_by_phase": {
            name: {"mean": value, "ci95": ci} for name, (value, ci) in differences.items()
        },
        "rows": rows,
        "limitations": [
            "Only public decision views and a post-audit game outcome label entered the analysis; hidden racks and draws were excluded.",
            "The depth-two legacy value is a shallow policy proxy, not terminal truth or a counterfactual game outcome.",
            "Six clusters per outcome provide descriptive discovery evidence only; no causal or strength claim is supported.",
            "The source positions are exposed M1284 games and cannot serve as fresh confirmation.",
        ],
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"loss_minus_win_stratified_by_phase": output["loss_minus_win_stratified_by_phase"],
                      "selected_clusters": output["selected_clusters"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
