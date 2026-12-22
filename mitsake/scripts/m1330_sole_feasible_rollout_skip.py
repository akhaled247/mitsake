"""Matched exact-parity and latency screen for the sole-feasible-root skip."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1330_sole_feasible_rollout_skip_preregistration.md"
OUTPUT = EXP / "M1330_sole_feasible_rollout_skip_results.json"
SEEDS = tuple(range(13300001, 13300041))
DECISION_MS = 2000.0

sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def collect_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return seed, ply, view
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def agent(seed: int, skip: bool) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        exact_endgame=False,
        reject_score_sacrifice_override=True,
        skip_sole_feasible_guard=skip,
        total_decision_deadline_ms=DECISION_MS,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def call(view, seed: int, skip: bool) -> dict:
    search = agent(seed, skip)
    cpu0 = time.process_time()
    wall0 = time.perf_counter()
    move = search.choose(view)
    wall_ms = (time.perf_counter() - wall0) * 1000.0
    cpu_ms = (time.process_time() - cpu0) * 1000.0
    stats = search.last_stats
    return {
        "move": move,
        "rng_state": search.rng.getstate(),
        "simulations": int(stats.simulations) if stats is not None else -1,
        "native_ms": float(stats.native_search_call_ms) if stats is not None else 0.0,
        "wall_ms": wall_ms,
        "cpu_ms": cpu_ms,
        "estimates": search.last_native_rollout_candidate_estimates,
        "selected_index": search.last_native_rollout_selected_index,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    if not PREREG.is_file():
        raise RuntimeError("M1330 preregistration missing")
    import scrabble_native

    source_files = (
        Path(__file__).resolve(), PREREG,
        ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/native_bridge.py",
        REPO / "mitsake/scrabble_native/src/lib.rs",
        REPO / "mitsake/scrabble_native/src/search.rs",
    )
    source_freeze = {
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
            capture_output=True, text=True,
        ).stdout.strip(),
        "source_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in source_files},
        "native_extension_sha256": digest(Path(scrabble_native.__file__).resolve()),
    }
    lexicon = get_cached_lexicon(default_lexicon_path())
    os.environ["SCRABBLE_ENGINE"] = "rust"
    if len(sys.argv) > 1 and sys.argv[1] == "--smoke":
        checks = []
        for seed in (13309991, 13309992):
            root = collect_root(seed, lexicon)
            if root is None:
                raise RuntimeError("out-of-cohort M1330 smoke root collection failed")
            root_seed, ply, view = root
            search_seed = root_seed * 101 + ply
            control = call(view, search_seed, False)
            treatment = call(view, search_seed, True)
            if control["move"].placement_key() != treatment["move"].placement_key():
                raise RuntimeError("out-of-cohort smoke action mismatch")
            if control["rng_state"] != treatment["rng_state"]:
                raise RuntimeError("out-of-cohort smoke RNG mismatch")
            scores = [int(score) for score, _ in control["estimates"]]
            sole = bool(scores) and sum(score >= scores[0] for score in scores) == 1
            if sole and treatment["simulations"] != 0:
                raise RuntimeError("out-of-cohort sole-feasible smoke did not skip")
            if not sole and treatment["simulations"] != control["simulations"]:
                raise RuntimeError("out-of-cohort fallback smoke changed rollout work")
            checks.append({"sole_feasible": sole, "parity": True})
        print(json.dumps({"out_of_cohort_smoke_passed": True, "checks": checks}, indent=2))
        return 0
    rows = []
    started = time.perf_counter()
    for seed in SEEDS:
        root = collect_root(seed, lexicon)
        if root is None:
            raise RuntimeError("fresh M1330 public root collection failed")
        root_seed, ply, view = root
        search_seed = root_seed * 101 + ply
        control_first = seed % 2 == 0
        if control_first:
            control = call(view, search_seed, False)
            treatment = call(view, search_seed, True)
        else:
            treatment = call(view, search_seed, True)
            control = call(view, search_seed, False)
        if control["move"] is None or treatment["move"] is None:
            raise RuntimeError("native search returned no legal root")
        if control["simulations"] != 24 or len(control["estimates"]) != 6:
            raise RuntimeError("control did not complete all six independent roots")
        scores = [int(score) for score, _ in control["estimates"]]
        feasible = sum(score >= scores[0] for score in scores)
        sole_feasible = feasible == 1
        if control["move"].placement_key() != treatment["move"].placement_key():
            raise RuntimeError("fast path changed the selected root action")
        if control["rng_state"] != treatment["rng_state"]:
            raise RuntimeError("fast path changed post-decision RNG state")
        if sole_feasible:
            if treatment["simulations"] != 0 or treatment["selected_index"] != 0:
                raise RuntimeError("sole-feasible treatment did not skip all rollouts")
            if treatment["estimates"]:
                raise RuntimeError("fast path unexpectedly reported rollout estimates")
        elif treatment["simulations"] != control["simulations"]:
            raise RuntimeError("unsupported root did not fall through to ordinary search")
        rows.append({
            "seed": root_seed,
            "sole_feasible": sole_feasible,
            "control_native_ms": control["native_ms"],
            "treatment_native_ms": treatment["native_ms"],
            "control_wall_ms": control["wall_ms"],
            "treatment_wall_ms": treatment["wall_ms"],
            "control_cpu_ms": control["cpu_ms"],
            "treatment_cpu_ms": treatment["cpu_ms"],
            "control_trials": control["simulations"],
            "treatment_trials": treatment["simulations"],
        })
    eligible = [row for row in rows if row["sole_feasible"]]
    savings = [row["control_native_ms"] - row["treatment_native_ms"] for row in eligible]
    mean_savings = sum(savings) / len(savings) if savings else None
    result = {
        "experiment": "M1330",
        "source_freeze": source_freeze,
        "roots": len(rows),
        "sole_feasible_roots": len(eligible),
        "all_action_and_rng_pairs_identical": True,
        "all_control_roots_completed_24_trials": True,
        "all_treatment_eligible_roots_zero_trials": all(row["treatment_trials"] == 0 for row in eligible),
        "mean_native_ms_saved_eligible": mean_savings,
        "median_native_ms_saved_eligible": sorted(savings)[len(savings) // 2] if savings else None,
        "mean_wall_ms_saved_eligible": (
            sum(row["control_wall_ms"] - row["treatment_wall_ms"] for row in eligible) / len(eligible)
            if eligible else None
        ),
        "mean_cpu_ms_saved_eligible": (
            sum(row["control_cpu_ms"] - row["treatment_cpu_ms"] for row in eligible) / len(eligible)
            if eligible else None
        ),
        "retain_opt_in_gate_passed": len(eligible) >= 10 and mean_savings is not None and mean_savings >= 10.0,
        "root_numeric_records": rows,
        "elapsed_seconds": time.perf_counter() - started,
        "strength_inference": False,
        "move_identities_or_hidden_information_written": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "root_numeric_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
