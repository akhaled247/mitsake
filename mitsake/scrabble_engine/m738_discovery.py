"""M738 fresh-root pilot, quality-diversity pairing, and exact scoring helpers."""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from fractions import Fraction
from typing import Any, Sequence

from .m738_exact import exact_root_regret
from .m738_qd import MAPElitesRootArchive, RootCandidate, matched_random_controls, root_descriptor
from .m675_exact_search import SearchBudget, public_state_to_template, worlds_from_public_state


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def root_seed(root_id: tuple[int, int, int], purpose: str) -> int:
    if purpose not in {"champion", "pilot", "world"}:
        raise ValueError("unknown M738 root-seed purpose")
    payload = f"M738:{purpose}:{root_id[0]}:{root_id[1]}:{root_id[2]}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def sample_pilot_worlds(
    unseen: Counter | dict[str, int], opponent_size: int, *, root_id: tuple[int, int, int],
) -> list[dict[str, Any]]:
    """Draw eight physical opponent racks with shared worlds and M738 seeds."""
    pool = [str(token) for token, count in sorted(unseen.items()) for _ in range(int(count))]
    if opponent_size < 1 or opponent_size > len(pool):
        raise ValueError("M738 public unseen inventory cannot supply opponent rack")
    rng = random.Random(root_seed(root_id, "pilot"))
    result = []
    for index in range(8):
        rack = rng.sample(pool, int(opponent_size))
        seed_text = f"M738:world:{root_id[0]}:{root_id[1]}:{root_id[2]}:{index}".encode("ascii")
        evaluator_seed = int.from_bytes(hashlib.sha256(seed_text).digest()[:8], "little")
        result.append({"world_index": index, "rack": rack, "evaluator_seed": evaluator_seed})
    return result


def engine_row_to_exact_row(row: dict[str, Any]) -> dict[str, Any]:
    """Translate a sanitized M738 public row to the M675 exact-solver schema."""
    board = []
    for line in row["board_before"]:
        board.append([None if token == "." else str(token) for token in line])
    return {
        "source_seed": int(row["seed"]), "player": int(row["player"]),
        "scores": [int(x) for x in row["scores_before"]],
        "consecutive_zeros": int(row["consecutive_zeros_before"]),
        "board": board, "rack": list(row["acting_rack_before"]),
        "opponent_rack_size": int(row["opponent_rack_size"]),
        "bag_count": int(row["bag_count_before"]),
        "unseen": {str(token): int(count) for token, count in row["unseen_before"].items()},
        "public_history": list(row["public_history"]),
    }


def pilot_candidate(row: dict[str, Any], lexicon) -> tuple[RootCandidate, dict[str, Any]]:
    """Run the frozen champion/support pilot and return one archive candidate."""
    try:
        from scripts.m735_discovery import (
            evaluate_support_worlds, pilot_disagreement, prepare_root,
        )
    except ModuleNotFoundError:
        from mitsake.scripts.m735_discovery import (
            evaluate_support_worlds, pilot_disagreement, prepare_root,
        )
    rid = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
    context = prepare_root(row, lexicon, champion_seed=root_seed(rid, "champion"))
    observed_unseen = {str(token): int(count) for token, count in context["view"].unseen.items()
                       if int(count)}
    if observed_unseen != {str(token): int(count) for token, count in row["unseen_before"].items()
                           if int(count)}:
        raise ValueError("M738 source public unseen inventory changed during reconstruction")
    from .moves import generate_plays
    from .m675_information_set import enumerate_hidden_worlds
    legal_count = len(generate_plays(context["view"].board, context["view"].rack, lexicon))
    if legal_count != int(row["legal_play_count"]):
        raise ValueError("M738 source legal-play count failed reconstruction")
    world_count = len(enumerate_hidden_worlds(
        context["view"].unseen,
        opponent_rack_size=context["opponent_size"],
        bag_count=int(row["bag_count_before"]),
    ))
    if world_count != int(row["hidden_world_count"]):
        raise ValueError("M738 source hidden-world support failed reconstruction")
    worlds = sample_pilot_worlds(
        context["view"].unseen, context["opponent_size"], root_id=rid
    )
    matrix = evaluate_support_worlds(context["view"], context["support"], worlds)
    summary = pilot_disagreement(matrix, context["champion_index"])
    descriptor = root_descriptor(
        bag_count=int(row["bag_count_before"]),
        hidden_world_count=int(row["hidden_world_count"]),
        legal_play_count=int(row["legal_play_count"]),
        board_occupancy=int(row["board_occupancy"]),
    )
    candidate = RootCandidate(rid, descriptor, float(summary["disagreement"]), row)
    audit = {
        "root_id": list(rid), "descriptor": list(descriptor),
        "pilot_regret": float(summary["disagreement"]),
        "best_support_index": int(summary["best_index"]),
        "champion_index": int(context["champion_index"]),
        "support_size": int(context["support_size"]), "world_count": len(worlds),
        "calls": len(context["support"]) * len(worlds),
    }
    return candidate, audit


def select_qd_pairs(
    candidates: Sequence[RootCandidate], *, minimum_cells: int = 16,
    maximum_cells: int = 24, control_seed: int = 7381901,
) -> dict[str, Any]:
    """Freeze per-cell elites and same-cell controls before exact values are opened."""
    if len({item.root_id for item in candidates}) != len(candidates):
        raise ValueError("M738 source roots must have unique identities")
    counts = Counter(item.descriptor for item in candidates)
    paired_cells = sorted(cell for cell, count in counts.items() if count >= 2)
    if len(paired_cells) < minimum_cells:
        raise RuntimeError(f"M738 paired-cell gate failed: {len(paired_cells)} < {minimum_cells}")
    archive = MAPElitesRootArchive()
    for item in candidates:
        archive.offer(item)
    selected_cells = paired_cells[:maximum_cells]
    elites = tuple(archive.cells[cell] for cell in selected_cells)
    controls = matched_random_controls(elites, candidates, seed=control_seed)
    pairs = []
    for cell, elite, control in zip(selected_cells, elites, controls):
        pairs.append({
            "descriptor": list(cell), "elite_root_id": list(elite.root_id),
            "control_root_id": list(control.root_id),
            "elite_pilot_regret": float(elite.pilot_regret),
            "control_pilot_regret": float(control.pilot_regret),
        })
    body = {
        "experiment": "M738", "status": "PAIR_LIST_FROZEN_PRE_EXACT",
        "candidate_count": len(candidates), "archive_coverage": archive.coverage,
        "paired_cell_count": len(selected_cells), "control_seed": int(control_seed),
        "pairs": pairs,
    }
    body["pair_list_sha256"] = canonical_sha(body)
    return {**body, "candidate_by_id": {item.root_id: item for item in candidates}}


def exact_pair_value(
    row: dict[str, Any], lexicon, *, max_seconds: float = 120.0,
    max_expansions: int = 250_000, max_rss_bytes: int = 2 * 1024**3,
) -> dict[str, Any]:
    """Compute exact champion-action regret from a public row under registered limits."""
    try:
        from scripts.m735_discovery import champion_selected_action
    except ModuleNotFoundError:
        from mitsake.scripts.m735_discovery import champion_selected_action
    rid = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
    public_view, _, _, _ = _root_context(row, lexicon)
    champion_action = champion_selected_action(public_view, root_seed(rid, "champion"))
    exact_row = engine_row_to_exact_row(row)
    template = public_state_to_template(exact_row, lexicon)
    states = worlds_from_public_state(template, root_player=int(row["player"]))
    budget = SearchBudget(
        max_expansions=max_expansions, max_seconds=max_seconds,
        max_rss_bytes=max_rss_bytes,
    )
    regret, best, fixed = exact_root_regret(
        states, root_player=int(row["player"]), champion_action=champion_action,
        root_decisions=2, budget=budget,
    )
    return {
        "root_id": list(rid), "regret": [regret.numerator, regret.denominator],
        "best_value": [best.numerator, best.denominator],
        "champion_value": [fixed.numerator, fixed.denominator],
        "hidden_worlds": len(states), "expansions": budget.expansions,
    }


def _root_context(row: dict[str, Any], lexicon):
    try:
        from m377_paired_sequential_move_identification import _root_context as base
    except ModuleNotFoundError:
        from scripts.m377_paired_sequential_move_identification import _root_context as base
    return base(row, lexicon)
