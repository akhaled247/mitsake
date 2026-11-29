"""M803: common-horizon PEG with exact duplicate-face task aggregation."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
os.environ["SCRABBLE_ENGINE"] = "rust"

import m802_common_horizon_world_round_robin as m802
from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from m797_peg1_shared_tt_pilot import action_key

SEEDS = tuple(range(8030001, 8030009))
CAP_MS = 6000.0
PREREG = VAULT / "M-803_grouped_common_horizon_round_robin_preregistration.md"
FREEZE = VAULT / "M-803_grouped_common_horizon_round_robin_freeze.json"
POSITIONS = VAULT / "M-803_grouped_common_horizon_round_robin_positions.json"
RESULTS = VAULT / "M-803_grouped_common_horizon_round_robin_results.json"
PROGRESS = VAULT / "M-803_grouped_common_horizon_round_robin_progress.jsonl"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite frozen M803 artifact: {path}")
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def run_arm(state_data, lexicon, *, grouped: bool, seed: int) -> dict:
    game = Game.from_dict(copy.deepcopy(state_data), lexicon)
    game.assert_tile_invariant()
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=seed, candidates=12, trials=64, exact_endgame=False,
        rollout_depth=2, rollout_depth_ms_cap=CAP_MS,
        candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
        depth2_peg1_shared_tt=False, depth2_peg1_group_duplicate_draws=grouped,
        depth2_peg1_round_robin_worlds=True,
    )
    cpu0, wall0 = time.process_time(), time.perf_counter()
    move = agent.choose(view)
    wall_ms = 1000 * (time.perf_counter() - wall0)
    cpu_ms = 1000 * (time.process_time() - cpu0)
    if move is None or agent.last_stats is None:
        raise RuntimeError("M803 search returned no move or SearchStats")
    witness = Game.from_dict(copy.deepcopy(state_data), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    s = agent.last_stats
    return {
        "grouped": grouped, "action": action_key(move),
        "wall_ms_observed": wall_ms, "process_cpu_ms": cpu_ms,
        "stats": {
            "depth2_cap_hit": s.depth2_cap_hit,
            "peg1_preendgame_finalists": s.peg1_preendgame_finalists,
            "peg1_preendgame_stage0_ranks": list(s.peg1_preendgame_stage0_ranks),
            "peg1_preendgame_worlds_completed": s.peg1_preendgame_worlds_completed,
            "peg1_preendgame_nodes": s.peg1_preendgame_nodes,
            "peg1_preendgame_fallback": s.peg1_preendgame_fallback,
            "peg1_iterative_tt_max_completed_depth": s.peg1_iterative_tt_max_completed_depth,
        },
        "legal_apply_and_tile_invariant": True,
    }


def main() -> int:
    for p in (FREEZE, POSITIONS, RESULTS, PROGRESS):
        if p.exists():
            raise SystemExit(f"refusing to overwrite frozen M803 artifact: {p}")
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("M803 preregistration missing or Rust engine disabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    lexicon_path = Path(lexicon.path).resolve()
    if args.preflight:
        for grouped in (False, True):
            SearchAgent(
                seed=1, candidates=12, trials=64, exact_endgame=False,
                rollout_depth=2, rollout_depth_ms_cap=CAP_MS,
                candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
                depth2_peg1_shared_tt=False, depth2_peg1_group_duplicate_draws=grouped,
                depth2_peg1_round_robin_worlds=True,
            )
        print(json.dumps({"experiment_id": "M-803", "preflight": "PASS",
                          "python": sys.executable, "rust_engine": rust_engine_enabled(),
                          "games_played": 0, "search_calls": 0,
                          "official_match_seeds_reserved": False}, sort_keys=True))
        return 0

    helper = Path(m802.__file__).resolve()
    sources = (
        Path(__file__).resolve(), PREREG, helper,
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "search_stats.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "game.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "movegen.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "rules.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        lexicon_path,
    )
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in sources}
    write_once(FREEZE, {
        "experiment_id": "M-803", "status": "FROZEN_BEFORE_POSITION_COLLECTION",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_hashes": hashes, "local_position_seeds": list(SEEDS),
        "official_match_seeds_reserved": False, "macondo_invocations": 0,
        "python": sys.version, "python_executable": sys.executable,
        "platform": platform.platform(), "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(lexicon_path),
                    "sha256": hashes[str(lexicon_path.relative_to(ROOT))]},
        "decision_cap_ms": CAP_MS,
        "arms": {"control": {"common_horizon": True, "physical_draws": True},
                 "treatment": {"common_horizon": True, "weighted_grouped_draws": True}},
    })

    m802.SEEDS = SEEDS
    start = time.perf_counter()
    positions, attempts = m802.capture(lexicon)
    write_once(POSITIONS, {
        "experiment_id": "M-803", "status": "POSITIONS_FROZEN_BEFORE_SEARCH",
        "position_count": len(positions), "attempts": attempts,
        "capture_elapsed_seconds": round(time.perf_counter() - start, 3),
        "positions": positions,
    })
    result = {"experiment_id": "M-803", "status": "RUNNING",
              "freeze_sha256": sha256(FREEZE.read_bytes()),
              "positions_sha256": sha256(POSITIONS.read_bytes()),
              "position_count": len(positions), "search_calls": 0,
              "macondo_invocations": 0, "official_match_seeds_reserved": False,
              "position_results": []}
    PROGRESS.write_text("", encoding="utf-8")
    failure = None
    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(positions):
            arms = {}
            order = ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"]
            for arm in order:
                try:
                    arms[arm] = run_arm(row["state"], lexicon,
                                        grouped=(arm == "treatment"), seed=80310000 + index)
                except Exception as exc:
                    failure = {"index": index, "seed": row["seed"], "arm": arm,
                               "error_type": type(exc).__name__, "error": str(exc)}
                    break
                s = arms[arm]["stats"]
                result["search_calls"] += 1
                progress.write(json.dumps({
                    "index": index, "seed": row["seed"], "arm": arm,
                    "common_depth": s["peg1_iterative_tt_max_completed_depth"],
                    "world_mass": s["peg1_preendgame_worlds_completed"],
                    "cap_hit": s["depth2_cap_hit"], "nodes": s["peg1_preendgame_nodes"],
                    "wall_ms": arms[arm]["wall_ms_observed"],
                }, sort_keys=True) + "\n")
                progress.flush()
            result["position_results"].append({
                "index": index, "seed": row["seed"], "descriptor": row["descriptor"],
                "arm_order": order, "arms": arms, "complete_pair": len(arms) == 2,
                "same_finalist_support": len(arms) == 2 and all(
                    arms[a]["stats"]["peg1_preendgame_finalists"] == arms["control"]["stats"]["peg1_preendgame_finalists"]
                    and arms[a]["stats"]["peg1_preendgame_stage0_ranks"] == arms["control"]["stats"]["peg1_preendgame_stage0_ranks"]
                    for a in arms
                ),
            })
            if failure:
                break
    result["failure"] = failure
    pairs = [r for r in result["position_results"] if r["complete_pair"] and r["same_finalist_support"]]
    expected_mass = lambda r: 4 * r["descriptor"]["unseen_count"]
    treatment_depth1 = sum(
        r["arms"]["treatment"]["stats"]["peg1_iterative_tt_max_completed_depth"] >= 1
        and r["arms"]["treatment"]["stats"]["peg1_preendgame_worlds_completed"] == expected_mass(r)
        for r in pairs
    )
    mass_lifts = 0
    full_depth3 = []
    for r in pairs:
        c, t = r["arms"]["control"]["stats"], r["arms"]["treatment"]["stats"]
        if t["peg1_preendgame_worlds_completed"] > c["peg1_preendgame_worlds_completed"] and (
            t["peg1_preendgame_worlds_completed"] >= 1.25 * c["peg1_preendgame_worlds_completed"]
        ):
            mass_lifts += 1
        if (c["peg1_iterative_tt_max_completed_depth"] == 3
                and t["peg1_iterative_tt_max_completed_depth"] == 3
                and c["peg1_preendgame_worlds_completed"] == expected_mass(r)
                and t["peg1_preendgame_worlds_completed"] == expected_mass(r)):
            full_depth3.append(r)
    criteria = {
        "treatment_common_depth1_full_mass_at_least_six": treatment_depth1 >= 6,
        "at_least_25_percent_more_completed_mass_on_six_pairs": mass_lifts >= 6,
        "same_finalist_support_at_least_six_pairs": len(pairs) >= 6,
        "full_depth3_values_actions_match_when_both_complete": all(
            r["arms"]["control"]["action"] == r["arms"]["treatment"]["action"] for r in full_depth3
        ),
    }
    result["mechanism_summary"] = {
        "paired_same_support_positions": len(pairs),
        "treatment_full_common_depth1_positions": treatment_depth1,
        "positions_with_25pct_mass_lift": mass_lifts,
        "full_depth3_pairs": len(full_depth3), "criteria": criteria,
    }
    result["status"] = "MECHANISM_GATE_PASS" if all(criteria.values()) else (
        "IMPLEMENTATION_OR_ENVIRONMENT_FAILURE" if failure else "MECHANISM_GATE_FAIL"
    )
    write_once(RESULTS, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
