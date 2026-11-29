"""One-shot first-turn transfer diagnostic for the frozen M832 allocator."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
MITSAKE = REPO / "mitsake"
sys.path.insert(0, str(EXP))
import m828_real_position_crossfit as capture  # noqa: E402
import m831_blank_stratified_sampling as strata  # noqa: E402
import m833_adaptive_strata_fresh_root_v03 as estimators  # noqa: E402

PREREG = EXP / "M-834_opening_adaptive_strata_preregistration.md"
SLATE = EXP / "M-834_research_slate.md"
AMENDMENT = EXP / "M-834_amendment02.md"
FREEZE = EXP / "M-834_source_freeze_v03.json"
POSITIONS = EXP / "M-834_positions_v03.json"
PROGRESS = EXP / "M-834_progress_v03.jsonl"
RESULT = EXP / "M-834_results_v03.json"
TELEMETRY = EXP / "M-834_run_telemetry_v03.json"
STOP = EXP / "M-834_stop_v03.json"
MANIFEST = EXP / "M-834_manifest_v03.json"
SEEDS = range(8340301, 8340401)
ROOT_COUNT = 8
CAP_TOTAL, CAP_ROOT = 3600.0, 500.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def atomic(path: Path, value) -> None:
    temp = path.with_name(path.name + f".{__import__('os').getpid()}.tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_CAPTURE" or digest != canonical(body):
        raise RuntimeError("M834 source freeze invalid")
    for item in frozen["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen input changed: {item['path']}")
    prior = json.loads((EXP / "M-832_results.json").read_text(encoding="utf-8"))
    if not prior.get("registered_gate_pass"):
        raise RuntimeError("M832 synthetic gate not passed")
    return frozen


class OpeningCapture:
    def __init__(self, game, seed):
        self.game, self.seed, self.row = game, seed, None

    def choose(self, view):
        if self.row is None and len(self.game.history) == 0 and len(view.rack) == 7 \
                and int(view.opponent_rack_size) == 7 and int(view.bag_count) >= 70 \
                and int(view.unseen.get("?", 0)) == 2:
            from scrabble_engine.moves import generate_plays
            legal = generate_plays(view.board, view.rack, view.lexicon)
            if len(legal) >= 12:
                player = int(view.player)
                rack_sizes = [0, 0]
                rack_sizes[player], rack_sizes[1 - player] = len(view.rack), int(view.opponent_rack_size)
                self.row = {
                    "seed": self.seed, "turn_index": 0, "player": player,
                    "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if c is None else c.token() for c in line)
                                      for line in view.board.grid],
                    "acting_rack_before": sorted(t.token() for t in view.rack),
                    "rack_sizes_before": rack_sizes, "bag_count_before": int(view.bag_count),
                    "legal_move_count": len(legal), "branch_band": capture.band(len(legal)),
                    "public_unseen_before": dict(sorted(view.unseen.items())),
                    "public_history": [],
                }
        from scrabble_engine.agents import RandomAgent
        if not hasattr(self, "delegates"):
            self.delegates = [RandomAgent(seed=self.seed * 2 + seat, mode="plays")
                              for seat in range(2)]
        return self.delegates[int(view.player)].choose(view)


def collect(lexicon):
    from scrabble_engine.game import Game, play_match
    roots, attempted = [], []
    for seed in SEEDS:
        agent = OpeningCapture(Game.new(lexicon, seed=seed), seed)
        game = agent.game
        play_match(game, lambda _player: agent, max_turns=120)
        if not game.over:
            raise RuntimeError(f"capture game {seed} did not terminate")
        game.assert_tile_invariant()
        row = agent.row
        accepted = row is not None
        if accepted:
            roots.append(row)
        attempted.append({"seed": seed, "terminal": True, "plies": len(game.history),
                          "eligible": row is not None, "accepted": accepted})
        if len(roots) == ROOT_COUNT:
            break
    return {"status": "CAPTURED" if len(roots) == ROOT_COUNT else "CAPTURE_SHORTFALL",
            "seed_frame": [SEEDS.start, SEEDS.stop - 1], "games_attempted": attempted,
            "root_count": len(roots), "roots": roots}


def preflight():
    stats = estimators.preflight()
    bag = strata.tile_bag()
    probs = strata.exact_stratum_probabilities(bag, 7)
    if set(probs) != {0, 1, 2} or abs(sum(probs.values()) - 1.0) > 1e-12:
        raise AssertionError("full unseen standard bag must expose all three blank strata")
    return {"status": "PASS", "selector_and_budget": stats,
            "full_bag_blank_probabilities": {str(h): p for h, p in probs.items()}}


def run():
    started = time.monotonic()
    outputs = (POSITIONS, PROGRESS, RESULT, TELEMETRY, STOP, MANIFEST)
    if any(path.exists() for path in outputs):
        raise FileExistsError("M834 artifact exists; refusing rerun/overwrite")
    verify_freeze()
    pre = preflight()
    capture.check_exact_moments()
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_values
    from m377_paired_sequential_move_identification import _placements_key

    lexpath = MITSAKE / "lexicons" / "nwl23.txt"
    lexicon = get_cached_lexicon(str(lexpath))
    cohort = collect(lexicon)
    atomic(POSITIONS, cohort)
    if cohort["status"] != "CAPTURED":
        result = {"experiment": "M834", "status": "CAPTURE_SHORTFALL",
                  "root_count": cohort["root_count"], "games_attempted": len(cohort["games_attempted"]),
                  "preflight": pre, "elapsed_seconds": time.monotonic() - started,
                  "interpretation": "capture feasibility only; no value outcomes or strength inference"}
        atomic(RESULT, result)
        atomic(TELEMETRY, {"experiment": "M834", "elapsed_seconds": time.monotonic() - started,
                           "hard_cap_seconds": CAP_TOTAL, "status": "CAPTURE_SHORTFALL"})
        files = [PREREG, AMENDMENT, SLATE, FREEZE, POSITIONS, RESULT, TELEMETRY, Path(__file__).resolve()]
        atomic(MANIFEST, {"experiment": "M834", "files": [
            {"path": str(p.relative_to(REPO)), "bytes": p.stat().st_size, "sha256": sha(p)}
            for p in files], "generated_after_run": True})
        return result

    root_results = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for root_index, position in enumerate(cohort["roots"]):
            root_started = time.monotonic()
            if time.monotonic() - started >= CAP_TOTAL:
                raise TimeoutError("M834 total cap reached before root")
            if position["turn_index"] != 0 or position["bag_count_before"] < 70 \
                    or sum(position["public_unseen_before"].values()) != 93 \
                    or position["public_unseen_before"].get("?", 0) != 2:
                raise RuntimeError("captured root does not satisfy opening public-state criteria")
            view, candidates, unseen, opp_size = capture.root_context(position, lexicon)
            probs, queues, reference_indices, worlds = estimators.make_worlds(
                unseen, opp_size, int.from_bytes(hashlib.sha256(
                    f"M834:{position['seed']}:{position['player']}".encode()).digest()[:8], "little"))
            if set(probs) != {0, 1, 2} or abs(sum(probs.values()) - 1.0) > 1e-12:
                raise RuntimeError("root does not have all registered blank strata")
            if len(candidates) != 12 or len({_placements_key(m) for m in candidates}) != 12:
                raise RuntimeError("candidate support is not 12 unique actions")
            before = serialize_view(view)
            matrix = native_diagnostic_depth2_trial_values(view, candidates, worlds,
                                                            transition="legal_state")
            if serialize_view(view) != before:
                raise RuntimeError("public root mutated during diagnostic evaluation")
            if len(matrix) != 12 or any(len(row) != len(worlds) for row in matrix):
                raise RuntimeError("native batch returned wrong value matrix shape")
            if any(not math.isfinite(value) for row in matrix for value in row):
                raise RuntimeError("native batch returned non-finite values")
            reference = [sum(matrix[a][idx] for idx in reference_indices) / len(reference_indices)
                         for a in range(12)]
            replicates = []
            for rep in range(estimators.REPLICATES):
                fixed_est, fixed_counts = estimators.estimate_fixed(matrix, queues, probs, rep)
                adaptive_est, adaptive_counts = estimators.estimate_adaptive(matrix, queues, probs, rep)
                replicates.append({"replicate": rep,
                                   "fixed": estimators.score_estimate(fixed_est, reference),
                                   "adaptive": estimators.score_estimate(adaptive_est, reference),
                                   "fixed_counts": {str(h): n for h, n in fixed_counts.items()},
                                   "adaptive_counts": {str(h): n for h, n in adaptive_counts.items()}})
            fixed_mse = sum(r["fixed"]["centered_contrast_mse"] for r in replicates) / len(replicates)
            adaptive_mse = sum(r["adaptive"]["centered_contrast_mse"] for r in replicates) / len(replicates)
            fixed_regret = sum(r["fixed"]["reference_regret"] for r in replicates) / len(replicates)
            adaptive_regret = sum(r["adaptive"]["reference_regret"] for r in replicates) / len(replicates)
            elapsed = time.monotonic() - root_started
            row = {"root_index": root_index, "seed": position["seed"], "turn_index": 0,
                   "player": position["player"], "legal_move_count": position["legal_move_count"],
                   "branch_band": position["branch_band"], "candidate_count": 12,
                   "active_blank_strata": [0, 1, 2],
                   "blank_probabilities": {str(h): p for h, p in probs.items()},
                   "worlds_evaluated": len(worlds), "estimator_worlds_per_arm_replicate": 64,
                   "reference_worlds": len(reference_indices),
                   "fixed_mean_centered_contrast_mse": fixed_mse,
                   "adaptive_mean_centered_contrast_mse": adaptive_mse,
                   "mse_reduction_fraction": (fixed_mse-adaptive_mse)/fixed_mse if fixed_mse else 0.0,
                   "fixed_mean_reference_regret": fixed_regret,
                   "adaptive_mean_reference_regret": adaptive_regret,
                   "adaptive_minus_fixed_regret": adaptive_regret-fixed_regret,
                   "replicates": replicates, "elapsed_seconds": elapsed}
            root_results.append(row)
            progress.write(json.dumps({k:v for k,v in row.items() if k != "replicates"},
                                       sort_keys=True, allow_nan=False) + "\n")
            progress.flush()
            if elapsed > CAP_ROOT:
                raise TimeoutError(f"M834 root {root_index} elapsed {elapsed:.3f}s exceeded {CAP_ROOT}s cap")
            if time.monotonic() - started >= CAP_TOTAL:
                raise TimeoutError("M834 total cap reached after complete root")

    fixed_total = sum(r["fixed_mean_centered_contrast_mse"] for r in root_results)
    adaptive_total = sum(r["adaptive_mean_centered_contrast_mse"] for r in root_results)
    mse_diffs = [r["fixed_mean_centered_contrast_mse"]-r["adaptive_mean_centered_contrast_mse"]
                 for r in root_results]
    improved = sum(x > 0 for x in mse_diffs)
    worse_regret = sum(r["adaptive_minus_fixed_regret"] > 0 for r in root_results)
    reduction = (fixed_total-adaptive_total)/fixed_total if fixed_total else 0.0
    result = {"experiment": "M834", "status": "COMPLETE_OPENING_TRANSFER_DIAGNOSTIC",
              "primary_family": "compute allocation, sampling, and metareasoning",
              "root_count": len(root_results), "replicates_per_root": estimators.REPLICATES,
              "worlds_per_arm": 64, "reference_worlds_per_root": 256,
              "fixed_total_centered_contrast_mse": fixed_total,
              "adaptive_total_centered_contrast_mse": adaptive_total,
              "aggregate_mse_reduction_fraction": reduction,
              "roots_with_lower_adaptive_mse": improved,
              "roots_with_worse_adaptive_reference_regret": worse_regret,
              "adaptive_minus_fixed_root_mse_gain_bootstrap_95": estimators.bootstrap_root_interval(mse_diffs, 83402),
              "registered_gate_pass": reduction >= 0.10 and improved >= 6 and worse_regret <= 3,
              "reference_limit": "256 independent uniform rack worlds per root; noisy Monte Carlo reference",
              "strength_inference": "none; first-turn estimator diagnostic only",
              "preflight": pre, "elapsed_seconds": time.monotonic()-started,
              "roots": root_results}
    atomic(RESULT, result)
    atomic(TELEMETRY, {"experiment":"M834","elapsed_seconds":time.monotonic()-started,
                       "hard_cap_seconds":CAP_TOTAL,"per_root_cap_seconds":CAP_ROOT,
                       "worlds_evaluated_per_root":[r["worlds_evaluated"] for r in root_results]})
    files = [PREREG, AMENDMENT, SLATE, FREEZE, POSITIONS, PROGRESS, RESULT, TELEMETRY, Path(__file__).resolve()]
    atomic(MANIFEST, {"experiment":"M834","files":[
        {"path":str(p.relative_to(REPO)),"bytes":p.stat().st_size,"sha256":sha(p)}
        for p in files],"generated_after_run":True})
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
    except TimeoutError as exc:
        atomic(STOP, {"experiment":"M834","status":"RESOURCE_STOP",
                      "message":str(exc),"hard_cap_seconds":CAP_TOTAL,
                      "per_root_cap_seconds":CAP_ROOT})
        raise
