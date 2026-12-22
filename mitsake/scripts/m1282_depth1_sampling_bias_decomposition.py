from __future__ import annotations

import hashlib
import json
import math
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as codec
import m1280_external_view_root_error_diagnostic as prior
from scrabble_engine.agents import SearchAgent, diagnostic_shared_trial_racks
from scrabble_engine.evaluate import equity, leave_value, remaining_letters, tie_key
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import (
    _ensure_trie, native_diagnostic_depth2_trial_value, native_max_play_score_batch,
)
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_panel_raw_turns.jsonl"
PREREG = EXP / "M1282_depth1_sampling_bias_preregistration.md"
OUTPUT = EXP / "M1282_depth1_sampling_bias_decomposition.json"
SEED = 128209041
BOOT_SEED = 128209042
WORLDS = 32
REPS = 16
BOOTSTRAPS = 20_000
WORKERS = 4


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def select_rows() -> tuple[list[dict], list[int]]:
    records = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    excluded = set(prior.select_rows()[1])
    phase_rows = {"early": {}, "middle": {}, "late": {}}
    for row in records:
        if row.get("agent_id") != "search" or row.get("event_type") != "completed_decision" or row.get("move_kind") != "play":
            continue
        bag = int(row["bag_count_before"])
        phase = "early" if bag >= 45 else "middle" if 20 <= bag <= 44 else "late" if 7 <= bag <= 19 else None
        if phase and int(row["seed"]) not in excluded:
            phase_rows[phase].setdefault(int(row["seed"]), []).append(row)
    chosen, used = [], set()
    target = {"early": 65, "middle": 32, "late": 13}
    for phase in ("early", "middle", "late"):
        clusters = sorted(phase_rows[phase], key=lambda c: hashlib.sha256(f"M1282:{c}".encode()).digest())
        available = [c for c in clusters if c not in used]
        if len(available) < 4:
            raise RuntimeError(f"M1282 needs four unused {phase} clusters")
        for cluster in available[:4]:
            used.add(cluster)
            chosen.append(min(phase_rows[phase][cluster], key=lambda row: (
                abs(int(row["bag_count_before"]) - target[phase]),
                int(row["game_index"]), int(row["turn_index"]))))
    return chosen, sorted(used)


def root_key(move) -> str:
    return json.dumps([move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)], separators=(",", ":"))


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    ordered = sorted(values)
    draws = sorted(statistics.fmean(ordered[rng.randrange(len(ordered))] for _ in ordered)
                   for _ in range(BOOTSTRAPS))
    return [draws[int(.025 * (BOOTSTRAPS - 1))], draws[int(.975 * (BOOTSTRAPS - 1))]]


def one_position(raw: dict, lexicon, namespace: int, worlds: int, reps: int) -> dict:
    view = codec.parse_view(raw["public_view_before"], lexicon)
    legal = generate_plays(view.board, view.rack, view.lexicon)
    equity_roots = prior._rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    score_roots = sorted(legal, key=lambda move: (
        move.score, equity(view.board, view.rack, move, lexicon_name=view.lexicon.name), tie_key(move)), reverse=True)[:6]
    roots, seen = [], set()
    for move in [*equity_roots, *score_roots]:
        key = root_key(move)
        if key not in seen:
            seen.add(key)
            roots.append(move)
    eq_keys = [root_key(move) for move in equity_roots]
    ids = [root_key(move) for move in roots]
    cluster, bag = int(raw["seed"]), int(raw["bag_count_before"])
    world_seed = (int(namespace) << 32) | (cluster << 16) | (bag << 8)
    racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, worlds, world_seed)
    d1 = []
    for move in roots:
        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        leave = leave_value(remaining_letters(view.rack, move.placements), lexicon_name=view.lexicon.name)
        replies = native_max_play_score_batch(after, racks, view.lexicon)
        d1.append([float(move.score) + float(leave) - float(reply.max_score) for reply in replies])
    d2 = [[float(native_diagnostic_depth2_trial_value(
        view, move, rack, seed=world_seed ^ 0x5A5A0000 ^ i, transition="legacy"))
        for i, rack in enumerate(racks)] for move in roots]
    d1_means = [statistics.fmean(values) for values in d1]
    d2_means = [statistics.fmean(values) for values in d2]
    eq_indices = list(range(6))
    d1_best = max(eq_indices, key=lambda i: (d1_means[i], -i))
    d2_best_eq = max(eq_indices, key=lambda i: (d2_means[i], -i))
    d2_best_union = max(range(len(roots)), key=lambda i: (d2_means[i], -i))

    rng = random.Random(world_seed ^ 0x1282)
    sample_regret_d1, sample_regret_d2 = [], []
    for _ in range(reps):
        sampled_means = [statistics.fmean(d1[i][j] for j in rng.sample(range(worlds), 4)) for i in eq_indices]
        selected = max(eq_indices, key=lambda i: (sampled_means[i], -i))
        sample_regret_d1.append(d1_means[d1_best] - d1_means[selected])
        sample_regret_d2.append(d2_means[d2_best_eq] - d2_means[selected])

    actual = {"raw": [], "guarded": []}
    elapsed = {"raw": [], "guarded": []}
    for variant, reject in (("raw", False), ("guarded", True)):
        for rep in range(reps):
            agent = SearchAgent(
                seed=world_seed ^ (rep << 8) ^ (0xA11 if reject else 0xB22),
                candidates=6, trials=4, rollout_depth=1,
                exact_endgame=True, exact_endgame_tile_threshold=6,
                total_decision_deadline_ms=2000.0,
                search_decision_deadline_reserve_ms=20.0,
                candidate_pool="equity", reject_score_sacrifice_override=reject,
            )
            started = time.perf_counter()
            move = agent.choose(view)
            ms = (time.perf_counter() - started) * 1000.0
            if ms > 2050.0:
                raise RuntimeError(f"M1282 call exceeded 2050ms: {ms:.3f}")
            actual[variant].append(root_key(move))
            elapsed[variant].append(ms)

    counts = {variant: {key: values.count(key) for key in sorted(set(values))}
              for variant, values in actual.items()}
    modal = {variant: max(count.items(), key=lambda pair: (pair[1], pair[0]))[0]
             for variant, count in counts.items()}
    raw_modal = ids.index(modal["raw"]) if modal["raw"] in ids else None
    guard_modal = ids.index(modal["guarded"]) if modal["guarded"] in ids else None
    pair_gaps_d1, pair_gaps_d2 = [], []
    for a in range(6):
        for b in range(a + 1, 6):
            pair_gaps_d1.append(d1_means[a] - d1_means[b])
            pair_gaps_d2.append(d2_means[a] - d2_means[b])
    gap_corr = statistics.correlation(pair_gaps_d1, pair_gaps_d2) if statistics.pstdev(pair_gaps_d1) and statistics.pstdev(pair_gaps_d2) else 0.0
    return {
        "cluster": cluster, "phase": "early" if bag >= 45 else "middle" if bag >= 20 else "late",
        "bag_count": bag, "root_ids": ids, "equity_root_ids": eq_keys,
        "depth1_values_by_world": d1, "depth2_values_by_world": d2,
        "depth1_means": d1_means, "depth2_means": d2_means,
        "depth1_best_index": d1_best, "depth2_best_equity_index": d2_best_eq,
        "depth2_best_union_index": d2_best_union,
        "depth2_omission_delta": d2_means[d2_best_union] - d2_means[d2_best_eq],
        "depth1_best_depth2_regret": d2_means[d2_best_union] - d2_means[d1_best],
        "four_trial_sampling_regret_d1": statistics.fmean(sample_regret_d1),
        "four_trial_sampling_regret_d2": statistics.fmean(sample_regret_d2),
        "actual_root_counts": counts, "actual_modal_roots": modal,
        "raw_modal_depth1_regret": None if raw_modal is None else d1_means[d1_best] - d1_means[raw_modal],
        "guarded_modal_depth1_regret": None if guard_modal is None else d1_means[d1_best] - d1_means[guard_modal],
        "override_modal_changed": modal["raw"] != modal["guarded"],
        "mean_elapsed_ms": {variant: statistics.fmean(values) for variant, values in elapsed.items()},
        "max_elapsed_ms": {variant: max(values) for variant, values in elapsed.items()},
        "depth1_depth2_action_gap_correlation": gap_corr,
    }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file() or not SOURCE.is_file():
        raise SystemExit("M1282 preregistration or source is missing")
    if OUTPUT.exists() and not args.smoke:
        raise SystemExit("M1282 full run is one-shot; refusing overwrite")
    chosen, clusters = select_rows()
    if len(chosen) != 12 or len(clusters) != 12:
        raise RuntimeError("M1282 cluster selection mismatch")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(WORKERS)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    if args.smoke:
        rows = [one_position(chosen[0], lexicon, SEED ^ 0x7F000000, worlds=4, reps=1)]
        print(json.dumps({"status": "EXCLUDED_SMOKE", "cluster": rows[0]["cluster"],
                          "roots": len(rows[0]["root_ids"]), "worlds": 4,
                          "values": len(rows[0]["depth1_values_by_world"][0])}, indent=2))
        return 0
    rows = []
    for i, raw in enumerate(chosen):
        row = one_position(raw, lexicon, SEED, WORLDS, REPS)
        rows.append(row)
        print(f"view={i+1}/12 cluster={row['cluster']} phase={row['phase']} "
              f"sample-regret={row['four_trial_sampling_regret_d1']:.3f} "
              f"proxy-regret={row['depth1_best_depth2_regret']:.3f} "
              f"guard-modal-changed={row['override_modal_changed']}", flush=True)
    output = {
        "experiment": "M1282", "status": "COMPLETE_OUTCOME_BLIND_DIAGNOSTIC",
        "source_sha256": sha(SOURCE), "runner_sha256": sha(Path(__file__)),
        "selected_clusters": clusters, "seed_namespace": SEED,
        "worlds_per_root": WORLDS, "repetitions_per_override": REPS,
        "mean_four_trial_sampling_regret_d1": statistics.fmean(r["four_trial_sampling_regret_d1"] for r in rows),
        "mean_four_trial_sampling_regret_d1_ci": bootstrap([r["four_trial_sampling_regret_d1"] for r in rows], BOOT_SEED),
        "mean_depth1_best_depth2_regret": statistics.fmean(r["depth1_best_depth2_regret"] for r in rows),
        "mean_depth1_best_depth2_regret_ci": bootstrap([r["depth1_best_depth2_regret"] for r in rows], BOOT_SEED ^ 1),
        "mean_depth2_omission_delta": statistics.fmean(r["depth2_omission_delta"] for r in rows),
        "depth2_best_outside_equity6": sum(r["depth2_best_union_index"] >= 6 for r in rows),
        "mean_action_gap_correlation": statistics.fmean(r["depth1_depth2_action_gap_correlation"] for r in rows),
        "override_modal_changes": sum(bool(r["override_modal_changed"]) for r in rows),
        "mean_raw_elapsed_ms": statistics.fmean(r["mean_elapsed_ms"]["raw"] for r in rows),
        "mean_guarded_elapsed_ms": statistics.fmean(r["mean_elapsed_ms"]["guarded"] for r in rows),
        "max_call_elapsed_ms": max(max(r["max_elapsed_ms"].values()) for r in rows),
        "outcomes_read": False, "limitations": [
            "Depth2 legacy remains a policy-dependent diagnostic proxy, not terminal truth.",
            "Twelve public source clusters support mechanism decomposition, not strength inference.",
            "Four-world subset emulation uses common development world pool and is not an exact reproduction of the native RNG stream.",
        ], "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: output[k] for k in (
        "mean_four_trial_sampling_regret_d1", "mean_four_trial_sampling_regret_d1_ci",
        "mean_depth1_best_depth2_regret", "mean_depth1_best_depth2_regret_ci",
        "depth2_best_outside_equity6", "mean_action_gap_correlation", "override_modal_changes",
        "mean_raw_elapsed_ms", "mean_guarded_elapsed_ms", "max_call_elapsed_ms")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
