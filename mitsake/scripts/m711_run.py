"""Evaluate a frozen M711 split with batched treatment and physical-index oracle."""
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
from scrabble_engine.m709_one_reply import M709ResourceLimit
from scrabble_engine.m711_one_reply import analyze_public_view_one_reply_batched
from scrabble_engine.moves import tie_key
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.tiles import Tile

EXP = AI_VAULT_ROOT / "experiments"
COHORT = EXP / "M-711_public_cohort.json"
COHORT_FREEZE = EXP / "M-711_cohort_freeze.json"
ANALYSIS_FREEZE = EXP / "M-711_development_analysis_freeze.json"


def tile(token):
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def make_view(row, lexicon):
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


def physical_worlds(unseen, rack_size):
    physical = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    counts = Counter(
        tuple(sorted(physical[index] for index in indices))
        for indices in itertools.combinations(range(len(physical)), rack_size)
    )
    denominator = math.comb(len(physical), rack_size)
    return {rack: amount / denominator for rack, amount in counts.items()}


def oracle_value(view, action, worlds, deadline, counters):
    after = view.board.copy()
    for placement in action.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    expected_reply = 0.0
    for rack_tokens, probability in worlds.items():
        if time.monotonic() >= deadline:
            raise TimeoutError("M711 physical-index oracle exceeded per-root time cap")
        replies = native_list_plays(after, [tile(token) for token in rack_tokens], view.lexicon)
        counters["oracle_reply_expansions"] += len(replies)
        if counters["treatment_reply_expansions"] + counters["oracle_reply_expansions"] > 100_000:
            raise OverflowError("M711 combined reply expansion cap exceeded")
        expected_reply += probability * max((move.score for move in replies), default=0)
    return view.scores[view.player] - view.scores[1 - view.player] + action.score - expected_reply


def evaluate_row(row, lexicon):
    view = make_view(row, lexicon)
    started = time.monotonic()
    try:
        analysis = analyze_public_view_one_reply_batched(
            view, max_seconds=20.0, max_expansions=100_000
        )
    except M709ResourceLimit as exc:
        return {"source_seed": row["source_seed"], "turn_index": row["turn_index"],
                "status": "treatment_resource_limit", "reason": str(exc),
                "elapsed_seconds": exc.elapsed, "treatment_reply_expansions": exc.expansions}
    counters = {
        "treatment_reply_expansions": analysis.world_reply_expansions,
        "oracle_reply_expansions": 0,
    }
    deadline = started + 20.0
    worlds = physical_worlds(view.unseen, view.opponent_rack_size)
    values = {}
    try:
        for candidate in analysis.ranking:
            values[candidate.action] = oracle_value(
                view, candidate.action, worlds, deadline, counters
            )
    except (TimeoutError, OverflowError) as exc:
        return {"source_seed": row["source_seed"], "turn_index": row["turn_index"],
                "status": "oracle_resource_limit", "reason": str(exc),
                "elapsed_seconds": time.monotonic() - started, **counters}
    for candidate in analysis.ranking:
        if not math.isclose(candidate.expected_spread, values[candidate.action],
                            rel_tol=0.0, abs_tol=1e-12):
            raise AssertionError("M711 batched ranking differs from physical-index oracle")
    legal_roots = native_list_plays(view.board, list(view.rack), view.lexicon)
    baseline = max(
        legal_roots,
        key=lambda move: (equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
                          move.score, tie_key(move)),
    )
    treatment = analysis.ranking[0].action
    return {
        "source_seed": row["source_seed"],
        "turn_index": row["turn_index"],
        "status": "complete",
        "selected_action": move_id(treatment),
        "baseline_action": move_id(baseline),
        "selected_expected_spread": values[treatment],
        "baseline_expected_spread": values[baseline],
        "gain": values[treatment] - values[baseline],
        "hidden_world_count": analysis.hidden_world_count,
        "legal_root_count": analysis.legal_root_count,
        "elapsed_seconds": time.monotonic() - started,
        **counters,
    }


def main():
    split = sys.argv[1] if len(sys.argv) == 2 else "development"
    if split not in ("development", "heldout"):
        raise SystemExit("usage: python scripts/m711_run.py development|heldout")
    if split == "heldout" and not ANALYSIS_FREEZE.exists():
        raise RuntimeError("M711 development analysis must be frozen before heldout")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("policy_values_opened") is not False:
        raise RuntimeError("M711 cohort freeze is not blind")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    index = {(row["source_seed"], row["turn_index"]): row for row in cohort["rows"]}
    results = []
    for item in freeze["selected"][split]:
        row = index[(item["source_seed"], item["turn_index"])]
        result = evaluate_row(row, lexicon)
        results.append(result)
        print(json.dumps(result, sort_keys=True), flush=True)
        if result["status"] != "complete":
            break
    payload = {
        "experiment": "M711",
        "split": split,
        "cohort_sha256": cohort["cohort_sha256"],
        "cohort_freeze_sha256": freeze["freeze_sha256"],
        "results": results,
        "complete_roots": sum(row["status"] == "complete" for row in results),
    }
    payload["results_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    output = EXP / f"M-711_{split}_results.json"
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M711 results: {output}")
    output.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"artifact={output}")


if __name__ == "__main__":
    main()
