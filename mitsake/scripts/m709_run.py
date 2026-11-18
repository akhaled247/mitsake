"""Run one preregistered M709 split with a physical-index rack oracle."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m709_one_reply import M709ResourceLimit, analyze_public_view_one_reply
from scrabble_engine.moves import tie_key
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.tiles import Tile


EXPERIMENTS = AI_VAULT_ROOT / "experiments"
COHORT = EXPERIMENTS / "M-709_public_cohort.json"
COHORT_FREEZE = EXPERIMENTS / "M-709_cohort_freeze.json"


def tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def view_from_row(row, lexicon):
    board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                board.place(r, c, tile(token))
    return PublicView(
        board=board,
        rack=tuple(tile(token) for token in row["rack"]),
        unseen=Counter(row["unseen"]),
        opponent_rack_size=row["opponent_rack_size"],
        bag_count=row["bag_count"],
        scores=tuple(row["scores"]),
        player=row["player"],
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=row["consecutive_zeros"],
    )


def move_id(move):
    return tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))


def physical_index_world_counts(unseen, rack_size):
    physical = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    counts = Counter(
        tuple(sorted(physical[index] for index in indices))
        for indices in itertools.combinations(range(len(physical)), rack_size)
    )
    denominator = math.comb(len(physical), rack_size)
    return {rack: count / denominator for rack, count in counts.items()}


def oracle_root_value(view, action, world_probabilities, deadline, counter):
    after = view.board.copy()
    for placement in action.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    expected_reply = 0.0
    for rack_tokens, probability in world_probabilities.items():
        if time.monotonic() >= deadline:
            raise TimeoutError("M709 independent oracle exceeded per-root cap")
        rack = [tile(token) for token in rack_tokens]
        replies = native_list_plays(after, rack, view.lexicon)
        counter["reply_expansions"] += len(replies)
        if counter["reply_expansions"] > 100_000:
            raise OverflowError("M709 independent oracle exceeded expansion cap")
        expected_reply += probability * max((move.score for move in replies), default=0)
    current_spread = view.scores[view.player] - view.scores[1 - view.player]
    return current_spread + action.score - expected_reply


def evaluate_row(row, lexicon):
    view = view_from_row(row, lexicon)
    started = time.monotonic()
    try:
        analysis = analyze_public_view_one_reply(
            view, max_seconds=20.0, max_expansions=100_000
        )
    except M709ResourceLimit as exc:
        return {
            "source_seed": row["source_seed"], "turn_index": row["turn_index"],
            "status": "resource_limit", "reason": str(exc),
            "elapsed_seconds": exc.elapsed, "world_reply_expansions": exc.expansions,
        }
    deadline = started + 20.0
    oracle_counts = {"reply_expansions": 0}
    physical_worlds = physical_index_world_counts(view.unseen, view.opponent_rack_size)
    oracle_values = {}
    try:
        for value in analysis.ranking:
            oracle_values[value.action] = oracle_root_value(
                view, value.action, physical_worlds, deadline, oracle_counts
            )
    except (TimeoutError, OverflowError) as exc:
        return {
            "source_seed": row["source_seed"], "turn_index": row["turn_index"],
            "status": "oracle_resource_limit", "reason": str(exc),
            "elapsed_seconds": time.monotonic() - started,
            "world_reply_expansions": analysis.world_reply_expansions,
            **oracle_counts,
        }

    for value in analysis.ranking:
        if not math.isclose(
            value.expected_spread, oracle_values[value.action],
            rel_tol=0.0, abs_tol=1e-12,
        ):
            raise AssertionError("multiset and physical-index expected reply values differ")
    baseline_moves = native_list_plays(view.board, list(view.rack), view.lexicon)
    baseline = max(
        baseline_moves,
        key=lambda move: (equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
                          move.score, tie_key(move)),
    )
    treatment = analysis.ranking[0].action
    result = {
        "source_seed": row["source_seed"],
        "turn_index": row["turn_index"],
        "status": "complete",
        "selected_action": move_id(treatment),
        "baseline_action": move_id(baseline),
        "selected_expected_spread": oracle_values[treatment],
        "baseline_expected_spread": oracle_values[baseline],
        "gain": oracle_values[treatment] - oracle_values[baseline],
        "hidden_world_count": analysis.hidden_world_count,
        "legal_root_count": analysis.legal_root_count,
        "world_reply_expansions": analysis.world_reply_expansions,
        "oracle_reply_expansions": oracle_counts["reply_expansions"],
        "elapsed_seconds": time.monotonic() - started,
    }
    return result


def main():
    split = sys.argv[1] if len(sys.argv) == 2 else "development"
    if split not in ("development", "heldout"):
        raise SystemExit("usage: python scripts/m709_run.py development|heldout")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("policy_values_opened") is not False:
        raise RuntimeError("M709 cohort freeze is not blind")
    selected = freeze["selected"][split]
    row_index = {(row["source_seed"], row["turn_index"]): row for row in cohort["rows"]}
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    results = []
    for item in selected:
        row = row_index[(item["source_seed"], item["turn_index"])]
        result = evaluate_row(row, lexicon)
        results.append(result)
        print(json.dumps(result, sort_keys=True), flush=True)
        if result["status"] != "complete":
            break
    payload = {
        "experiment": "M709",
        "split": split,
        "cohort_sha256": cohort["cohort_sha256"],
        "cohort_freeze_sha256": freeze["freeze_sha256"],
        "results": results,
        "complete_roots": sum(row["status"] == "complete" for row in results),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["results_sha256"] = hashlib.sha256(encoded).hexdigest()
    output = EXPERIMENTS / f"M-709_{split}_results.json"
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M709 results: {output}")
    output.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"artifact={output}")


if __name__ == "__main__":
    main()
