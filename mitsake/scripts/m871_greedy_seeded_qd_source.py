"""One-shot M871 Greedy-seeded QD source diagnostic; positions are never saved."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "children" / "M-871"
EVENTS = OUT / "source_events.jsonl"
RESULT = OUT / "source_result.json"
if str(ENGINE) not in sys.path:
    sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import GreedyAgent  # noqa: E402
from scrabble_engine.game import Game, TURN_GUARD  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m871_qd_source import (  # noqa: E402
    GREEDY_PROGRAM,
    OFFSPRING_PROGRAMS,
    archive_elites,
    choose_action,
    common_cells_by_parity,
    coverage_gate,
)

BOOTSTRAP_SEEDS = tuple(range(8711001, 8711065))
OFFSPRING_SEEDS = tuple(range(8711065, 8711097))
HELDOUT_SEEDS = tuple(range(8711097, 8711161))
WALL_CAP_SECONDS = 900.0
EVENT_FIELDS = ("seed", "stage", "policy_id", "complete", "eligible", "descriptor")


def _game(seed: int, lexicon, chooser: Callable, policy_id: str, stage: str, deadline: float) -> dict:
    game = Game.new(lexicon, seed=seed)
    first_descriptor = None
    action_digest = hashlib.sha256()
    turns = 0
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
            from scrabble_engine.m869_qd_source import eligible_descriptor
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


def _play_program(seed, lexicon, program, stage, deadline):
    return _game(
        seed, lexicon, lambda view: choose_action(view, program),
        program.program_id, stage, deadline,
    )


def _play_greedy(seed, lexicon, greedy, stage, deadline):
    return _game(seed, lexicon, greedy.choose, "greedy_control", stage, deadline)


def main() -> int:
    start = time.monotonic()
    deadline = start + WALL_CAP_SECONDS
    OUT.mkdir(parents=True, exist_ok=True)
    if EVENTS.exists() or RESULT.exists():
        raise SystemExit("M871 runner already invoked; no resume/replay")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    greedy = GreedyAgent()
    events: list[dict] = []
    stream = EVENTS.open("x", encoding="utf-8", newline="\n")

    def record(row: dict) -> None:
        safe = {key: row[key] for key in EVENT_FIELDS}
        events.append(safe)
        stream.write(json.dumps(safe, sort_keys=True) + "\n")
        stream.flush()

    observations = []
    program_evaluations: dict[str, int] = {GREEDY_PROGRAM.program_id: 0}
    status: str | None = None
    archive = {}
    bootstrap_games = 0
    offspring_pairs = 0
    heldout_pairs = 0
    treatment_rows: list[tuple[int, tuple[int, int, int] | None]] = []
    control_rows: list[tuple[int, tuple[int, int, int] | None]] = []

    def run_pair(seed: int, program, stage: str, control_stage: str):
        treatment = _play_program(seed, lexicon, program, stage, deadline)
        record(treatment)
        if not treatment["complete"]:
            return treatment, None
        control = _play_greedy(seed, lexicon, greedy, control_stage, deadline)
        record(control)
        if not control["complete"]:
            return treatment, control
        return treatment, control

    try:
        # Known-policy bootstrap; these games also estimate G's discovery occupancy.
        for seed in BOOTSTRAP_SEEDS:
            row = _play_program(seed, lexicon, GREEDY_PROGRAM, "bootstrap", deadline)
            record(row)
            if not row["complete"]:
                status = "INCOMPLETE_STOP"
                break
            bootstrap_games += 1
            program_evaluations[GREEDY_PROGRAM.program_id] += 1
            if row["descriptor"] is not None:
                observations.append((tuple(row["descriptor"]), GREEDY_PROGRAM, seed))

        if status is None:
            bootstrap_archive = archive_elites(observations, program_evaluations)
            if not bootstrap_archive:
                status = "BOOTSTRAP_EMPTY"

        if status is None:
            for program_index, program in enumerate(OFFSPRING_PROGRAMS):
                program_evaluations[program.program_id] = 0
                for seed in OFFSPRING_SEEDS[program_index * 4 : program_index * 4 + 4]:
                    treatment, control = run_pair(seed, program, "offspring", "offspring_control")
                    if control is None or not control["complete"]:
                        status = "INCOMPLETE_STOP"
                        break
                    offspring_pairs += 1
                    program_evaluations[program.program_id] += 1
                    if treatment["descriptor"] is not None:
                        observations.append((tuple(treatment["descriptor"]), program, seed))
                if status:
                    break

        if status is None:
            archive = archive_elites(observations, program_evaluations)
            repertoire = tuple(
                elite.program for _, elite in sorted(archive.items())
            )
            unique_programs = tuple({program.program_id: program for program in repertoire}.values())
            if len(unique_programs) < 2:
                status = "OFFSPRING_ARCHIVE_EMPTY"
            else:
                for index, seed in enumerate(HELDOUT_SEEDS):
                    program = repertoire[index % len(repertoire)]
                    treatment, control = run_pair(seed, program, "heldout", "heldout_control")
                    if control is None or not control["complete"]:
                        status = "INCOMPLETE_STOP"
                        break
                    heldout_pairs += 1
                    treatment_rows.append((seed, tuple(treatment["descriptor"]) if treatment["descriptor"] else None))
                    control_rows.append((seed, tuple(control["descriptor"]) if control["descriptor"] else None))
    finally:
        stream.close()

    treatment_common = common_cells_by_parity(treatment_rows)
    control_common = common_cells_by_parity(control_rows)
    treatment_union = {cell for _, cell in treatment_rows if cell is not None}
    control_union = {cell for _, cell in control_rows if cell is not None}
    gate_applicable = heldout_pairs == len(HELDOUT_SEEDS)
    passed = coverage_gate(len(treatment_common), len(control_common)) if gate_applicable else None
    if gate_applicable:
        status = "PASS" if passed else "COVERAGE_GATE_FAILED"

    archive_rows = [
        {
            "descriptor": list(descriptor),
            "program_id": elite.program.program_id,
            "program_kind": "greedy" if elite.program.is_greedy else "greedy_then_late_ranker",
            "switch_bag": elite.program.switch_bag,
            "late_weights": list(elite.program.late_weights) if elite.program.late_weights else None,
            "hits": elite.hits,
            "evaluations": elite.evaluations,
            "posterior_mean": elite.posterior_mean,
        }
        for descriptor, elite in sorted(archive.items())
    ]
    digest = hashlib.sha256(
        "".join(json.dumps(row, sort_keys=True) for row in events).encode("utf-8")
    ).hexdigest()
    result = {
        "experiment": "M871",
        "status": status,
        "bootstrap_games_completed": bootstrap_games,
        "offspring_control_pairs_completed": offspring_pairs,
        "heldout_pairs_completed": heldout_pairs,
        "event_rows": len(events),
        "all_recorded_game_rows_complete": all(row["complete"] for row in events),
        "archive_size": len(archive),
        "archive_distinct_programs": len({row["program_id"] for row in archive_rows}),
        "archive": archive_rows,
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
    with RESULT.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, indent=2, sort_keys=True)
        output.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
