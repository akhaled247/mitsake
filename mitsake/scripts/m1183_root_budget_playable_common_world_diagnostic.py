"""Common-world 4-vs-32 root-budget diagnostic on playable M1126 views."""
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
PREREG = EXPERIMENTS / "M1183_root_budget_playable_common_world_preregistration.md"
OUTPUT = EXPERIMENTS / "M1183_root_budget_playable_common_world_results.json"
PROGRESS = EXPERIMENTS / "M1183_root_budget_playable_common_world_progress.jsonl"
BOOTSTRAP_SEED = 11830001
HOLDOUTS = 128


def _trace_path(cluster: int) -> Path:
    return EXPERIMENTS / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"


def _normalize_view(view: dict) -> dict:
    board = view["board"]
    if not isinstance(board, list) or len(board) != 15:
        raise ValueError("M1126 public board has invalid dimensions")
    grid = []
    for row in board:
        if isinstance(row, str):
            if len(row) != 15:
                raise ValueError("M1126 public board row has invalid dimensions")
            grid.append([None if cell == "." else cell for cell in row])
        elif isinstance(row, list) and len(row) == 15:
            grid.append(row)
        else:
            raise ValueError("M1126 public board row has invalid shape")
    rack = view["rack"]
    if isinstance(rack, str):
        rack = list(rack)
    return {
        "board": grid,
        "rack": rack,
        "unseen": view["unseen"],
        "opponent_rack_size": int(view["opponent_rack_size"]),
        "bag_count": int(view["bag_count"]),
        "scores": [int(score) for score in view["scores"]],
        "player": int(view["actor_seat"]),
        "endgame_mode": "wespa_double",
        "consecutive_zeros": int(view["consecutive_zeros"]),
    }


def _select_positions(lexicon) -> tuple[list[dict], dict[str, str]]:
    selected = []
    hashes = {}
    for cluster in range(21, 41):
        path = _trace_path(cluster)
        if not path.is_file():
            raise FileNotFoundError(path)
        hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        views = {"early": [], "mid": []}
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line:
                continue
            event = json.loads(line)
            if event.get("event") != "decision_start" or event.get("engine") != "Mitsake":
                continue
            raw = event.get("view")
            if not isinstance(raw, dict):
                raise ValueError(f"{path.name}:{line_number} lacks public view")
            bag = int(raw["bag_count"])
            phase = "early" if bag > 45 else "mid" if 16 <= bag <= 45 else None
            if phase is None:
                continue
            normalized = _normalize_view(raw)
            public_view = deserialize_view(normalized, lexicon)
            if generate_plays(public_view.board, public_view.rack, lexicon):
                views[phase].append((line_number, event, normalized))
        for phase in ("early", "mid"):
            if not views[phase]:
                raise ValueError(f"cluster {cluster} has no {phase} view; no replacement allowed")
            line_number, event, normalized = views[phase][0]
            selected.append({
                "cluster_index": cluster,
                "phase": phase,
                "trace_path": str(path.relative_to(ROOT)),
                "trace_line": line_number,
                "event": event,
                "public_view": normalized,
            })
    if len(selected) != 40:
        raise ValueError(f"selected {len(selected)} playable positions, expected 40 from clusters 21..40")
    return selected, hashes


def _action(view, *, seed: int, trials: int, lexicon) -> tuple[str, float, bool]:
    agent = SearchAgent(
        seed=seed,
        candidates=6,
        trials=trials,
        rollout_depth=1,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reply_eval="max_score",
        rollout_utility="legacy",
        pair_trial_samples=True,
        candidate_pool="equity",
        reject_score_sacrifice_override=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if move.kind != "play":
        raise ValueError(f"expected a play in early/mid view, got {move.kind}")
    legal = {candidate.placement_key() for candidate in generate_plays(view.board, view.rack, lexicon)}
    return notation(view.board, move), elapsed_ms, move.placement_key() in legal


def _bootstrap_ci(cluster_values: dict[int, float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    clusters = sorted(cluster_values)
    draws = []
    for _ in range(20_000):
        sample = [cluster_values[rng.choice(clusters)] for _ in clusters]
        draws.append(sum(sample) / len(sample))
    draws.sort()
    return [draws[int(0.025 * len(draws))], draws[min(len(draws) - 1, int(0.975 * len(draws)) )]]


def main() -> int:
    for path in (OUTPUT, PROGRESS):
        if path.exists():
            raise FileExistsError(f"refusing to overwrite {path}")
    lexicon = get_cached_lexicon(default_lexicon_path())
    positions, input_hashes = _select_positions(lexicon)
    source_path = ROOT / "mitsake" / "scrabble_engine" / "agents.py"
    source_sha = hashlib.sha256(source_path.read_bytes()).hexdigest()
    native_dir = ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = sorted(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError(f"expected one native extension, found {len(native_files)}")
    native_sha = hashlib.sha256(native_files[0].read_bytes()).hexdigest()
    klv_path = configured_klv2_path()
    if not klv_path.is_file():
        raise FileNotFoundError(f"local NWL23 KLV2 not available: {klv_path}")
    if not lexicon_uses_klv2(lexicon.name):
        raise RuntimeError("M1183 requires the configured local NWL23 KLV2 leave table")
    klv_sha = hashlib.sha256(klv_path.read_bytes()).hexdigest()
    prereg_sha = hashlib.sha256(PREREG.read_bytes()).hexdigest()

    # Verify the exact nested-rack property used by paired_trial_samples.
    sample_probe_view = deserialize_view(positions[0]["public_view"], lexicon)
    probe_seed = 11830000 + positions[0]["cluster_index"] * 10
    probe_rng4 = random.Random(probe_seed)
    probe_rng32 = random.Random(probe_seed)
    probe4 = [
        _sample_tiles(sample_probe_view.unseen, sample_probe_view.opponent_rack_size, probe_rng4)
        for _ in range(4)
    ]
    probe32 = [
        _sample_tiles(sample_probe_view.unseen, sample_probe_view.opponent_rack_size, probe_rng32)
        for _ in range(32)
    ]
    nested_worlds_verified = probe4 == probe32[:4]
    if not nested_worlds_verified:
        raise RuntimeError("paired sampling did not produce nested worlds")

    paired = []
    cluster_values: dict[int, list[float]] = defaultdict(list)
    phase_values: dict[str, list[float]] = {"early": [], "mid": []}
    for index, item in enumerate(positions):
        view = deserialize_view(item["public_view"], lexicon)
        seed = 11830000 + item["cluster_index"] * 10 + (0 if item["phase"] == "early" else 1)
        control_action, control_ms, control_legal = _action(view, seed=seed, trials=4, lexicon=lexicon)
        treatment_action, treatment_ms, treatment_legal = _action(view, seed=seed, trials=32, lexicon=lexicon)
        if not control_legal or not treatment_legal:
            raise ValueError(f"selected root failed legality check at {item['trace_path']}:{item['trace_line']}")
        legal_moves = generate_plays(view.board, view.rack, lexicon)
        action_map = {notation(view.board, move): move for move in legal_moves}
        control_move = action_map[control_action]
        treatment_move = action_map[treatment_action]
        evaluation_seed = 11831000 + item["cluster_index"] * 10 + (0 if item["phase"] == "early" else 1)
        evaluation_rng = random.Random(evaluation_seed)
        heldout = [_sample_tiles(view.unseen, view.opponent_rack_size, evaluation_rng) for _ in range(HOLDOUTS)]
        # Fresh RNG domain and disjoint draw sequence from both paired search arms.
        control_after = _board_after(view.board, control_move)
        treatment_after = _board_after(view.board, treatment_move)
        differences = []
        for sampled in heldout:
            c_value = _rollout_trial_value(
                view, control_move, control_after, sampled,
                reply_eval="max_score", rollout_utility="legacy", stats=SearchStats(),
            )
            t_value = _rollout_trial_value(
                view, treatment_move, treatment_after, sampled,
                reply_eval="max_score", rollout_utility="legacy", stats=SearchStats(),
            )
            differences.append(t_value - c_value)
        heldout_delta = sum(differences) / HOLDOUTS
        record = {
            "cluster_index": item["cluster_index"],
            "phase": item["phase"],
            "trace_path": item["trace_path"],
            "trace_line": item["trace_line"],
            "view_sha256": hashlib.sha256(json.dumps(item["public_view"], sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "search_seed": seed,
            "control_4_trials": {"action": control_action, "elapsed_ms": control_ms, "legal": control_legal},
            "treatment_32_trials": {"action": treatment_action, "elapsed_ms": treatment_ms, "legal": treatment_legal},
            "action_changed": control_action != treatment_action,
            "holdout_rng_seed": evaluation_seed,
            "holdout_worlds": HOLDOUTS,
            "heldout_utility_delta_treatment_minus_control": heldout_delta,
            "heldout_world_deltas": differences,
        }
        paired.append(record)
        cluster_values[item["cluster_index"]].append(heldout_delta)
        phase_values[item["phase"]].append(heldout_delta)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, separators=(",", ":")) + "\n")
            stream.flush()
            import os
            os.fsync(stream.fileno())
        if (index + 1) % 10 == 0:
            print(f"completed {index + 1}/40 positions", flush=True)

    cluster_means = {cluster: sum(values) / len(values) for cluster, values in cluster_values.items()}
    mean_delta = sum(cluster_means.values()) / len(cluster_means)
    ci = _bootstrap_ci(cluster_means)
    phase_summary = {
        phase: {"n": len(values), "mean_delta": sum(values) / len(values)}
        for phase, values in phase_values.items()
    }
    result = {
        "experiment_id": "M1183",
        "status": "COMPLETE_DIAGNOSTIC_ONLY",
        "preregistration": str(PREREG.relative_to(ROOT)),
        "preregistration_sha256": prereg_sha,
        "input_file_sha256": input_hashes,
        "engine_source_sha256": source_sha,
        "native_binary": str(native_files[0].relative_to(ROOT)),
        "native_binary_sha256": native_sha,
        "lexicon": str(default_lexicon_path().relative_to(ROOT / "mitsake")),
        "klv2_path": str(klv_path),
        "klv2_sha256": klv_sha,
        "nested_sampling_verified": nested_worlds_verified,
        "holdout_worlds_per_position": HOLDOUTS,
        "clusters": len(cluster_means),
        "positions": len(paired),
        "action_changes": sum(record["action_changed"] for record in paired),
        "mean_heldout_utility_delta": mean_delta,
        "cluster_bootstrap_95_ci": ci,
        "phase_summary": phase_summary,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_replicates": 20_000,
        "progress_path": str(PROGRESS.relative_to(ROOT)),
        "position_results": paired,
        "limits": [
            "The source positions are historical public states from M1126; outcomes and private actions were excluded from this diagnostic.",
            "Held-out value is a one-reply legacy utility proxy, not match W/D/L or full-game strength.",
            "Common-world sampling is enabled in both search arms and differs from the M1099 default sampling path.",
        ],
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "status", "positions", "clusters", "action_changes", "mean_heldout_utility_delta",
        "cluster_bootstrap_95_ci", "phase_summary", "nested_sampling_verified",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
