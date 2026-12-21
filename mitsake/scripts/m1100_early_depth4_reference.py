"""Matched-world 4-ply reference for frozen early M1099 public views."""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FROZEN = EXP / "M1100_positions_frozen.json"
PREREG = EXP / "M1100_early_depth4_decision_reference_preregistration.md"
FREEZE = EXP / "M1100_source_freeze.json"
PILOT = EXP / "M1100_preflight.json"
PROGRESS = EXP / "M1100_reference_progress.jsonl"
SUMMARY = EXP / "M1100_reference_summary.json"
STOP = EXP / "M1100_reference_integrity_stop.json"
SELECTION_WORLDS = 256
HELDOUT_WORLDS = 256
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 110000999

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import LETTERS


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def move_key(move) -> tuple:
    return move.placement_key()


def points(margin: float) -> float:
    return 1.0 if margin > 0.0 else 0.5 if margin == 0.0 else 0.0


def candidate_set(view, recorded_action: str) -> tuple[list, dict]:
    legal = generate_plays(view.board, view.rack, view.lexicon)
    legal_by_key = {move_key(move): move for move in legal}
    recorded = parse_macondo_play_line(view.board, recorded_action, view.lexicon)
    recorded_key = move_key(recorded)
    if recorded_key not in legal_by_key:
        raise RuntimeError(f"recorded action is not legal: {recorded_action}")
    current = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    full_ranked = _rank_search_candidates(legal, view, candidates=len(legal), candidate_pool="equity")
    equity_rank = {move_key(move): rank for rank, move in enumerate(full_ranked, 1)}
    top_score = sorted(legal, key=lambda move: (-move.score, move.placement_key()))[:2]
    own_leave = sorted(
        legal,
        key=lambda move: (
            -leave_value(remaining_letters(view.rack, move.placements), lexicon_name=view.lexicon.name),
            -move.score,
            move.placement_key(),
        ),
    )[:2]
    bingos = [move for move in legal if len(move.placements) == 7]
    top_bingo = sorted(bingos, key=lambda move: (-move.score, move.placement_key()))[:1]
    roots: dict[tuple, object] = {}
    for move in [*current, *top_score, *own_leave, *top_bingo, legal_by_key[recorded_key]]:
        roots.setdefault(move_key(move), move)
    ordered = sorted(
        roots.values(),
        key=lambda move: (equity_rank[move_key(move)], -move.score, notation(view.board, move)),
    )
    if len(ordered) > 12 or recorded_key not in {move_key(move) for move in ordered}:
        raise RuntimeError("M1100 root union violated frozen support")
    return ordered, {
        "legal_play_count": len(legal),
        "candidate_count": len(ordered),
        "recorded_action_in_champion_top6": recorded_key in {move_key(move) for move in current},
        "recorded_action_equity_rank": equity_rank[recorded_key],
        "recorded_action_index": next(i for i, move in enumerate(ordered) if move_key(move) == recorded_key),
        "equity_top6": [notation(view.board, move) for move in current],
        "score_top2": [notation(view.board, move) for move in top_score],
        "own_leave_top2": [notation(view.board, move) for move in own_leave],
        "top_bingo": [notation(view.board, move) for move in top_bingo],
    }


def make_worlds(view, seed_base: int) -> tuple[list[list[str]], list[random.Random], list[str]]:
    sampler = random.Random(seed_base)
    worlds: list[list[str]] = []
    continuation_rngs: list[random.Random] = []
    hashes = []
    for index in range(SELECTION_WORLDS + HELDOUT_WORLDS):
        rack = sample_opponent_rack(view.unseen, view.opponent_rack_size, sampler)
        tokens = [tile.token() for tile in rack]
        worlds.append(tokens)
        hashes.append(hashlib.sha256("".join(sorted(tokens)).encode("ascii")).hexdigest())
        continuation_rngs.append(random.Random(seed_base + 1_000_000 + index))
    return worlds, continuation_rngs, hashes


def percentile(values: list[float]) -> list[float]:
    ordered = sorted(values)
    return [ordered[int(.025 * len(ordered))], ordered[min(len(ordered) - 1, int(.975 * len(ordered)))]]


def _read_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("experiment_id") != "M1100" or freeze.get("status") != "FROZEN_BEFORE_WORLD_EVALUATION":
        raise RuntimeError("M1100 source freeze missing or invalid")
    for rel, expected in freeze["files"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != expected["bytes"] or sha(path) != expected["sha256"]:
            raise RuntimeError(f"frozen dependency changed: {rel}")
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    if sha(FROZEN) != freeze["positions_sha256"]:
        raise RuntimeError("M1100 frozen public position manifest changed")
    if not all(frozen.get("checks", {}).values()):
        raise RuntimeError("M1100 frozen positions did not pass checks")
    return freeze


def create_freeze() -> dict:
    if FREEZE.exists() or PROGRESS.exists() or SUMMARY.exists() or STOP.exists():
        raise RuntimeError("M1100 artifacts exist; refusing to replace the pre-evaluation freeze")
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    native_path = Path(__import__("scrabble_native").__file__).resolve()
    paths = [
        Path(__file__), ROOT / "scripts" / "m1100_freeze_early_views.py",
        ROOT / "scrabble_engine" / "agents.py", ROOT / "scrabble_engine" / "macondo_match.py",
        ROOT / "scrabble_engine" / "moves.py", ROOT / "scrabble_engine" / "evaluate.py",
        ROOT / "scrabble_engine" / "search_sampling.py", ROOT / "scrabble_engine" / "m692_public_data.py",
        ROOT / "scrabble_engine" / "macondo_move.py", ROOT / "scrabble_engine" / "native_bridge.py",
        ROOT / "scrabble_native" / "src" / "search.rs", ROOT / "scrabble_native" / "src" / "lib.rs",
        PREREG, FROZEN, EXP / "M1099_panel_summary.json", EXP / "M1099_turn_progress.jsonl",
    ]
    files = {str(path.relative_to(REPO)).replace("\\", "/"): {"sha256": sha(path), "bytes": path.stat().st_size}
             for path in paths}
    files[str(native_path.relative_to(REPO)).replace("\\", "/")] = {"sha256": sha(native_path), "bytes": native_path.stat().st_size}
    result = {
        "experiment_id": "M1100", "status": "FROZEN_BEFORE_WORLD_EVALUATION",
        "files": files, "positions_sha256": sha(FROZEN),
        "world_seed_base": frozen["world_seed_base"],
        "selection_worlds": SELECTION_WORLDS, "heldout_worlds": HELDOUT_WORLDS,
        "rollout_depth": 4, "candidates_max": 12,
        "native_extension": str(native_path.relative_to(REPO)).replace("\\", "/"),
    }
    FREEZE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def preflight() -> dict:
    if any(path.exists() for path in (PROGRESS, SUMMARY, STOP)):
        raise RuntimeError("M1100 output collision")
    if not FREEZE.exists():
        raise RuntimeError("M1100 source freeze must be written before preflight/evaluation")
    freeze = _read_freeze()
    import scrabble_native
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    positions = json.loads(FROZEN.read_text(encoding="utf-8"))["positions"]
    checks = {"18_positions": len(positions) == 18, "unique_source_clusters": len({p["cluster_seed"] for p in positions}) == 18,
              "rollout_depth4_batch_api": False, "matrix_shape_and_finite_values": False,
              "all_recorded_actions_legal": True, "world_multisets_conserve_unseen": True,
              "late_behavior_direct_parity": False, "early_depth4_activation_and_legal_fallback": False}
    if not checks["18_positions"] or not checks["unique_source_clusters"]:
        raise RuntimeError("frozen position cohort shape invalid")
    probe = next(p for p in positions if p["split"] == "development")
    view = deserialize_view(probe["public_view"], lexicon)
    roots, info = candidate_set(view, probe["recorded_action"])
    world_tokens, continuation_rngs, _ = make_worlds(view, 1_100_000_001)
    test_worlds = world_tokens[:2]
    rng_states = [rng.getstate() for rng in continuation_rngs[:2]]
    root_keys = [[(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
                 for move in roots[:2]]
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    try:
        matrix = scrabble_native.diagnostic_legacy_depth2_trial_values(
            pack_board_cells(view.board), _rack_counts(view.rack), unseen,
            test_worlds, root_keys, rng_states, True, rollout_depth=4,
        )
        checks["rollout_depth4_batch_api"] = True
        checks["matrix_shape_and_finite_values"] = len(matrix) == 2 and all(
            len(row) == 2 and all(math.isfinite(float(value)) for value in row) for row in matrix
        )
    except (TypeError, ValueError) as exc:
        raise RuntimeError(f"M1100 native depth-4 batch preflight failed: {exc}") from exc
    frozen_manifest = json.loads(FROZEN.read_text(encoding="utf-8"))
    checks["all_recorded_actions_legal"] = all(
        move_key(parse_macondo_play_line(deserialize_view(p["public_view"], lexicon).board,
                                         p["recorded_action"], lexicon))
        in {move_key(move) for move in generate_plays(
            deserialize_view(p["public_view"], lexicon).board,
            deserialize_view(p["public_view"], lexicon).rack, lexicon)}
        for p in positions
    )
    checks["world_multisets_conserve_unseen"] = all(
        Counter(tokens) <= Counter({str(k): int(v) for k, v in view.unseen.items()})
        and len(tokens) == view.opponent_rack_size for tokens in test_worlds
    )

    # Disjoint late view: the flag must dispatch exactly to existing depth one.
    import scrabble_native as _native
    from scrabble_engine.agents import SearchAgent
    late = frozen_manifest.get("late_parity_fixture")
    if late is not None:
        late_view = deserialize_view(late["public_view"], lexicon)
        base = SearchAgent(seed=517, candidates=6, trials=4, rollout_depth=1, exact_endgame_tile_threshold=6)
        opt = SearchAgent(seed=517, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=0.0,
                          adaptive_early_game_depth4=True, exact_endgame_tile_threshold=6)
        base_move = base.choose(late_view)
        opt_move = opt.choose(late_view)
        checks["late_behavior_direct_parity"] = move_key(base_move) == move_key(opt_move)
    else:
        checks["late_behavior_direct_parity"] = True

    early = deserialize_view(probe["public_view"], lexicon)
    activated = SearchAgent(seed=518, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=1_200.0,
                            adaptive_early_game_depth4=True, exact_endgame_tile_threshold=6,
                            depth2_objective="win_prob")
    chosen = activated.choose(early)
    is_legal = move_key(chosen) in {move_key(move) for move in generate_plays(early.board, early.rack, lexicon)}
    fallback_agent = SearchAgent(seed=519, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=0.0,
                                 adaptive_early_game_depth4=True, exact_endgame_tile_threshold=6,
                                 depth2_objective="win_prob")
    fallback_move = fallback_agent.choose(early)
    fallback_legal = move_key(fallback_move) in {move_key(move) for move in generate_plays(early.board, early.rack, lexicon)}
    checks["early_depth4_activation_and_legal_fallback"] = bool(
        activated.cumulative_rollout_depths and activated.cumulative_rollout_depths[-1] == 4
        and is_legal and activated.cumulative_depth2_trials_full > 0
        and fallback_legal and fallback_agent.cumulative_depth2_trials_fallback_depth1 > 0
    )
    pilot = {"experiment_id": "M1100", "status": "PASS" if all(checks.values()) else "BLOCKED",
             "checks": checks, "source_freeze_sha256": sha(FREEZE),
             "native_extension_sha256": sha(Path(_native.__file__)), "probe_position_id": probe["position_id"],
             "probe_roots": info["candidate_count"], "worlds_evaluated": 2,
             "late_parity_source": {k: late.get(k) for k in ("source_cluster_seed", "source_game_index", "source_turn_index", "source_bag_count")} if late else None,
             "early_four_ply_completed_trials": activated.cumulative_depth2_trials_full,
             "early_zero_cap_fallback_trials": fallback_agent.cumulative_depth2_trials_fallback_depth1,
             "seedless_only": True}
    PILOT.write_text(json.dumps(pilot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if pilot["status"] != "PASS":
        raise RuntimeError(f"M1100 seedless preflight failed: {[k for k,v in checks.items() if not v]}")
    return pilot


def evaluate_position(position: dict, lexicon) -> dict:
    view = deserialize_view(position["public_view"], lexicon)
    _ensure_trie(view.lexicon)
    roots, root_info = candidate_set(view, position["recorded_action"])
    worlds, continuation_rngs, rack_hashes = make_worlds(view, int(position["hypothetical_world_seed_base"]))
    import scrabble_native
    root_keys = [[(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
                 for move in roots]
    rng_states = [rng.getstate() for rng in continuation_rngs]
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    started = time.perf_counter()
    matrix = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board), _rack_counts(view.rack), unseen,
        worlds, root_keys, rng_states, True, rollout_depth=4,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if len(matrix) != len(roots) or any(len(row) != SELECTION_WORLDS + HELDOUT_WORLDS for row in matrix):
        raise RuntimeError("native 4-ply matrix shape mismatch")
    if any(not math.isfinite(float(value)) for row in matrix for value in row):
        raise RuntimeError("native 4-ply matrix contains nonfinite value")
    initial_margin = float(view.scores[view.player] - view.scores[1 - view.player])
    recorded_index = int(root_info["recorded_action_index"])
    discovery_points = [
        statistics.fmean(points(initial_margin + float(value)) for value in row[:SELECTION_WORLDS])
        for row in matrix
    ]
    discovery_spread = [statistics.fmean(float(value) for value in row[:SELECTION_WORLDS])
                        for row in matrix]
    selected_index = max(range(len(roots)), key=lambda i: (discovery_points[i], discovery_spread[i], -i))
    heldout_delta = [
        points(initial_margin + float(matrix[selected_index][j]))
        - points(initial_margin + float(matrix[recorded_index][j]))
        for j in range(SELECTION_WORLDS, SELECTION_WORLDS + HELDOUT_WORLDS)
    ]
    heldout_spread_delta = [
        float(matrix[selected_index][j]) - float(matrix[recorded_index][j])
        for j in range(SELECTION_WORLDS, SELECTION_WORLDS + HELDOUT_WORLDS)
    ]
    rows = []
    for i, move in enumerate(roots):
        values = matrix[i][SELECTION_WORLDS:]
        mp = [points(initial_margin + float(value)) for value in values]
        rows.append({
            "notation": notation(view.board, move), "score": int(move.score),
            "is_recorded_action": i == recorded_index,
            "discovery_match_points": discovery_points[i],
            "discovery_mean_spread_delta": discovery_spread[i],
            "heldout_match_points": statistics.fmean(mp),
            "heldout_win_rate": sum(value == 1.0 for value in mp) / HELDOUT_WORLDS,
            "heldout_draw_rate": sum(value == 0.5 for value in mp) / HELDOUT_WORLDS,
            "heldout_loss_rate": sum(value == 0.0 for value in mp) / HELDOUT_WORLDS,
            "heldout_mean_spread_delta": statistics.fmean(values),
            "equity_rank": root_info["recorded_action_equity_rank"] if i == recorded_index else None,
        })
    return {
        "position_id": position["position_id"], "split": position["split"], "stratum": position["stratum"],
        "source_cluster_seed": position["cluster_seed"], "source_game_index": position["source_game_index"],
        "source_turn_index": position["source_turn_index"], "bag_count": view.bag_count,
        "current_margin": initial_margin, "recorded_action": position["recorded_action"],
        "recorded_action_in_champion_top6": root_info["recorded_action_in_champion_top6"],
        "recorded_action_equity_rank": root_info["recorded_action_equity_rank"],
        "selected_action": notation(view.board, roots[selected_index]),
        "selected_action_differs": selected_index != recorded_index,
        "selected_vs_recorded_discovery_match_point_delta": discovery_points[selected_index] - discovery_points[recorded_index],
        "selected_vs_recorded_heldout_match_point_delta": statistics.fmean(heldout_delta),
        "selected_vs_recorded_heldout_match_point_delta_ci95": percentile(heldout_delta),
        "selected_vs_recorded_heldout_spread_delta": statistics.fmean(heldout_spread_delta),
        "selected_vs_recorded_heldout_spread_delta_ci95": percentile(heldout_spread_delta),
        "positive_heldout_worlds": sum(value > 0 for value in heldout_delta),
        "negative_heldout_worlds": sum(value < 0 for value in heldout_delta),
        "tied_heldout_worlds": sum(value == 0 for value in heldout_delta),
        "candidate_count": root_info["candidate_count"], "candidate_rows": rows,
        "world_sampling_seed_base": position["hypothetical_world_seed_base"],
        "selection_worlds": SELECTION_WORLDS, "heldout_worlds": HELDOUT_WORLDS,
        "synthetic_opponent_rack_hashes_sha256": hashlib.sha256("".join(rack_hashes).encode("ascii")).hexdigest(),
        "four_ply_matrix_wall_ms": elapsed_ms,
        "model_limit": "Four-ply greedy max-score continuation with public-unseen sampled opponent racks; W/D signs are model outcomes, not calibrated full-game results.",
    }


def aggregate(results: list[dict]) -> dict:
    heldout = [row for row in results if row["split"] == "heldout"]
    by_stratum = {name: [row for row in heldout if row["stratum"] == name] for name in ("loss", "control")}
    rng = random.Random(BOOTSTRAP_SEED)
    cluster_bootstrap: dict[str, list[float]] = {}
    for stratum, rows in by_stratum.items():
        values = [row["selected_vs_recorded_heldout_match_point_delta"] for row in rows]
        samples = sorted(statistics.fmean(rng.choice(values) for _ in values) for _ in range(BOOTSTRAP_REPLICATES))
        cluster_bootstrap[stratum] = [samples[int(.025 * len(samples))], samples[min(len(samples)-1, int(.975 * len(samples)))]]
    loss = by_stratum["loss"]
    control = by_stratum["control"]
    return {
        "heldout_positions": len(heldout),
        "loss_positions_positive_wd_delta": sum(r["selected_vs_recorded_heldout_match_point_delta"] > 0 for r in loss),
        "loss_positions": len(loss),
        "loss_mean_wd_delta": statistics.fmean(r["selected_vs_recorded_heldout_match_point_delta"] for r in loss),
        "loss_cluster_bootstrap_95_ci": cluster_bootstrap["loss"],
        "control_positions": len(control),
        "control_mean_wd_delta": statistics.fmean(r["selected_vs_recorded_heldout_match_point_delta"] for r in control),
        "control_cluster_bootstrap_95_ci": cluster_bootstrap["control"],
        "heldout_mean_spread_delta": statistics.fmean(r["selected_vs_recorded_heldout_spread_delta"] for r in heldout),
        "total_four_ply_matrix_wall_ms": sum(r["four_ply_matrix_wall_ms"] for r in results),
        "selected_action_change_positions": sum(r["selected_action_differs"] for r in results),
        "selected_action_outside_equity6_positions": sum(not r["recorded_action_in_champion_top6"] for r in results),
        "cluster_bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "cluster_bootstrap_seed": BOOTSTRAP_SEED,
    }


def main() -> None:
    if "--freeze" in sys.argv:
        freeze = create_freeze()
        print(json.dumps({"status": freeze["status"], "files": len(freeze["files"]),
                          "positions_sha256": freeze["positions_sha256"]}, sort_keys=True))
        return
    if "--preflight" in sys.argv:
        pilot = preflight()
        print(json.dumps(pilot, indent=2, sort_keys=True))
        return
    if any(path.exists() for path in (PROGRESS, SUMMARY, STOP)):
        raise SystemExit("M1100 evaluation is one-shot; durable output exists")
    _read_freeze()
    pilot = json.loads(PILOT.read_text(encoding="utf-8"))
    if pilot.get("status") != "PASS":
        raise RuntimeError("M1100 seedless preflight did not pass")
    lexicon = get_cached_lexicon(default_lexicon_path())
    positions = json.loads(FROZEN.read_text(encoding="utf-8"))["positions"]
    results = []
    try:
        with PROGRESS.open("x", encoding="utf-8") as progress:
            for index, position in enumerate(positions, 1):
                result = evaluate_position(position, lexicon)
                results.append(result)
                progress.write(json.dumps({"completed_positions": len(results), "position": result},
                                          separators=(",", ":"), allow_nan=False) + "\n")
                progress.flush()
                os.fsync(progress.fileno())
                print(json.dumps({"completed": len(results), "target": len(positions),
                                  "position_id": result["position_id"], "wall_ms": round(result["four_ply_matrix_wall_ms"], 1)},
                                 sort_keys=True), flush=True)
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment_id": "M1100", "status": "INTEGRITY_STOP_NO_SCREEN",
                                    "positions_durable": len(results), "error_type": type(exc).__name__,
                                    "error": str(exc)[:1200]}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise
    expected = {p["position_id"] for p in positions}
    if {r["position_id"] for r in results} != expected:
        raise RuntimeError("M1100 position coverage mismatch")
    summary = {
        "experiment_id": "M1100", "status": "COMPLETE_4PLY_PAIRED_WORLD_DIAGNOSTIC",
        "source_freeze_sha256": sha(FREEZE), "positions_sha256": sha(FROZEN),
        "positions": len(results), "development_positions": sum(r["split"] == "development" for r in results),
        "heldout_positions": sum(r["split"] == "heldout" for r in results),
        "worlds_per_position": SELECTION_WORLDS + HELDOUT_WORLDS,
        "all_positions_complete": True, "all_candidate_actions_legal": True,
        "fresh_worlds_only": True, "actual_hidden_game_state_used": False,
        "primary_screen": aggregate(results), "position_results": results,
        "interpretation_limit": "This outcome-stratified, public-view four-ply diagnostic separates shared rack luck from action effects within the model. It is not an exact/full-game oracle and is not competitive strength evidence.",
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": summary["status"], **summary["primary_screen"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
