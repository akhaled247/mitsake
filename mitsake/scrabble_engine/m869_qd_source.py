"""M869 phase-conditioned public-view policy programs and QD archive.

The simulation owns hidden state, but a chooser is intentionally limited to
PublicView plus a genome. The genome switches move-ranking weights using the
public bag count; it cannot inspect future draws or hidden rack/bag splits.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .evaluate import exposure_penalty, leave_value, remaining_letters
from .game import PublicView
from .m675_information_set import enumerate_hidden_worlds
from .moves import Move, generate_exchanges, generate_plays, pass_move, tie_key

MAX_DESCRIPTOR_CELLS = 9
GENE_COUNT = 9
WEIGHT_MIN = -8
WEIGHT_MAX = 8
SWITCH_THRESHOLDS = (7, 14, 21, 28, 35)

# Descriptor: (bag stratum, hidden-world band, legal-play branch band).
Descriptor = tuple[int, int, int]
Genome = tuple[int, int, int, int, int, int, int, int, int]
INITIAL_GENOMES: tuple[Genome, ...] = (
    (0, 6, 0, 0, 0, 4, 0, 2, -1),
    (1, 4, 3, 0, 0, 4, 1, 1, -2),
    (2, 2, 6, 0, 0, 4, 0, 2, -3),
    (3, 5, 4, -1, 0, 3, 2, 1, -3),
    (1, 0, 6, 0, 0, 6, -1, 2, -1),
    (2, 6, 2, 1, 0, 2, 0, 4, -4),
    (3, 4, 5, 0, -1, 4, 1, 2, -2),
    (4, 3, 4, 2, -1, 5, 0, 1, -4),
)


@dataclass(frozen=True, slots=True)
class ArchiveElite:
    genome: Genome
    seed_hits: int
    source_policy_ids: tuple[str, ...]


def eligible_descriptor(view: PublicView) -> Descriptor | None:
    """Return the current-turn public descriptor, without accessing Game state."""
    if view.bag_count not in (1, 2):
        return None
    if len(view.rack) != 7 or view.opponent_rack_size != 7:
        return None
    unseen = {str(k): int(v) for k, v in view.unseen.items() if int(v)}
    worlds = enumerate_hidden_worlds(
        unseen,
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
    )
    world_count = len(worlds)
    if not 2 <= world_count <= 32:
        return None
    branch_count = len(generate_plays(view.board, view.rack, view.lexicon))
    if not 12 <= branch_count <= 120:
        return None
    branch_band = 0 if branch_count <= 32 else 1 if branch_count <= 64 else 2
    return (view.bag_count - 1, int(world_count > 8), branch_band)


def descriptor_universe() -> frozenset[Descriptor]:
    """Enumerate bins allowed by eligibility after removing invariants."""
    return frozenset(
        (bag - 1, world_band, branch_band)
        for bag in (1, 2)
        for world_band in ((0,) if bag == 1 else (0, 1))
        for branch_band in range(3)
    )


def validate_genome(genome: Iterable[int]) -> Genome:
    values = tuple(genome)
    if len(values) != GENE_COUNT or any(type(v) is not int for v in values):
        raise ValueError("policy genome must contain nine integer genes")
    if not 0 <= values[0] < len(SWITCH_THRESHOLDS):
        raise ValueError("switch gene must select a frozen bag threshold")
    if any(v < WEIGHT_MIN or v > WEIGHT_MAX for v in values[1:]):
        raise ValueError("weight genes must be in [-8, 8]")
    return values  # type: ignore[return-value]


def _features(view: PublicView, move: Move) -> tuple[float, float, float, float]:
    leave = leave_value(
        remaining_letters(view.rack, move.placements),
        lexicon_name=view.lexicon.name,
    )
    return (
        move.score / 100.0,
        len(move.placements) / 7.0,
        max(-1.0, min(1.0, leave / 20.0)),
        -exposure_penalty(view.board, move.placements) / 15.0,
    )


def choose_public_action(view: PublicView, raw_genome: Iterable[int]) -> Move:
    """Choose deterministically from the acting player's public observation."""
    genome = validate_genome(raw_genome)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    if not plays:
        exchanges = generate_exchanges(view.rack, view.bag_count)
        return exchanges[0] if exchanges else pass_move()

    weights = active_weights(view, genome)

    def rank(move: Move) -> tuple[float, tuple]:
        utility = sum(w * x for w, x in zip(weights, _features(view, move)))
        return utility, tie_key(move)

    return max(plays, key=rank)


def active_weights(view: PublicView, raw_genome: Iterable[int]) -> tuple[int, int, int, int]:
    genome = validate_genome(raw_genome)
    switch_bag = SWITCH_THRESHOLDS[genome[0]]
    start = 1 if view.bag_count > switch_bag else 5
    return genome[start : start + 4]  # type: ignore[return-value]


def archive_elites(
    observations: Iterable[tuple[Descriptor, Iterable[int], int, str]],
) -> dict[Descriptor, ArchiveElite]:
    """Keep one genome/cell by distinct-seed hit count, then stable tie-break."""
    hits: dict[tuple[Descriptor, Genome], dict[int, set[str]]] = {}
    universe = descriptor_universe()
    for descriptor, raw_genome, seed, policy_id in observations:
        genome = validate_genome(raw_genome)
        if descriptor not in universe:
            raise ValueError(f"descriptor outside feasible support: {descriptor}")
        hits.setdefault((descriptor, genome), {}).setdefault(int(seed), set()).add(str(policy_id))

    archive: dict[Descriptor, ArchiveElite] = {}
    for (descriptor, genome), seeds in hits.items():
        candidate = ArchiveElite(
            genome=genome,
            seed_hits=len(seeds),
            source_policy_ids=tuple(sorted({pid for pids in seeds.values() for pid in pids})),
        )
        incumbent = archive.get(descriptor)
        if incumbent is None or (-candidate.seed_hits, candidate.genome) < (
            -incumbent.seed_hits, incumbent.genome
        ):
            archive[descriptor] = candidate
    return dict(sorted(archive.items()))


def make_children(archive: dict[Descriptor, ArchiveElite]) -> tuple[Genome, ...]:
    """Apply the preregistered deterministic mutation/crossover operator."""
    parents = sorted({elite.genome for elite in archive.values()})
    if not parents:
        return ()
    children: list[Genome] = []
    for i in range(8):
        first = parents[i % len(parents)]
        if i < 4:
            genes = list(first)
            coordinate = i
        else:
            second = parents[(i + 1) % len(parents)]
            genes = [first[j] if j % 2 == 0 else second[j] for j in range(GENE_COUNT)]
            coordinate = (i * 7) % GENE_COUNT
        delta = 1 if i % 2 == 0 else -1
        if coordinate == 0:
            genes[coordinate] = (genes[coordinate] + delta) % len(SWITCH_THRESHOLDS)
        else:
            genes[coordinate] = max(WEIGHT_MIN, min(WEIGHT_MAX, genes[coordinate] + delta))
        children.append(validate_genome(genes))
    return tuple(children)


def common_cells_by_parity(rows: Iterable[tuple[int, Descriptor | None]]) -> frozenset[Descriptor]:
    cells: dict[int, set[Descriptor]] = {0: set(), 1: set()}
    for seed, descriptor in rows:
        if descriptor is not None:
            cells[int(seed) & 1].add(descriptor)
    return frozenset(cells[0] & cells[1])


def coverage_gate(treatment_common: int, control_common: int) -> bool:
    if not 0 <= treatment_common <= MAX_DESCRIPTOR_CELLS:
        raise ValueError("treatment coverage outside proven descriptor support")
    if not 0 <= control_common <= MAX_DESCRIPTOR_CELLS:
        raise ValueError("control coverage outside proven descriptor support")
    return treatment_common >= 3 and treatment_common >= control_common + 1
