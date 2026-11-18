"""Evaluate M655's preregistered fixed-per-game cap-meter resource screen."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

import scrabble_native
from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.game_search_budget import GameSearchBudget
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.tiles import Tile


VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = VAULT / "M-655_retry1_local_root_cohort.json"
CODE_FREEZE = VAULT / "M-655_retry1_implementation_freeze_v2.json"
ROOT_FREEZE = VAULT / "M-655_retry1_root_freeze_v2.json"
OUTPUT = VAULT / "M-655_retry1_resource_screen.json"
BASE_MS = 1200.0
HARD_CAP_MS = 6000.0


def verify_freezes() -> tuple[dict, dict]:
    source_freeze = json.loads(CODE_FREEZE.read_text(encoding="utf-8"))
    for item in source_freeze["files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise RuntimeError(f"M655 implementation freeze mismatch: {path}")
    root_freeze = json.loads(ROOT_FREEZE.read_text(encoding="utf-8"))
    if root_freeze.get("implementation_freeze_sha256") != hashlib.sha256(CODE_FREEZE.read_bytes()).hexdigest():
        raise RuntimeError("M655 root freeze references a different implementation freeze")
    if root_freeze.get("root_count") != 40 or len(root_freeze.get("audited_roots", [])) != 40:
        raise RuntimeError("M655 root freeze does not certify 40 audited roots")
    if hashlib.sha256(COHORT.read_bytes()).hexdigest() != root_freeze["inputs"][0]["sha256"]:
        raise RuntimeError("M655 cohort hash mismatch")
    lexicon_path = Path(default_lexicon_path()).resolve()
    if hashlib.sha256(lexicon_path.read_bytes()).hexdigest() != root_freeze["inputs"][1]["sha256"]:
        raise RuntimeError("M655 NWL23 lexicon hash mismatch")
    if Path(scrabble_native.__file__).resolve() != Path(source_freeze["files"][-1]["path"]).resolve():
        raise RuntimeError("M655 native extension path changed")
    return root_freeze, json.loads(COHORT.read_text(encoding="utf-8"))


def to_view(root: dict, lexicon) -> PublicView:
    board = Board()
    for row, line in enumerate(root["board"]):
        for col, token in enumerate(line):
            if token is not None:
                tile = Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
                board.grid[row][col] = tile
    board.sync_placed_count()
    rack = tuple(Tile("?", True) if token == "?" else Tile(token.upper(), token.islower()) for token in root["rack"])
    return PublicView(
        board=board,
        rack=rack,
        unseen=Counter({letter: int(count) for letter, count in root["unseen"].items()}),
        opponent_rack_size=int(root["opponent_rack_size"]),
        bag_count=int(root["bag_count"]),
        scores=tuple(root["scores"]),
        player=int(root["player"]),
        lexicon=lexicon,
        endgame_mode=root["endgame_mode"],
        consecutive_zeros=int(root["consecutive_zeros"]),
    )


def evaluate_group(group: dict, lexicon, treatment: bool) -> dict:
    seed = int(group["seed"])
    ledger = GameSearchBudget(BASE_MS, HARD_CAP_MS)
    rows = []
    for index, root in enumerate(group["roots"]):
        # Fresh per-root RNG state gives both arms the same starting stream and
        # prevents the treatment's extra trials from shifting the next root.
        agent = SearchAgent(
            seed=seed * 10 + index,
            candidates=12,
            trials=8,
            exact_endgame=False,
            rollout_depth=2,
            rollout_depth_ms_cap=BASE_MS,
            candidate_pool="equity_score_union",
            isolated_trial_sampling=False,
        )
        if not agent._rust_rollout_eligible():
            raise RuntimeError("M655 requires native Rust depth-2 search")
        before_balance = ledger.balance_ms
        ticket = ledger.begin_decision()
        if treatment:
            requested_cap = ticket.cap_ms
            capfill = before_balance > 0.0
            agent.rollout_depth_ms_cap = requested_cap
            agent.candidate_pool = "equity_score_union_capfill" if capfill else "equity_score_union"
        else:
            requested_cap = BASE_MS
            capfill = False
            agent.rollout_depth_ms_cap = BASE_MS
            agent.candidate_pool = "equity_score_union"
        view = to_view(root, lexicon)
        move = agent.choose(view)
        stats = agent.last_stats
        if stats is None or move is None:
            raise RuntimeError(f"missing search result for seed {seed}, root {index}")
        if stats.native_search_call_ms <= 0.0 or stats.depth2_cap_meter_elapsed_ms <= 0.0:
            raise RuntimeError(f"Rust/cap-meter telemetry absent for seed {seed}, root {index}")
        actual_ms = float(stats.depth2_cap_meter_elapsed_ms)
        balance_after = ledger.finish_decision(actual_ms)
        rows.append({
            "seed": seed,
            "split": group["split"],
            "root_index": index,
            "source_ply": root["source_ply"],
            "requested_cap_ms": requested_cap,
            "effective_cap_ms": stats.depth2_effective_cap_ms,
            "capfill_allocator": capfill,
            "cap_meter_elapsed_ms": actual_ms,
            "balance_before_credit_ms": before_balance,
            "balance_after_charge_ms": balance_after,
            "depth2_cap_hit": stats.depth2_cap_hit,
            "depth2_trials_full": stats.depth2_trials_full,
            "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
            "candidate_visits": list(stats.depth2_candidate_visits),
            "root_movegen_ms": stats.root_movegen_ms,
            "native_search_call_ms": stats.native_search_call_ms,
            "move": str(move),
        })
    ledger.assert_conserved()
    return {
        "seed": seed,
        "split": group["split"],
        "treatment": treatment,
        "rows": rows,
        "decisions": ledger.decisions,
        "credits_ms": ledger.decisions * BASE_MS,
        "charged_cap_meter_ms": ledger.charged_ms,
        "ending_balance_ms": ledger.balance_ms,
        "conserved": abs(ledger.charged_ms + ledger.balance_ms - ledger.decisions * BASE_MS) <= 1e-7,
    }


def main() -> None:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    root_freeze, cohort = verify_freezes()
    lexicon_path = Path(default_lexicon_path()).resolve()
    lexicon = get_cached_lexicon(str(lexicon_path))
    results = []
    for group in cohort["groups"]:
        if group["split"] != "heldout":
            continue
        results.append({
            "seed": group["seed"],
            "control": evaluate_group(group, lexicon, False),
            "treatment": evaluate_group(group, lexicon, True),
        })
    if len(results) != 5:
        raise RuntimeError(f"expected five held-out groups, found {len(results)}")
    payload = {
        "experiment_id": "M-655-retry1",
        "scope": "local exogenous-root resource screen; no strength inference",
        "implementation_freeze_sha256": hashlib.sha256(CODE_FREEZE.read_bytes()).hexdigest(),
        "root_freeze_sha256": hashlib.sha256(ROOT_FREEZE.read_bytes()).hexdigest(),
        "candidate_count": 12,
        "requested_trials": 8,
        "base_credit_ms": BASE_MS,
        "hard_cap_ms": HARD_CAP_MS,
        "results": results,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    control_trials = sum(row["depth2_trials_full"] for group in results for row in group["control"]["rows"])
    treatment_trials = sum(row["depth2_trials_full"] for group in results for row in group["treatment"]["rows"])
    print(json.dumps({
        "output": str(OUTPUT.relative_to(ROOT)),
        "heldout_games": len(results),
        "heldout_roots": sum(len(group["treatment"]["rows"]) for group in results),
        "control_full_trials": control_trials,
        "treatment_full_trials": treatment_trials,
        "trial_ratio": treatment_trials / control_trials if control_trials else None,
        "all_ledgers_conserved": all(
            arm["conserved"] for group in results for arm in (group["control"], group["treatment"])
        ),
        "treatment_sequences_nonnegative": all(group["treatment"]["ending_balance_ms"] >= -1e-7 for group in results),
    }, indent=2))


if __name__ == "__main__":
    main()
