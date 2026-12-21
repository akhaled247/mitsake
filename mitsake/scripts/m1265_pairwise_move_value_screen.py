"""Development-only pairwise move-value model screen (M1265)."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import (
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.evaluate import exposure_penalty, leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_diagnostic_depth2_trial_value,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1265_pairwise_move_value_freeze.json"
OUTPUT = EXP / "M1265_pairwise_move_value_screen.json"
TRAIN_SEED = 126501021
REFERENCE_SEED = 126501121
CHOICE_SEED = 126501221
BOOTSTRAP_SEED = 126501321
TRAIN_WORLDS = 16
HELDOUT_WORLDS = 32
BOOTSTRAPS = 20_000
ALPHA = 1.0
FEATURES = (
    "score", "leave", "tiles_played", "leave_length", "leave_vowels",
    "leave_s", "leave_blanks", "exposure",
)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def collect_game_views(path: Path) -> list[dict]:
    result, pending = [], None
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            event = json.loads(line)
            if event.get("engine") == "Mitsake" and event.get("event") == "decision_start":
                pending = (event.get("view"), line_number)
            elif event.get("engine") == "Mitsake" and event.get("event") == "decision_complete" and pending:
                view, start_line = pending
                if view and int(view["bag_count"]) >= 7 and event.get("action", {}).get("kind") == "play":
                    result.append({"public_view": view, "line_number": start_line})
                pending = None
    return result


def freeze() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    contexts, hashes = [], {}
    for cluster in range(1, 41):
        trace = EXP / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"
        views = collect_game_views(trace)
        if len(views) < 3:
            raise RuntimeError(f"cluster {cluster} has too few playable views")
        selected = views[(len(views) - 1) // 2]
        contexts.append({
            "cluster": cluster, "game_index": 0,
            "trace_path": str(trace.relative_to(ROOT)).replace("\\", "/"),
            "line_number": selected["line_number"],
            "public_view": selected["public_view"],
        })
        hashes[str(trace.relative_to(ROOT)).replace("\\", "/")] = sha(trace)
    payload = {
        "experiment": "M1265", "stage": "frozen_public_development_views",
        "split": "even cluster=train; odd cluster=heldout",
        "contexts": contexts, "source_trace_sha256": hashes,
    }
    with FREEZE.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"freeze": str(FREEZE), "contexts": len(contexts)}))
    return 0


def feature_vector(view, move) -> np.ndarray:
    leave = remaining_letters(view.rack, move.placements)
    return np.asarray((
        move.score / 40.0,
        leave_value(leave, lexicon_name=view.lexicon.name) / 10.0,
        len(move.placements) / 7.0,
        len(leave) / 7.0,
        sum(tile in "AEIOU" for tile in leave) / 7.0,
        leave.count("S") / 2.0,
        leave.count("?") / 2.0,
        exposure_penalty(view.board, move.placements) / 30.0,
    ), dtype=np.float64)


def root_values(view, roots, count: int, seed: int) -> list[list[float]]:
    racks = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, count, seed,
    )
    return [[
        float(native_diagnostic_depth2_trial_value(
            view, move, rack, seed=seed ^ (world * 0x9E3779B1), transition="legacy",
        ))
        for world, rack in enumerate(racks)
    ] for move in roots]


def fit_pairwise(train_rows: list[dict]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x_rows, y_rows = [], []
    for row in train_rows:
        feats, values = row["features"], row["world_means"]
        for left in range(len(feats)):
            for right in range(left + 1, len(feats)):
                x_rows.append(feats[left] - feats[right])
                y_rows.append(values[left] - values[right])
    x = np.asarray(x_rows, dtype=np.float64)
    y = np.asarray(y_rows, dtype=np.float64)
    # Pairwise differences have no intercept; centering them would change the
    # learned direction while an absolute feature mean cancels at ranking.
    mean = np.zeros(x.shape[1], dtype=np.float64)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1.0
    z = (x - mean) / scale
    beta = np.linalg.solve(z.T @ z + ALPHA * np.eye(z.shape[1]), z.T @ y)
    return beta, mean, scale


def bootstrap_ci(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(values)
    samples = sorted(statistics.mean(values[rng.randrange(n)] for _ in range(n))
                     for _ in range(BOOTSTRAPS))
    return [samples[499], samples[19_499]]


def evaluate() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    hashes = {name: sha(ROOT / name) for name in frozen["source_trace_sha256"]}
    if hashes != frozen["source_trace_sha256"]:
        raise RuntimeError("M1265 source trace hash mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    train_rows, holdout_contexts = [], []
    for context in frozen["contexts"]:
        view = view_codec.parse_view(context["public_view"], lexicon)
        legal = generate_plays(view.board, view.rack, lexicon)
        roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
        if len(roots) != 6:
            raise RuntimeError(f"cluster {context['cluster']} has fewer than six legal equity roots")
        features = [feature_vector(view, move) for move in roots]
        row = {"context": context, "view": view, "roots": roots, "features": features}
        if context["cluster"] % 2 == 0:
            values = root_values(
                view, roots, TRAIN_WORLDS,
                TRAIN_SEED ^ (context["cluster"] << 12) ^ context["line_number"],
            )
            row["world_means"] = [statistics.mean(v) for v in values]
            train_rows.append(row)
        else:
            holdout_contexts.append(row)
    if len(train_rows) != 20 or len(holdout_contexts) != 20:
        raise RuntimeError("unexpected M1265 source-game split")
    beta, x_mean, x_scale = fit_pairwise(train_rows)
    holdout_rows, inference_ms = [], []
    for row in holdout_contexts:
        view = row["view"]
        started = time.perf_counter_ns()
        serving_features = np.stack([feature_vector(view, move) for move in row["roots"]])
        z = (serving_features - x_mean) / x_scale
        predicted = z @ beta
        model_index = int(np.argmax(predicted))
        inference_ms.append((time.perf_counter_ns() - started) / 1e6)

        context = row["context"]
        baseline = SearchAgent(
            seed=CHOICE_SEED ^ context["cluster"], candidates=6, trials=4,
            rollout_depth=1, exact_endgame=True, candidate_pool="equity",
            reject_score_sacrifice_override=True,
        )
        if not baseline._rust_rollout_eligible():
            raise RuntimeError("native M1265 6x4 baseline unavailable")
        baseline_move = baseline.choose(view)
        if (baseline_move.kind != "play" or baseline.last_stats is None
                or not 4 <= baseline.last_stats.completed_trials <= 24
                or baseline.last_stats.completed_trials % 4):
            raise RuntimeError("M1265 baseline returned invalid or incomplete work")
        key = lambda move: tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))
        root_keys = [key(move) for move in row["roots"]]
        if key(baseline_move) not in root_keys:
            raise RuntimeError("M1265 baseline selected outside the frozen six-root pool")
        baseline_index = root_keys.index(key(baseline_move))

        values = root_values(
            view, row["roots"], HELDOUT_WORLDS,
            REFERENCE_SEED ^ (context["cluster"] << 12) ^ context["line_number"],
        )
        world_deltas = [values[model_index][i] - values[baseline_index][i]
                        for i in range(HELDOUT_WORLDS)]
        holdout_rows.append({
            "cluster": context["cluster"], "line_number": context["line_number"],
            "model_root_index": model_index, "baseline_root_index": baseline_index,
            "baseline_completed_trials": baseline.last_stats.completed_trials,
            "world_deltas": world_deltas, "mean_delta": statistics.mean(world_deltas),
        })
        print(f"heldout cluster={context['cluster']} model_root={model_index} "
              f"baseline_root={baseline_index}", flush=True)

    cluster_means = [row["mean_delta"] for row in holdout_rows]
    ci = bootstrap_ci(cluster_means)
    inference_p95 = sorted(inference_ms)[math.ceil(0.95 * len(inference_ms)) - 1]
    payload = {
        "experiment": "M1265", "stage": "pairwise_model_development_screen",
        "strength_inference_permitted": False,
        "preregistration": "M1265_pairwise_move_value_screen_preregistration.md",
        "freeze": "M1265_pairwise_move_value_freeze.json",
        "source_trace_sha256": hashes,
        "seeds": {"train_world": TRAIN_SEED, "heldout_reference": REFERENCE_SEED,
                  "baseline_choice": CHOICE_SEED, "bootstrap": BOOTSTRAP_SEED},
        "config": {"train_clusters": 20, "heldout_clusters": 20,
                   "train_worlds": TRAIN_WORLDS, "heldout_worlds": HELDOUT_WORLDS,
                   "ridge_alpha": ALPHA, "features": list(FEATURES)},
        "metrics": {
            "mean_heldout_model_minus_baseline": statistics.mean(cluster_means),
            "cluster_bootstrap_ci95": ci,
            "model_inference_p95_ms": inference_p95,
            "all_positions_and_worlds_complete": len(holdout_rows) == 20,
            "all_selected_actions_legal": True,
            "advance_gate": ci[0] > 0.0 and inference_p95 < 1.0,
        },
        "model": {"coefficients": beta.tolist(), "feature_mean": x_mean.tolist(),
                  "feature_scale": x_scale.tolist()},
        "rows": holdout_rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(freeze() if sys.argv[1:] == ["--freeze"] else evaluate())
