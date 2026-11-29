"""M871 protected-Greedy policy programs and descriptor-conditioned archive."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .agents import GreedyAgent
from .game import PublicView
from .m869_qd_source import (
    MAX_DESCRIPTOR_CELLS,
    Descriptor,
    _features,
    descriptor_universe,
)
from .moves import Move, generate_plays, tie_key

SWITCH_BAGS = (7, 14, 21, 28)
LATE_TILE_WEIGHTS = (2, 6, 0, 0)
LATE_DEFENSIVE_WEIGHTS = (4, 0, 3, -3)
GREEDY = "G"


@dataclass(frozen=True, slots=True)
class Program:
    program_id: str
    switch_bag: int | None = None
    late_weights: tuple[int, int, int, int] | None = None

    @property
    def is_greedy(self) -> bool:
        return self.program_id == GREEDY


GREEDY_PROGRAM = Program(GREEDY)
OFFSPRING_PROGRAMS: tuple[Program, ...] = tuple(
    Program(
        program_id=f"T{threshold}_{mode}",
        switch_bag=threshold,
        late_weights=weights,
    )
    for threshold in SWITCH_BAGS
    for mode, weights in (
        ("tiles", LATE_TILE_WEIGHTS),
        ("defense", LATE_DEFENSIVE_WEIGHTS),
    )
)


@dataclass(frozen=True, slots=True)
class ArchiveElite:
    program: Program
    hits: int
    evaluations: int
    posterior_mean: float


def validate_program(program: Program) -> Program:
    if program.is_greedy:
        if program.switch_bag is not None or program.late_weights is not None:
            raise ValueError("exact Greedy program cannot carry mutation genes")
        return program
    if program.switch_bag not in SWITCH_BAGS:
        raise ValueError("offspring switch must use a preregistered bag threshold")
    if program.late_weights not in (LATE_TILE_WEIGHTS, LATE_DEFENSIVE_WEIGHTS):
        raise ValueError("offspring late ranker is not registered")
    expected = f"T{program.switch_bag}_{'tiles' if program.late_weights == LATE_TILE_WEIGHTS else 'defense'}"
    if program.program_id != expected:
        raise ValueError("program ID does not match its frozen phenotype")
    return program


def choose_action(view: PublicView, program: Program) -> Move:
    """Action API takes only the acting player's observation and a frozen program."""
    validate_program(program)
    greedy = GreedyAgent()
    if program.is_greedy or view.bag_count > int(program.switch_bag):
        return greedy.choose(view)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    if not plays:
        return greedy.choose(view)
    weights = program.late_weights

    def rank(move: Move) -> tuple[float, tuple]:
        features = _features(view, move)
        score = sum(weight * feature for weight, feature in zip(weights, features))
        return score, tie_key(move)

    return max(plays, key=rank)


def archive_elites(
    observations: Iterable[tuple[Descriptor, Program, int]],
    evaluations: dict[str, int],
) -> dict[Descriptor, ArchiveElite]:
    """Cell elite maximizes Jeffreys posterior mean of per-game hit probability."""
    hits_by_cell_program: dict[tuple[Descriptor, str], set[int]] = {}
    programs: dict[str, Program] = {}
    universe = descriptor_universe()
    for descriptor, program, seed in observations:
        validate_program(program)
        if descriptor not in universe:
            raise ValueError(f"descriptor outside feasible support: {descriptor}")
        if program.program_id not in evaluations or evaluations[program.program_id] < 1:
            raise ValueError("each observed program must have assigned evaluation seeds")
        programs[program.program_id] = program
        hits_by_cell_program.setdefault((descriptor, program.program_id), set()).add(int(seed))

    archive: dict[Descriptor, ArchiveElite] = {}
    for (descriptor, program_id), seed_ids in hits_by_cell_program.items():
        n = int(evaluations[program_id])
        if n < len(seed_ids):
            raise ValueError("unique descriptor-hit seeds exceed program evaluations")
        candidate = ArchiveElite(
            program=programs[program_id],
            hits=len(seed_ids),
            evaluations=n,
            posterior_mean=(len(seed_ids) + 0.5) / (n + 1.0),
        )
        incumbent = archive.get(descriptor)
        candidate_key = (
            -candidate.posterior_mean,
            0 if candidate.program.is_greedy else 1,
            candidate.program.program_id,
        )
        incumbent_key = None if incumbent is None else (
            -incumbent.posterior_mean,
            0 if incumbent.program.is_greedy else 1,
            incumbent.program.program_id,
        )
        if incumbent is None or candidate_key < incumbent_key:
            archive[descriptor] = candidate
    return dict(sorted(archive.items()))


def common_cells_by_parity(rows: Iterable[tuple[int, Descriptor | None]]) -> frozenset[Descriptor]:
    cells: dict[int, set[Descriptor]] = {0: set(), 1: set()}
    for seed, descriptor in rows:
        if descriptor is not None:
            cells[int(seed) & 1].add(descriptor)
    return frozenset(cells[0] & cells[1])


def coverage_gate(treatment_common: int, control_common: int) -> bool:
    if not 0 <= treatment_common <= MAX_DESCRIPTOR_CELLS:
        raise ValueError("treatment coverage outside descriptor support")
    if not 0 <= control_common <= MAX_DESCRIPTOR_CELLS:
        raise ValueError("control coverage outside descriptor support")
    return treatment_common >= 3 and treatment_common >= control_common + 1
