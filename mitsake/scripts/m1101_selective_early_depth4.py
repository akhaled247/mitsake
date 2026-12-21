"""M1101: independent selection, paired confidence gate and stronger-view evaluation."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FROZEN = EXP / "M1101_positions_frozen.json"
PREREG = EXP / "M1101_selective_early_depth4_preregistration.md"
FREEZE = EXP / "M1101_source_freeze.json"
PILOT = EXP / "M1101_preflight.json"
PROGRESS = EXP / "M1101_progress.jsonl"
SUMMARY = EXP / "M1101_summary.json"
STOP = EXP / "M1101_integrity_stop.json"
DISCOVERY_N, GATE_N, EVAL_N = 64, 128, 128
ROLLOUT_SEED_BASE = 110110001
PREFLIGHT_SEED = 110119002

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import LETTERS


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def point(margin: float) -> float:
    return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0


def root_keys(roots: list[dict]) -> list[list[tuple[int, int, int, bool]]]:
    return [[(int(p[0]), int(p[1]), LETTERS.index(str(p[2])), bool(p[3])) for p in root["key"]]
            for root in roots]


def python_key(key: list[list]) -> tuple[tuple[int, int, str, bool], ...]:
    return tuple((int(p[0]), int(p[1]), str(p[2]), bool(p[3])) for p in key)


def make_worlds(view, base_seed: int, count: int) -> tuple[list[list[str]], list[object]]:
    sampler = random.Random(base_seed)
    worlds, continuation_states = [], []
    for index in range(count):
        rack = sample_opponent_rack(view.unseen, view.opponent_rack_size, sampler)
        worlds.append([tile.token() for tile in rack])
        continuation_states.append(random.Random(base_seed + 1_000_000 + index).getstate())
    return worlds, continuation_states


def native_matrix(native, view, roots: list[dict], worlds: list[list[str]], rng_states: list[object],
                  depth: int, inner_select_equity: bool) -> list[list[float]]:
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    return native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board), _rack_counts(view.rack), unseen, worlds,
        root_keys(roots), rng_states, True, rollout_depth=depth,
        inner_select_equity=inner_select_equity,
    )


def margin_values(view, values: list[float]) -> list[float]:
    start = float(view.scores[view.player] - view.scores[1 - view.player])
    return [point(start + value) for value in values]


def select_challenger(position: dict, discovery: list[list[float]], view) -> tuple[int, list[float]]:
    roots = position["roots"]
    champ_key = position["champion_action_key"]
    champ_index = next(i for i, root in enumerate(roots) if root["key"] == champ_key)
    wdl = [margin_values(view, row) for row in discovery]
    spreads = [sum(row) / len(row) for row in discovery]
    candidates = [i for i in range(len(roots)) if i != champ_index]
    if not candidates:
        return champ_index, [0.0] * len(discovery[0])
    best = max(candidates, key=lambda i: (sum(wdl[i]) / len(wdl[i]), spreads[i], -i))
    return best, [float(x) for x in discovery[best]]


def paired_delta(view, baseline: list[float], candidate: list[float]) -> list[float]:
    margin = float(view.scores[view.player] - view.scores[1 - view.player])
    b = margin_values(view, baseline)
    c = margin_values(view, candidate)
    return [x - y for x, y in zip(c, b)]


def mean_ci(values: list[float]) -> tuple[float, float, float]:
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / max(1, len(values) - 1)
    se = math.sqrt(variance / len(values))
    return mean, mean - 1.96 * se, mean + 1.96 * se


def bootstrap_position_means(rows: list[dict], stratum: str, key: str, seed: int) -> list[float]:
    values = [float(r[key]) for r in rows if r["stratum"] == stratum and r["split"] == "heldout"]
    rng = random.Random(seed)
    reps = []
    for _ in range(20_000):
        reps.append(sum(rng.choice(values) for _ in values) / len(values))
    reps.sort()
    return [reps[int(.025 * len(reps))], reps[int(.975 * len(reps))]]


def create_freeze() -> dict:
    if any(path.exists() for path in (FREEZE, PILOT, PROGRESS, SUMMARY, STOP)):
        raise RuntimeError("M1101 output collision; refusing to replace a frozen route")
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    paths = [
        Path(__file__), ROOT / "scripts" / "m1101_freeze_selective_views.py",
        ROOT / "scrabble_engine" / "agents.py", ROOT / "scrabble_engine" / "native_bridge.py",
        ROOT / "scrabble_engine" / "moves.py", ROOT / "scrabble_engine" / "evaluate.py",
        ROOT / "scrabble_engine" / "search_sampling.py", ROOT / "scrabble_engine" / "m692_public_data.py",
        ROOT / "scrabble_native" / "src" / "search.rs", ROOT / "scrabble_native" / "src" / "lib.rs",
        PREREG, FROZEN, EXP / "M1094_panel_panel_summary.json", EXP / "M1094_independent_audit.json",
    ]
    paths += [EXP / row["source_trace"] for row in frozen["positions"]]
    native_path = Path(__import__("scrabble_native").__file__).resolve()
    paths.append(native_path)
    files = {str(path.relative_to(REPO)).replace("\\", "/"):
             {"sha256": sha(path), "bytes": path.stat().st_size} for path in paths}
    result = {"experiment_id": "M1101", "status": "SOURCE_AND_VIEWS_FROZEN_BEFORE_WORLD_EVALUATION",
              "preregistration_sha256": sha(PREREG), "positions_sha256": sha(FROZEN),
              "files": files, "world_seed_base": ROLLOUT_SEED_BASE,
              "discovery_worlds": DISCOVERY_N, "gate_worlds": GATE_N,
              "evaluation_worlds": EVAL_N, "discovery_depth": 4, "gate_depth": 4,
              "evaluation_depth": 6, "gate_inner_select_equity": True,
              "evaluation_inner_select_equity": True,
              "native_extension": str(native_path.relative_to(REPO)).replace("\\", "/")}
    FREEZE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def verify_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "SOURCE_AND_VIEWS_FROZEN_BEFORE_WORLD_EVALUATION":
        raise RuntimeError("M1101 source freeze missing or invalid")
    if sha(FROZEN) != freeze["positions_sha256"] or sha(PREREG) != freeze["preregistration_sha256"]:
        raise RuntimeError("M1101 preregistration or public views changed after freeze")
    for rel, spec in freeze["files"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != spec["bytes"] or sha(path) != spec["sha256"]:
            raise RuntimeError(f"M1101 frozen input changed: {rel}")
    return freeze


def preflight() -> dict:
    if not FREEZE.exists() or any(p.exists() for p in (PILOT, PROGRESS, SUMMARY, STOP)):
        raise RuntimeError("M1101 freeze missing or preflight output collision")
    verify_freeze()
    import scrabble_native
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    positions = json.loads(FROZEN.read_text(encoding="utf-8"))["positions"]
    position = positions[0]
    view = deserialize_view(position["public_view"], lexicon)
    roots = position["roots"][:2]
    started = time.perf_counter()
    worlds, states = make_worlds(view, PREFLIGHT_SEED, 2)
    discovery = native_matrix(scrabble_native, view, roots, worlds, states, 4, False)
    equity = native_matrix(scrabble_native, view, roots, worlds, states, 6, True)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if len(discovery) != 2 or any(len(row) != 2 for row in discovery + equity):
        raise RuntimeError("M1101 native matrix shape mismatch")
    if not all(math.isfinite(float(v)) for row in discovery + equity for v in row):
        raise RuntimeError("M1101 native matrix contains nonfinite values")
    legal = {move.placement_key() for move in generate_plays(view.board, view.rack, lexicon)}
    if any(python_key(root["key"]) not in legal for root in roots):
        raise RuntimeError("M1101 frozen candidate root is not legal")
    result = {"experiment_id": "M1101", "status": "PASS", "seedless_only": True,
              "world_seed": PREFLIGHT_SEED, "positions": len(positions),
              "rollout_depth4_max_score_api": True, "rollout_depth6_static_equity_reply_api": True,
              "paired_world_matrix_finite": True, "candidate_legality": True,
              "two_world_preflight_wall_ms": elapsed_ms,
              "selection_worlds": DISCOVERY_N, "gate_worlds": GATE_N,
              "evaluation_worlds": EVAL_N, "source_freeze_sha256": sha(FREEZE)}
    PILOT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def evaluate_position(position: dict, lexicon, native) -> dict:
    view = deserialize_view(position["public_view"], lexicon)
    roots = position["roots"]
    champ_idx = next(i for i, root in enumerate(roots) if root["key"] == position["champion_action_key"])
    seed = ROLLOUT_SEED_BASE + 10_000 * int(position["position_id"][-2:]) + (
        5_000 if position["stratum"] == "control" else 0)
    started = time.perf_counter()
    discovery_worlds, discovery_states = make_worlds(view, seed + 10, DISCOVERY_N)
    discovery = native_matrix(native, view, roots, discovery_worlds, discovery_states, 4, False)
    challenger_idx, _ = select_challenger(position, discovery, view)
    if challenger_idx == champ_idx:
        challenger_idx = None
    gate = {"activated": False, "mean_delta": 0.0, "lower95": 0.0, "upper95": 0.0}
    if challenger_idx is not None:
        pair = [roots[champ_idx], roots[challenger_idx]]
        gate_worlds, gate_states = make_worlds(view, seed + 2_000, GATE_N)
        gate_matrix = native_matrix(native, view, pair, gate_worlds, gate_states, 4, True)
        diffs = paired_delta(view, gate_matrix[0], gate_matrix[1])
        mean, lower, upper = mean_ci(diffs)
        gate = {"activated": lower > 0.0, "mean_delta": mean,
                "lower95": lower, "upper95": upper}
    selected_idx = challenger_idx if challenger_idx is not None and gate["activated"] else champ_idx
    eval_worlds, eval_states = make_worlds(view, seed + 5_000, EVAL_N)
    eval_pair = [roots[champ_idx], roots[selected_idx]]
    evaluation = native_matrix(native, view, eval_pair, eval_worlds, eval_states, 6, True)
    deltas = paired_delta(view, evaluation[0], evaluation[1])
    margin = float(view.scores[view.player] - view.scores[1 - view.player])
    spread_delta = [evaluation[1][i] - evaluation[0][i] for i in range(EVAL_N)]
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    return {
        "position_id": position["position_id"], "split": position["split"],
        "stratum": position["stratum"], "cluster_seed": position["cluster_seed"],
        "champion_action": roots[champ_idx]["notation"],
        "challenger_action": None if challenger_idx is None else roots[challenger_idx]["notation"],
        "selected_action": roots[selected_idx]["notation"],
        "action_changed": selected_idx != champ_idx,
        "gate": gate, "heldout_mean_wd_delta": sum(deltas) / EVAL_N,
        "heldout_mean_spread_delta": sum(spread_delta) / EVAL_N,
        "heldout_wd_delta_ci95": list(mean_ci(deltas)[1:]),
        "heldout_spread_delta_ci95": list(mean_ci(spread_delta)[1:]),
        "heldout_worlds": EVAL_N, "discovery_worlds": DISCOVERY_N,
        "gate_worlds": GATE_N if challenger_idx is not None else 0,
        "end_to_end_reference_wall_ms": elapsed_ms,
        "model_limit": "six-ply greedy own max-score play against static-equity opponent replies; not full-game calibrated",
    }


def run() -> dict:
    if any(p.exists() for p in (PROGRESS, SUMMARY, STOP)):
        raise RuntimeError("M1101 evaluation artifacts already exist; never resume/reuse worlds")
    freeze = verify_freeze()
    pilot = json.loads(PILOT.read_text(encoding="utf-8"))
    if pilot.get("status") != "PASS" or not pilot.get("seedless_only"):
        raise RuntimeError("M1101 seedless preflight not passed")
    import scrabble_native
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    positions = json.loads(FROZEN.read_text(encoding="utf-8"))["positions"]
    started = time.perf_counter()
    try:
        for index, position in enumerate(positions, 1):
            result = evaluate_position(position, lexicon, scrabble_native)
            if not math.isfinite(result["heldout_mean_wd_delta"]):
                raise RuntimeError("nonfinite M1101 position outcome")
            with PROGRESS.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"completed_positions": index, "result": result},
                                        sort_keys=True, allow_nan=False) + "\n")
                stream.flush()
                import os
                os.fsync(stream.fileno())
            print(json.dumps({"completed": index, "position_id": result["position_id"],
                              "gate": result["gate"]["activated"],
                              "wd_delta": result["heldout_mean_wd_delta"],
                              "wall_ms": round(result["end_to_end_reference_wall_ms"], 1)}, sort_keys=True),
                  flush=True)
        rows = [json.loads(line)["result"] for line in PROGRESS.read_text(encoding="utf-8").splitlines()]
        if len(rows) != 12 or len({r["cluster_seed"] for r in rows}) != 12:
            raise RuntimeError("M1101 coverage mismatch")
        held_loss = [r for r in rows if r["split"] == "heldout" and r["stratum"] == "loss"]
        held_control = [r for r in rows if r["split"] == "heldout" and r["stratum"] == "control"]
        loss_positive = sum(r["heldout_mean_wd_delta"] > 0 for r in held_loss)
        loss_mean = sum(r["heldout_mean_wd_delta"] for r in held_loss) / len(held_loss)
        control_mean = sum(r["heldout_mean_wd_delta"] for r in held_control) / len(held_control)
        loss_ci = bootstrap_position_means(rows, "loss", "heldout_mean_wd_delta", 110110999)
        control_ci = bootstrap_position_means(rows, "control", "heldout_mean_wd_delta", 110111999)
        gates = {"heldout_loss_mean_positive": loss_mean > 0,
                 "heldout_loss_positive_on_at_least_two_of_three": loss_positive >= 2,
                 "heldout_control_mean_nonnegative": control_mean >= 0.0}
        passed = all(gates.values())
        summary = {
            "experiment_id": "M1101", "status": "SCREEN_PASS" if passed else "SCREEN_FAILED",
            "source_freeze_sha256": sha(FREEZE), "preflight_sha256": sha(PILOT),
            "position_manifest_sha256": sha(FROZEN), "all_positions_complete": True,
            "all_actions_legal": True, "fresh_worlds_only": True,
            "heldout_loss_mean_wd_delta": loss_mean, "heldout_loss_positive_positions": loss_positive,
            "heldout_loss_positions": len(held_loss), "heldout_loss_cluster_bootstrap_ci95": loss_ci,
            "heldout_control_mean_wd_delta": control_mean,
            "heldout_control_cluster_bootstrap_ci95": control_ci,
            "heldout_action_changes": sum(r["action_changed"] for r in rows if r["split"] == "heldout"),
            "heldout_gate_activations": sum(r["gate"]["activated"] for r in rows if r["split"] == "heldout"),
            "heldout_positions": len(held_loss) + len(held_control),
            "total_end_to_end_reference_wall_ms": sum(r["end_to_end_reference_wall_ms"] for r in rows),
            "max_position_wall_ms": max(r["end_to_end_reference_wall_ms"] for r in rows),
            "gates": gates, "position_results": rows,
            "interpretation_limit": "Outcome-stratified public-view four/six-ply model diagnostic; not competitive strength.",
        }
        SUMMARY.write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        return summary
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment_id": "M1101", "status": "INTEGRITY_STOP",
                                    "completed_positions": (len(PROGRESS.read_text(encoding="utf-8").splitlines())
                                                             if PROGRESS.exists() else 0),
                                    "error_type": type(exc).__name__, "error": str(exc),
                                    "source_freeze_sha256": sha(FREEZE)},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise


def main() -> None:
    if "--freeze" in sys.argv:
        print(json.dumps(create_freeze(), sort_keys=True))
    elif "--preflight" in sys.argv:
        print(json.dumps(preflight(), sort_keys=True))
    else:
        print(json.dumps(run(), sort_keys=True))


if __name__ == "__main__":
    main()
