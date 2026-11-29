"""One-shot M869 source-search diagnostic; stores descriptors, never positions."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "children" / "M-869"
EVENTS = OUT / "source_events.jsonl"
RESULT = OUT / "source_result.json"
if str(ENGINE) not in sys.path:
    sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import GreedyAgent  # noqa: E402
from scrabble_engine.game import Game, TURN_GUARD  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m869_qd_source import (  # noqa: E402
    INITIAL_GENOMES,
    archive_elites,
    choose_public_action,
    common_cells_by_parity,
    coverage_gate,
    eligible_descriptor,
    make_children,
)

DISCOVERY_SEEDS = tuple(range(8691001, 8691065))
HELDOUT_SEEDS = tuple(range(8691065, 8691097))
WALL_CAP_SECONDS = 600.0
EVENT_FIELDS = ("seed", "stage", "policy_id", "complete", "eligible", "descriptor")


def _game(
    seed: int,
    lexicon,
    chooser: Callable,
    policy_id: str,
    stage: str,
    deadline: float,
) -> dict:
    game = Game.new(lexicon, seed=seed)
    first_descriptor = None
    turns = 0
    action_digest = hashlib.sha256()
    while not game.over and turns < TURN_GUARD:
        if time.monotonic() >= deadline:
            return {
                "seed": seed,
                "stage": stage,
                "policy_id": policy_id,
                "complete": False,
                "eligible": first_descriptor is not None,
                "descriptor": list(first_descriptor) if first_descriptor else None,
                "action_digest": action_digest.hexdigest(),
            }
        view = game.public_view()
        if first_descriptor is None:
            first_descriptor = eligible_descriptor(view)
        move = chooser(view)
        action_record = {
            "kind": move.kind,
            "placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
            "exchange": list(move.exchange),
        }
        action_digest.update(json.dumps(action_record, sort_keys=True).encode("utf-8"))
        action_digest.update(b"\n")
        game.apply(move)
        game.assert_tile_invariant()
        turns += 1
    if not game.over:
        raise RuntimeError(f"game exceeded turn guard at seed={seed}")
    return {
        "seed": seed,
        "stage": stage,
        "policy_id": policy_id,
        "complete": True,
        "eligible": first_descriptor is not None,
        "descriptor": list(first_descriptor) if first_descriptor else None,
        "action_digest": action_digest.hexdigest(),
    }


def _play_policy(seed, lexicon, genome, policy_id, stage, deadline):
    return _game(
        seed,
        lexicon,
        lambda view: choose_public_action(view, genome),
        policy_id,
        stage,
        deadline,
    )


def _play_greedy(seed, lexicon, agent, stage, deadline):
    return _game(seed, lexicon, agent.choose, "greedy", stage, deadline)


def main() -> int:
    start = time.monotonic()
    deadline = start + WALL_CAP_SECONDS
    OUT.mkdir(parents=True, exist_ok=True)
    if EVENTS.exists() or RESULT.exists():
        raise SystemExit("M869 runner already invoked; no resume/replay")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    greedy = GreedyAgent()
    events: list[dict] = []
    event_stream = EVENTS.open("x", encoding="utf-8", newline="\n")

    def record(row: dict) -> None:
        safe_row = {key: row[key] for key in EVENT_FIELDS}
        events.append(safe_row)
        event_stream.write(json.dumps(safe_row, sort_keys=True) + "\n")
        event_stream.flush()

    training_observations = []
    status: str | None = None
    archive = {}
    treatment_rows: list[tuple[int, tuple[int, int, int] | None]] = []
    control_rows: list[tuple[int, tuple[int, int, int] | None]] = []
    discovery_pairs_completed = 0
    heldout_pairs_completed = 0

    def paired_games(seed: int, genome, policy_id: str, stage: str):
        treatment = _play_policy(seed, lexicon, genome, policy_id, stage, deadline)
        record(treatment)
        if not treatment["complete"]:
            return treatment, None
        control = _play_greedy(seed, lexicon, greedy, f"{stage}_control", deadline)
        record(control)
        if not control["complete"]:
            return treatment, control
        return treatment, control

    try:
        seed_cursor = 0
        # Eight initial policies, four disjoint seeds per policy.
        for policy_index, genome in enumerate(INITIAL_GENOMES):
            for seed in DISCOVERY_SEEDS[seed_cursor : seed_cursor + 4]:
                treatment, control = paired_games(seed, genome, f"p{policy_index:02d}", "discovery")
                if control is None or not control["complete"]:
                    status = "INCOMPLETE_STOP"
                    break
                discovery_pairs_completed += 1
                if treatment["descriptor"] is not None:
                    training_observations.append((tuple(treatment["descriptor"]), genome, seed, f"p{policy_index:02d}"))
            if status:
                break
            seed_cursor += 4

        first_archive = archive_elites(training_observations)
        if status is None and not first_archive:
            status = "INITIAL_ARCHIVE_EMPTY"
        elif status is None:
            children = make_children(first_archive)
            for child_index, genome in enumerate(children):
                for seed in DISCOVERY_SEEDS[seed_cursor : seed_cursor + 4]:
                    treatment, control = paired_games(seed, genome, f"c{child_index:02d}", "discovery")
                    if control is None or not control["complete"]:
                        status = "INCOMPLETE_STOP"
                        break
                    discovery_pairs_completed += 1
                    if treatment["descriptor"] is not None:
                        training_observations.append((tuple(treatment["descriptor"]), genome, seed, f"c{child_index:02d}"))
                if status:
                    break
                seed_cursor += 4

        if status is None:
            archive = archive_elites(training_observations)
            archived_genomes = tuple(elite.genome for _, elite in sorted(archive.items()))
            if len(set(archived_genomes)) < 2:
                status = "ARCHIVE_DIVERSITY_FAILED"
            else:
                for index, seed in enumerate(HELDOUT_SEEDS):
                    genome = archived_genomes[index % len(archived_genomes)]
                    policy_id = f"archive{index % len(archived_genomes):02d}"
                    treatment, control = paired_games(seed, genome, policy_id, "heldout")
                    if control is None or not control["complete"]:
                        status = "INCOMPLETE_STOP"
                        break
                    heldout_pairs_completed += 1
                    treatment_rows.append((seed, tuple(treatment["descriptor"]) if treatment["descriptor"] else None))
                    control_rows.append((seed, tuple(control["descriptor"]) if control["descriptor"] else None))
    finally:
        event_stream.close()

    treatment_common = common_cells_by_parity(treatment_rows)
    control_common = common_cells_by_parity(control_rows)
    treatment_union = {cell for _, cell in treatment_rows if cell is not None}
    control_union = {cell for _, cell in control_rows if cell is not None}
    gate_applicable = heldout_pairs_completed == len(HELDOUT_SEEDS)
    passed = coverage_gate(len(treatment_common), len(control_common)) if gate_applicable else None
    if gate_applicable:
        status = "PASS" if passed else "COVERAGE_GATE_FAILED"

    archived_genomes = tuple(elite.genome for _, elite in sorted(archive.items()))
    digest = hashlib.sha256(
        "".join(json.dumps(row, sort_keys=True) for row in events).encode("utf-8")
    ).hexdigest()
    result = {
        "experiment": "M869",
        "status": status,
        "discovery_pairs_completed": discovery_pairs_completed,
        "heldout_pairs_completed": heldout_pairs_completed,
        "event_rows": len(events),
        "all_recorded_game_rows_complete": all(row["complete"] for row in events),
        "treatment_archive_size": len(archive),
        "treatment_archive_distinct_policies": len(set(archived_genomes)),
        "treatment_archive": [
            {
                "descriptor": list(descriptor),
                "genome": list(elite.genome),
                "seed_hits": elite.seed_hits,
                "source_policy_ids": list(elite.source_policy_ids),
            }
            for descriptor, elite in sorted(archive.items())
        ],
        "treatment_heldout_eligible": sum(cell is not None for _, cell in treatment_rows),
        "control_heldout_eligible": sum(cell is not None for _, cell in control_rows),
        "treatment_union": [list(cell) for cell in sorted(treatment_union)],
        "control_union": [list(cell) for cell in sorted(control_union)],
        "treatment_parity_common": [list(cell) for cell in sorted(treatment_common)],
        "control_parity_common": [list(cell) for cell in sorted(control_common)],
        "primary_gate_applicable": gate_applicable,
        "coverage_gate_passed": passed,
        "wall_seconds": time.monotonic() - start,
        "event_row_sha256": digest,
    }
    with RESULT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
