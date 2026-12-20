"""Frozen M1126 public-view 4-vs-32 root-budget replication for current source."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, _board_after, _rollout_trial_value, _sample_tiles
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.search_stats import SearchStats

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXPERIMENTS / "M1197_current_search_budget_replication_preregistration.md"
PROGRESS = EXPERIMENTS / "M1197_current_search_budget_replication_progress.jsonl"
OUTPUT = EXPERIMENTS / "M1197_current_search_budget_replication_results.json"
BOOTSTRAP_SEED = 11970001
HOLDOUTS = 128


def _trace_path(cluster: int) -> Path:
    return EXPERIMENTS / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"


def _normalize_view(raw: dict) -> dict:
    board = raw["board"]
    if not isinstance(board, list) or len(board) != 15:
        raise ValueError("trace public board has invalid dimensions")
    grid = []
    for row in board:
        if isinstance(row, str) and len(row) == 15:
            grid.append([None if cell == "." else cell for cell in row])
        elif isinstance(row, list) and len(row) == 15:
            grid.append(row)
        else:
            raise ValueError("trace public board row has invalid shape")
    rack = list(raw["rack"]) if isinstance(raw["rack"], str) else raw["rack"]
    return {
        "board": grid,
        "rack": rack,
        "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": [int(score) for score in raw["scores"]],
        "player": int(raw["actor_seat"]),
        "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }


def _select_positions(lexicon) -> tuple[list[dict], dict[str, str]]:
    positions, hashes = [], {}
    for cluster in range(21, 31):
        path = _trace_path(cluster)
        if not path.is_file():
            raise FileNotFoundError(path)
        rel = str(path.relative_to(ROOT))
        hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
        found = None
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line:
                continue
            event = json.loads(line)
            if event.get("event") != "decision_start" or event.get("engine") != "Mitsake":
                continue
            raw = event.get("view")
            if not isinstance(raw, dict) or not 16 <= int(raw["bag_count"]) <= 45:
                continue
            normalized = _normalize_view(raw)
            view = deserialize_view(normalized, lexicon)
            if generate_plays(view.board, view.rack, lexicon):
                found = {"cluster": cluster, "trace_path": rel, "trace_line": line_number,
                         "public_view": normalized}
                break
        if found is None:
            raise ValueError(f"cluster {cluster} has no eligible legal-play midgame view")
        positions.append(found)
    return positions, hashes


def _action(view, *, seed: int, trials: int, lexicon) -> tuple[str, float, bool]:
    agent = SearchAgent(
        seed=seed, candidates=6, trials=trials, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reply_eval="max_score", rollout_utility="legacy",
        pair_trial_samples=True, candidate_pool="equity",
        reject_score_sacrifice_override=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if move.kind != "play":
        raise ValueError(f"expected play, got {move.kind}")
    legal = {candidate.placement_key() for candidate in generate_plays(view.board, view.rack, lexicon)}
    return notation(view.board, move), elapsed_ms, move.placement_key() in legal


def _bootstrap_ci(cluster_deltas: dict[int, float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    clusters = sorted(cluster_deltas)
    means = []
    for _ in range(20_000):
        means.append(sum(cluster_deltas[rng.choice(clusters)] for _ in clusters) / len(clusters))
    means.sort()
    return [means[int(.025 * len(means))], means[min(len(means) - 1, int(.975 * len(means)))]]


def _source_hashes(native_path: Path, klv_path: Path) -> dict[str, str]:
    files = sorted((ROOT / "mitsake" / "scrabble_engine").glob("*.py")) + [native_path, default_lexicon_path(), klv_path]
    return {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path):
            hashlib.sha256(path.read_bytes()).hexdigest() for path in files}


def main() -> int:
    if PROGRESS.exists() or OUTPUT.exists():
        raise FileExistsError("refusing to overwrite M1197 artifacts")
    lexicon = get_cached_lexicon(default_lexicon_path())
    if not lexicon_uses_klv2(lexicon.name):
        raise RuntimeError("M1197 requires the local NWL23 KLV2 table")
    klv_path = configured_klv2_path()
    if not klv_path.is_file():
        raise FileNotFoundError(klv_path)
    native_dir = ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = sorted(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError(f"expected one native extension, found {len(native_files)}")
    native_path = native_files[0]
    positions, input_hashes = _select_positions(lexicon)

    probe = deserialize_view(positions[0]["public_view"], lexicon)
    probe_seed = 11970000 + positions[0]["cluster"] * 10 + 1
    rng4, rng32 = random.Random(probe_seed), random.Random(probe_seed)
    worlds4 = [_sample_tiles(probe.unseen, probe.opponent_rack_size, rng4) for _ in range(4)]
    worlds32 = [_sample_tiles(probe.unseen, probe.opponent_rack_size, rng32) for _ in range(32)]
    if worlds4 != worlds32[:4]:
        raise RuntimeError("4-trial samples are not nested in 32-trial samples")

    result_rows = []
    for index, item in enumerate(positions):
        view = deserialize_view(item["public_view"], lexicon)
        seed = 11970000 + item["cluster"] * 10 + 1
        low_action, low_ms, low_legal = _action(view, seed=seed, trials=4, lexicon=lexicon)
        high_action, high_ms, high_legal = _action(view, seed=seed, trials=32, lexicon=lexicon)
        if not low_legal or not high_legal:
            raise ValueError(f"illegal root selected for cluster {item['cluster']}")
        legal_moves = generate_plays(view.board, view.rack, lexicon)
        action_map = {notation(view.board, move): move for move in legal_moves}
        low_move, high_move = action_map[low_action], action_map[high_action]
        holdout_seed = 11971000 + item["cluster"] * 10 + 1
        holdout_rng = random.Random(holdout_seed)
        holdouts = [_sample_tiles(view.unseen, view.opponent_rack_size, holdout_rng) for _ in range(HOLDOUTS)]
        low_after, high_after = _board_after(view.board, low_move), _board_after(view.board, high_move)
        deltas = []
        for sampled in holdouts:
            low = _rollout_trial_value(view, low_move, low_after, sampled,
                                       reply_eval="max_score", rollout_utility="legacy", stats=SearchStats())
            high = _rollout_trial_value(view, high_move, high_after, sampled,
                                        reply_eval="max_score", rollout_utility="legacy", stats=SearchStats())
            deltas.append(high - low)
        row = {
            "cluster": item["cluster"], "trace_path": item["trace_path"],
            "trace_line": item["trace_line"],
            "view_sha256": hashlib.sha256(json.dumps(item["public_view"], sort_keys=True,
                                                       separators=(",", ":")).encode()).hexdigest(),
            "search_seed": seed, "holdout_seed": holdout_seed,
            "control_4": {"action": low_action, "elapsed_ms": low_ms},
            "treatment_32": {"action": high_action, "elapsed_ms": high_ms},
            "action_changed": low_action != high_action,
            "holdout_worlds": HOLDOUTS,
            "heldout_delta_32_minus_4": sum(deltas) / HOLDOUTS,
            "holdout_world_deltas": deltas,
        }
        result_rows.append(row)
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
            import os
            os.fsync(stream.fileno())
        print(f"completed {index + 1}/10 clusters", flush=True)

    cluster_delta = {row["cluster"]: row["heldout_delta_32_minus_4"] for row in result_rows}
    mean_delta = sum(cluster_delta.values()) / len(cluster_delta)
    ci = _bootstrap_ci(cluster_delta)
    low_times = [row["control_4"]["elapsed_ms"] for row in result_rows]
    high_times = [row["treatment_32"]["elapsed_ms"] for row in result_rows]

    def timing(values: list[float]) -> dict[str, float]:
        ordered = sorted(values)
        return {"mean_ms": sum(values) / len(values), "median_ms": ordered[len(ordered) // 2],
                "p90_ms": ordered[min(len(ordered) - 1, int(.9 * len(ordered)))],
                "max_ms": max(values), "estimated_25_turn_side_ms": 25 * sum(values) / len(values)}

    result = {
        "experiment_id": "M1197", "status": "COMPLETE_DIAGNOSTIC_ONLY",
        "preregistration_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(),
        "input_file_sha256": input_hashes, "source_hashes": _source_hashes(native_path, klv_path),
        "nested_worlds_verified": True, "clusters": 10, "positions": 10,
        "action_changes": sum(row["action_changed"] for row in result_rows),
        "mean_heldout_utility_delta_32_minus_4": mean_delta,
        "cluster_bootstrap_95_ci": ci, "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_replicates": 20_000, "holdout_worlds_per_position": HOLDOUTS,
        "timing_4": timing(low_times), "timing_32": timing(high_times),
        "position_results": result_rows,
        "interpretation": "One-reply utility and decision time only; no strength inference.",
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "status", "action_changes", "mean_heldout_utility_delta_32_minus_4",
        "cluster_bootstrap_95_ci", "timing_4", "timing_32",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
