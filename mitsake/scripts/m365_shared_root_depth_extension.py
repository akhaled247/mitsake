"""M-365 development-only deeper shared-root PEG comparison."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scrabble_native
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.native_bridge import _ensure_trie, _normalize_rng_state, pack_board_cells
from scripts.m310_candidate_audit import _actual_key, _board, _placements_key, _public_unseen, _rack
from scripts.m360_pooled_empty_bag_exact_oracle_audit import _sha
from scripts.m363_independent_endgame_salvage import _exact_with_timeout, _native_key

BOOTSTRAP_SEED = 3650001
EXPECTED_HASHES = {
    "m360": "4ac3f2da0e9f27a18ffd93bc1167c8fac90d005a80f6ea3ee96fa0aa8c86e265",
    "m364": "c662863b951c25f142ffbc37ca0de04f15029423dc1078277db43d8305b1f3bc",
    "M352": "4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f",
    "M357": "007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a",
}


def _key(move: Move) -> tuple[str, tuple[tuple[int, int, str, bool], ...]]:
    return move.direction, _placements_key(move)


def _json_key(move: Move | None):
    return [move.direction, [list(p) for p in _placements_key(move)]] if move else None


def _bootstrap(groups, reps=10000):
    names = sorted(groups)
    if len(names) < 2:
        return None
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    for _ in range(reps):
        picked = [rng.choice(names) for _ in names]
        means.append(statistics.mean(v for name in picked for v in groups[name]))
    means.sort()
    return [means[int(.025 * reps)], means[min(reps - 1, int(.975 * reps))]]


def run(source_path, m364_path, traces, output_path, lexicon_path, wall_cap):
    hashes = {"m360": _sha(source_path), "m364": _sha(m364_path),
              "M352": _sha(traces["M352"]), "M357": _sha(traces["M357"])}
    if hashes != EXPECTED_HASHES:
        raise ValueError("M-365 frozen input hash mismatch")
    source = json.loads(source_path.read_text(encoding="utf-8"))
    reference = json.loads(m364_path.read_text(encoding="utf-8"))
    if not source.get("complete") or not reference.get("complete"):
        raise ValueError("M-360 and M-364 inputs must be complete")
    if len(source["position_rows"]) != 12 or len(reference["positions"]) != 12:
        raise ValueError("M-365 requires all 12 development positions")

    trace_rows = {}
    for cohort, path in traces.items():
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("agent_id") == "search" and "acting_rack_before" in row:
                    trace_rows[(cohort, int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))] = row
    old_by_key = {(x["cohort"], tuple(x["key"])): x for x in reference["positions"]}
    lexicon = get_cached_lexicon(lexicon_path)
    _ensure_trie(lexicon)
    results, exact_calls = [], 0
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="m365_exact_") as tmp:
        temp_dir = Path(tmp)
        for i, oracle in enumerate(source["position_rows"], 1):
            if time.perf_counter() - started >= wall_cap:
                raise TimeoutError("M-365 two-hour analysis cap reached")
            cohort = str(oracle["cohort"])
            key = (int(oracle["seed"]), int(oracle["game_index"]), int(oracle["turn_index"]))
            old = old_by_key[(cohort, key)]
            trace = trace_rows[(cohort, *key)]
            rack = _rack(trace["acting_rack_before"])
            opponent_size = int(trace["rack_sizes_before"][1 - int(trace["player"])])
            unseen = _public_unseen(trace["board_before"], rack)
            if sum(unseen.values()) != opponent_size:
                raise ValueError(f"unseen multiset mismatch: {cohort} {key}")
            game = game_from_public_view(PublicView(
                board=_board(trace["board_before"]), rack=rack, unseen=unseen,
                opponent_rack_size=opponent_size, bag_count=0,
                scores=tuple(trace["scores_before"]), player=int(trace["player"]),
                lexicon=lexicon, endgame_mode="wespa_double",
                consecutive_zeros=int(trace.get("consecutive_zeros_before", 0)),
            ))
            legal = generate_plays(game.board, rack, lexicon)
            observed = next((m for m in legal if _placements_key(m) == _actual_key(trace)), None)
            if observed is None or observed.score != int(trace["move_score"]):
                raise ValueError(f"observed move mismatch: {cohort} {key}")
            ranked = sorted(legal, key=lambda m: (-m.score, tie_key(m)))
            candidate_map = {_key(m): m for m in ranked[:8]}
            candidate_map.setdefault(_key(observed), observed)
            moves = list(candidate_map.values())
            native_keys = [_native_key(m) for m in moves]
            native_to_move = {(bool(h), tuple(tuple(p) for p in ps)): m
                              for m, (h, ps) in zip(moves, native_keys, strict=True)}
            budget = len(moves) * 250
            t0 = time.perf_counter()
            valid, selected_raw, value, depth, nodes, elapsed = scrabble_native.evaluate_bounded_peg_endgame_root_candidates(
                game.endgame_mode, game.turn, (game.scores[0], game.scores[1]),
                game.consecutive_zeros, game.over,
                [x.token() for x in game.racks[0]], [x.token() for x in game.racks[1]],
                [x.token() for x in game.bag], pack_board_cells(game.board),
                _normalize_rng_state(game.to_dict()["rng_state"]), native_keys, budget, 6,
            )
            wall_ms = (time.perf_counter() - t0) * 1000.0
            if not all(valid):
                raise ValueError(f"invalid root candidate: {cohort} {key}")
            selected = None
            if selected_raw is not None:
                nk = (bool(selected_raw[0]), tuple(tuple(p) for p in selected_raw[1]))
                selected = native_to_move.get(nk)
                if selected is None:
                    raise ValueError("unknown shared-root selected candidate")
            previous_key = old["selected"]["shared_root"]["action_key"]
            if _json_key(selected) == previous_key:
                forced_value, exact_error, exact_seconds = old["selected"]["shared_root"]["exact_value"], None, 0.0
            elif selected is None:
                forced_value, exact_error, exact_seconds = None, "no_selected_action", 0.0
            else:
                exact, exact_error, exact_seconds = _exact_with_timeout(
                    game, selected, lexicon_path, temp_dir, f"{i}_selected"
                )
                exact_calls += int(exact_error is None)
                forced_value = int(exact["value"]) if exact else None
            root_exact = int(oracle["exact_best_score_difference"])
            if forced_value is not None and forced_value > root_exact:
                raise ValueError("forced exact value exceeds exact root")
            regret = root_exact - forced_value if forced_value is not None else None
            previous_regret = old["selected"]["shared_root"]["regret"]
            results.append({
                "cohort": cohort, "key": list(key), "budget_ms": budget,
                "depth": int(depth), "selected_action_key": _json_key(selected),
                "root_value_at_depth": int(value) if value is not None else None,
                "nodes": int(nodes), "wall_ms": wall_ms,
                "depth4_action_key": previous_key, "depth4_regret": previous_regret,
                "depth6_regret": regret,
                "regret_delta": regret - previous_regret if regret is not None else None,
                "exact_error": exact_error, "forced_exact_seconds": exact_seconds,
            })
            print(f"M-365 {i}/12 depth={depth} wall={wall_ms:.1f}/{budget}ms regret={regret}", flush=True)

    paired = [r for r in results if r["regret_delta"] is not None]
    deltas = [float(r["regret_delta"]) for r in paired]
    groups = defaultdict(list)
    for row in paired:
        groups[(row["cohort"], int(row["key"][1]))].append(float(row["regret_delta"]))
    walls = sorted(r["wall_ms"] for r in results)
    report = {
        "schema_version": 1, "experiment_id": "M-365", "complete": len(results) == 12,
        "purpose": "depth-extension development diagnostic; no independent or strength claim",
        "frozen_input_sha256": hashes,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "paired_positions": len(paired),
        "mean_depth6_minus_depth4_regret": statistics.mean(deltas) if deltas else None,
        "development_game_cluster_bootstrap_95_ci": _bootstrap(groups),
        "fraction_completed_beyond_depth4": sum(r["depth"] > 4 for r in results) / len(results),
        "depth_counts": {str(d): sum(r["depth"] == d for r in results) for d in sorted({r["depth"] for r in results})},
        "p95_wall_ms": walls[max(0, math.ceil(.95 * len(walls)) - 1)],
        "positions_over_110pct_budget": sum(r["wall_ms"] > 1.1 * r["budget_ms"] for r in results),
        "exact_forced_action_calls": exact_calls,
        "wall_seconds": time.perf_counter() - started,
        "positions": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/M-360_pooled_empty_bag_exact_oracle_audit.json")
    parser.add_argument("--m364", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/M-364_shared_root_alpha_beta.json")
    parser.add_argument("--trace352", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/traces/M-352_live_collection_replacement_20266279.jsonl")
    parser.add_argument("--trace357", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/traces/M-357_fresh_exposure_replication_20266299.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/M-365_shared_root_depth_extension.json")
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--wall-cap-seconds", type=float, default=7200)
    a = parser.parse_args()
    result = run(a.source, a.m364, {"M352": a.trace352, "M357": a.trace357},
                 a.output, a.lexicon, a.wall_cap_seconds)
    print(json.dumps({k: v for k, v in result.items() if k != "positions"}, indent=2))


if __name__ == "__main__":
    main()
