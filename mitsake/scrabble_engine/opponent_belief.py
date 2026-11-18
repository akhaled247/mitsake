"""Public-action-conditioned posterior particles for opponent rack sampling."""

from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from .board import Board
from .evaluate import equity, leave_value, remaining_letters
from .game import PublicView
from .moves import Move, tie_key
from .rules import Placement, score_placements
from .tiles import Tile


@dataclass(frozen=True)
class RackPosterior:
    """Weighted current-rack particles and one-update diagnostics."""

    particles: tuple[tuple[tuple[str, ...], float], ...]
    particle_count: int
    effective_sample_size: float
    sampling_seconds: float
    updated: bool
    fallback_reason: str | None = None
    choice_survivors: int = 0
    resampling_events: int = 0
    history_length: int = 0
    valid_particle_count: int = 0
    persistent_states: tuple["PersistentRackState", ...] = ()
    proposal_normalizer_mean: float = 0.0
    resample_move_attempted: int = 0
    resample_move_accepted: int = 0
    resample_move_unique_before: int = 0
    resample_move_unique_after: int = 0
    resample_move_ess_before: float = 0.0
    resample_move_ess_after: float = 0.0
    resample_move_complete: bool = False
    resample_move_eligible: bool = False
    draw_conditioned_eligible: bool = False
    draw_conditioned_full_update: bool = False
    adaptive_batches: int = 0
    adaptive_stop_reason: str | None = None
    # Populated only by explicitly opted-in diagnostics. These are never a
    # valid posterior unless `updated` is true (deadline partials stay false).
    diagnostic_partial_particles: tuple[tuple[tuple[str, ...], float], ...] = ()
    diagnostic_proposal_counts: tuple[tuple[tuple[str, ...], int], ...] = ()
    diagnostic_physical_prior_particles: tuple[tuple[tuple[str, ...], float], ...] = ()


@dataclass(frozen=True)
class PersistentRackState:
    """Opponent rack and bag immediately after a play, before its refill."""

    remaining_rack: tuple[str, ...]
    refill_pool: tuple[tuple[str, int], ...]
    refill_count: int
    weight: float
    style_log_posterior: tuple[float, ...] = ()


def _tile_key(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def _counter_tiles(counter: Counter[str]) -> list[Tile]:
    out: list[Tile] = []
    for token, count in sorted(counter.items()):
        if token == "?":
            out.extend(Tile("?", True) for _ in range(count))
        else:
            out.extend(Tile(token, False) for _ in range(count))
    return out


def _counter_rack(rack: Iterable[Tile]) -> Counter[str]:
    return Counter(_tile_key(tile) for tile in rack)


def _subtract(source: Counter[str], removed: Counter[str]) -> Counter[str] | None:
    result = source.copy()
    for token, count in removed.items():
        if result[token] < count:
            return None
        result[token] -= count
        if result[token] == 0:
            del result[token]
    return result


def _difference(after: Counter[str], before: Counter[str]) -> Counter[str] | None:
    """Return after-before when nonnegative."""
    return _subtract(after, before)


def _placement_counter(placements: Iterable[Placement]) -> Counter[str]:
    return Counter("?" if placement.is_blank else placement.letter for placement in placements)


def _placements_from_board_delta(before: Board, after: Board) -> tuple[Placement, ...] | None:
    placements: list[Placement] = []
    for row in range(15):
        for col in range(15):
            old = before.grid[row][col]
            new = after.grid[row][col]
            if old is None and new is not None:
                placements.append(Placement(row, col, new.letter, new.is_blank))
            elif old is not None and (
                new is None or old.letter != new.letter or old.is_blank != new.is_blank
            ):
                return None
    return tuple(placements)


def _sample_tokens(pool: Counter[str], count: int, rng: random.Random) -> list[str] | None:
    expanded = [token for token, amount in sorted(pool.items()) for _ in range(amount)]
    if count < 0 or count > len(expanded):
        return None
    return rng.sample(expanded, count)


def systematic_resample(
    particles: Iterable[tuple[tuple[str, ...], float]],
    count: int,
    *,
    rng: random.Random,
) -> tuple[tuple[tuple[str, ...], float], ...]:
    """Low-variance resampling of a normalized discrete particle set."""
    items = tuple((rack, max(0.0, float(weight))) for rack, weight in particles)
    total = sum(weight for _, weight in items)
    if count <= 0 or not items or total <= 0.0:
        return ()
    step = 1.0 / count
    target = rng.random() * step
    out: list[tuple[tuple[str, ...], float]] = []
    cumulative = items[0][1] / total
    index = 0
    for sample_index in range(count):
        point = target + sample_index * step
        while point > cumulative and index + 1 < len(items):
            index += 1
            cumulative += items[index][1] / total
        out.append((items[index][0], step))
    return tuple(out)


def _initial_rack_particles(view: PublicView, count: int, rng: random.Random):
    pool = Counter(view.unseen)
    particles: list[tuple[tuple[str, ...], float]] = []
    weight = 1.0 / max(1, count)
    for _ in range(count):
        rack = _sample_tokens(pool, view.opponent_rack_size, rng)
        if rack is None:
            return ()
        particles.append((tuple(sorted(rack)), weight))
    return tuple(particles)


def _multivariate_hypergeom_likelihood(pool: Counter[str], draw: Counter[str]) -> float:
    """Probability of the observed draw multiset from a physical-tile pool."""
    total = sum(pool.values())
    drawn = sum(draw.values())
    if drawn > total:
        return 0.0
    numerator = 1
    for token, amount in draw.items():
        if pool[token] < amount:
            return 0.0
        numerator *= math.comb(pool[token], amount)
    denominator = math.comb(total, drawn)
    return numerator / denominator if denominator else 0.0


def _log_multiset_subset_mass(pool: Counter[str], subset: Counter[str]) -> float:
    """Log number of physical subsets represented by a tile multiset."""
    value = 0.0
    for token, amount in subset.items():
        if amount < 0 or pool[token] < amount:
            return -math.inf
        value += math.log(math.comb(pool[token], amount))
    return value


def _rack_swap_log_acceptance_from_likelihoods(
    unseen: Counter[str],
    rack: Counter[str],
    proposed_rack: Counter[str],
    own_draw: Counter[str],
    action_likelihood: float,
    proposed_action_likelihood: float | None,
    out_token: str,
    in_token: str,
    played: Counter[str],
) -> float:
    """Compute exact MH log acceptance after scoring the proposed rack.

    The target combines the rack's physical multiset mass, the likelihood of
    our known draw from the residual bag, and the fixed public-play
    likelihood. The proposal selects physical tile copies uniformly from the
    non-played leave and residual bag; this ratio corrects duplicate counts.
    """
    if action_likelihood <= 0.0 or not math.isfinite(action_likelihood):
        return -math.inf
    if proposed_action_likelihood is None:
        return -math.inf
    if proposed_action_likelihood <= 0.0 or not math.isfinite(proposed_action_likelihood):
        return -math.inf
    leave = _subtract(rack, played)
    proposed_leave = _subtract(proposed_rack, played)
    bag = _subtract(unseen, rack)
    proposed_bag = _subtract(unseen, proposed_rack)
    if leave is None or proposed_leave is None or bag is None or proposed_bag is None:
        return -math.inf
    if leave[out_token] <= 0 or bag[in_token] <= 0:
        return -math.inf
    if proposed_leave[in_token] <= 0 or proposed_bag[out_token] <= 0:
        return -math.inf
    own_like = _multivariate_hypergeom_likelihood(bag, own_draw)
    proposed_own_like = _multivariate_hypergeom_likelihood(proposed_bag, own_draw)
    if own_like <= 0.0 or proposed_own_like <= 0.0:
        return -math.inf
    forward = leave[out_token] * bag[in_token]
    reverse = proposed_leave[in_token] * proposed_bag[out_token]
    if forward <= 0 or reverse <= 0:
        return -math.inf
    log_target_ratio = (
        _log_multiset_subset_mass(unseen, proposed_rack)
        - _log_multiset_subset_mass(unseen, rack)
        + math.log(proposed_own_like)
        - math.log(own_like)
        + math.log(proposed_action_likelihood)
        - math.log(action_likelihood)
    )
    log_proposal_ratio = math.log(reverse) - math.log(forward)
    return min(0.0, log_target_ratio + log_proposal_ratio)


class _ConditionalHypergeomSampler:
    """Reusable exact DP for repeated draws under identical public conditioning."""

    def __init__(
        self,
        pool: Counter[str],
        required: Counter[str],
        draw_count: int,
        followup_draw: Counter[str] | None = None,
    ) -> None:
        self.pool = pool.copy()
        self.required = required.copy()
        self.draw_count = draw_count
        self.followup_draw = followup_draw.copy() if followup_draw else Counter()
        self.tokens = sorted(set(self.pool) | set(self.required))
        self.memo: dict[tuple[int, int], int] = {}
        total = sum(self.pool.values())
        required_count = sum(self.required.values())
        followup_count = sum(self.followup_draw.values())
        self.valid = (
            draw_count >= required_count
            and draw_count <= total
            and followup_count <= total - draw_count
            and all(amount >= 0 and self.pool[token] >= amount for token, amount in self.required.items())
            and not (draw_count == 0 and required_count != 0)
        )
        self.probability = 0.0
        if self.valid:
            numerator = self._ways(0, draw_count)
            denominator = math.comb(total, draw_count) * math.comb(total - draw_count, followup_count)
            if numerator > 0 and denominator > 0:
                self.probability = numerator / denominator
            else:
                self.valid = False

    def _ways(self, index: int, remaining: int) -> int:
        key = (index, remaining)
        if key in self.memo:
            return self.memo[key]
        if index == len(self.tokens):
            return int(remaining == 0)
        token = self.tokens[index]
        lower = self.required[token]
        upper = min(self.pool[token], remaining)
        value = sum(
            math.comb(self.pool[token], amount)
            * math.comb(self.pool[token] - amount, self.followup_draw[token])
            * self._ways(index + 1, remaining - amount)
            for amount in range(lower, upper + 1)
            if self.followup_draw[token] <= self.pool[token] - amount
        )
        self.memo[key] = value
        return value

    def sample(self, rng: random.Random | None) -> tuple[Counter[str] | None, float]:
        if not self.valid:
            return None, 0.0
        if rng is None:
            return None, self.probability
        remaining = self.draw_count
        sampled = Counter()
        for index, token in enumerate(self.tokens):
            lower = self.required[token]
            upper = min(self.pool[token], remaining)
            choices = [
                (
                    amount,
                    math.comb(self.pool[token], amount)
                    * math.comb(self.pool[token] - amount, self.followup_draw[token])
                    * self._ways(index + 1, remaining - amount),
                )
                for amount in range(lower, upper + 1)
                if self.followup_draw[token] <= self.pool[token] - amount
            ]
            mass = sum(weight for _, weight in choices)
            threshold = rng.randrange(mass)
            cumulative = 0
            selected = lower
            for amount, weight in choices:
                cumulative += weight
                if threshold < cumulative:
                    selected = amount
                    break
            if selected:
                sampled[token] = selected
            remaining -= selected
        if remaining != 0:
            return None, 0.0
        return sampled, self.probability


def _conditional_hypergeom_draw(
    pool: Counter[str],
    required: Counter[str],
    draw_count: int,
    rng: random.Random | None,
    *,
    followup_draw: Counter[str] | None = None,
) -> tuple[Counter[str] | None, float]:
    """Sample a physical draw with the exact conditioned hypergeometric mass."""
    return _ConditionalHypergeomSampler(
        pool, required, draw_count, followup_draw
    ).sample(rng)


def _pool_tuple(pool: Counter[str]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted((token, int(amount)) for token, amount in pool.items() if amount))


def _pool_counter(pool: tuple[tuple[str, int], ...]) -> Counter[str]:
    return Counter(dict(pool))


def _resample_persistent_states(
    states: tuple[PersistentRackState, ...], count: int, rng: random.Random
) -> tuple[PersistentRackState, ...]:
    total = sum(max(0.0, state.weight) for state in states)
    if count <= 0 or not states or total <= 0.0:
        return ()
    step = 1.0 / count
    point = rng.random() * step
    index = 0
    cumulative = max(0.0, states[0].weight) / total
    selected: list[PersistentRackState] = []
    for sample_index in range(count):
        target = point + sample_index * step
        while target > cumulative and index + 1 < len(states):
            index += 1
            cumulative += max(0.0, states[index].weight) / total
        state = states[index]
        selected.append(
            PersistentRackState(
                state.remaining_rack,
                state.refill_pool,
                state.refill_count,
                step,
                state.style_log_posterior,
            )
        )
    return tuple(selected)


def _systematic_indices(weights: list[float], count: int, rng: random.Random) -> tuple[int, ...]:
    total = sum(max(0.0, weight) for weight in weights)
    if count <= 0 or not weights or total <= 0.0:
        return ()
    step = 1.0 / count
    point = rng.random() * step
    index = 0
    cumulative = max(0.0, weights[0]) / total
    selected: list[int] = []
    for sample_index in range(count):
        target = point + sample_index * step
        while target > cumulative and index + 1 < len(weights):
            index += 1
            cumulative += max(0.0, weights[index]) / total
        selected.append(index)
    return tuple(selected)


def update_persistent_rack_posterior(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
    previous_particles: Iterable[PersistentRackState] | None,
    *,
    rng: random.Random,
    particle_budget: int = 256,
    temperature: float = 6.0,
    resample_below_ess: float = 128.0,
    history_length: int = 0,
    style_leave_coefficients: tuple[float, ...] | None = None,
    style_prior: tuple[float, ...] | None = None,
) -> RackPosterior:
    """Update a delayed SMC filter using an action-conditioned refill proposal.

    Particles retain the post-play/pre-refill rack and bag. Once the next
    opponent play is observed, propose the previous refill conditioned on
    containing any tiles needed for that play. The exact hypergeometric event
    probability corrects this guided proposal.
    """
    import time

    started = time.perf_counter()

    def initialize(reason: str | None, history: int = 0, valid: int = 0) -> RackPosterior:
        particles = _initial_rack_particles(current_view, particle_budget, rng)
        return RackPosterior(
            particles=particles,
            particle_count=particle_budget if particles else 0,
            effective_sample_size=float(particle_budget if particles else 0),
            sampling_seconds=time.perf_counter() - started,
            updated=reason is None and bool(particles),
            fallback_reason=reason,
            history_length=history,
            valid_particle_count=valid,
        )

    if particle_budget <= 0 or temperature <= 0:
        return initialize("invalid_configuration")
    style_coefficients = tuple(float(x) for x in (style_leave_coefficients or ()))
    if style_coefficients and (
        len(set(style_coefficients)) != len(style_coefficients)
        or any(not math.isfinite(x) or x < 0.0 for x in style_coefficients)
    ):
        return initialize("invalid_style_support")
    if style_prior is not None and not style_coefficients:
        return initialize("style_prior_without_support")
    if style_coefficients:
        from .style_belief import normalize_log_weights

        raw_style_prior = tuple(float(x) for x in (style_prior or (1.0,) * len(style_coefficients)))
        if len(raw_style_prior) != len(style_coefficients) or any(
            not math.isfinite(x) or x <= 0.0 for x in raw_style_prior
        ):
            return initialize("invalid_style_prior")
        style_prior_log = normalize_log_weights(tuple(math.log(x) for x in raw_style_prior))
    else:
        style_prior_log = ()
    if previous_view is None or previous_move is None:
        return initialize(None)
    if previous_view.player != current_view.player:
        return initialize("seat_changed")
    if previous_move.kind != "play" or not previous_move.placements:
        return initialize("own_action_not_play", 0)

    board_before_opponent = previous_view.board.copy()
    for placement in previous_move.placements:
        board_before_opponent.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(board_before_opponent, current_view.board)
    if not opponent_placements:
        # Pass/exchange tile identities are not observable in this view.
        return initialize("no_observed_opponent_play")
    played = _placement_counter(opponent_placements)

    old_own_rack = _counter_rack(previous_view.rack)
    remaining_own_rack = _subtract(old_own_rack, _placement_counter(previous_move.placements))
    if remaining_own_rack is None:
        return initialize("own_play_not_in_rack")
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own_rack)
    if own_draw is None:
        return initialize("own_rack_transition_invalid")

    previous_unseen = Counter(previous_view.unseen)
    current_unseen = Counter(current_view.unseen)
    after_our_draw = _subtract(previous_unseen, own_draw)
    if after_our_draw is None:
        return initialize("own_draw_not_in_unseen")
    expected_unseen = _subtract(after_our_draw, played)
    if expected_unseen is None or expected_unseen != current_unseen:
        return initialize("unseen_transition_mismatch")

    own_draw_count = sum(own_draw.values())
    opponent_draw_count = min(
        sum(played.values()), max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - opponent_draw_count
    expected_rack_size = previous_view.opponent_rack_size - sum(played.values()) + opponent_draw_count
    if current_view.bag_count != expected_bag:
        return initialize("bag_transition_mismatch")
    if current_view.opponent_rack_size != expected_rack_size:
        return initialize("opponent_rack_size_mismatch")

    scored = score_placements(board_before_opponent, opponent_placements, current_view.lexicon)
    observed_move = Move(
        kind="play", placements=opponent_placements, score=scored.score,
        words=scored.words, main_word=scored.main_word,
        direction=scored.direction, row=scored.row, col=scored.col,
    )

    def action_likelihood_update(
        rack: list[Tile], prior_style_log: tuple[float, ...]
    ) -> tuple[float, tuple[float, ...], float | None]:
        if not style_coefficients:
            return (
                _move_likelihood(
                    board_before_opponent, rack, observed_move,
                    lexicon=current_view.lexicon, temperature=temperature,
                ),
                (),
                None,
            )
        from .style_belief import update_style_log_posterior
        style_logs = prior_style_log or style_prior_log
        from .agents import rust_engine_enabled

        if rust_engine_enabled():
            from .native_bridge import native_leave_weighted_softmax_action_probabilities_multi

            likelihoods = tuple(
                probability
                for probability, _ in native_leave_weighted_softmax_action_probabilities_multi(
                    board_before_opponent, rack, observed_move, current_view.lexicon,
                    temperature, style_coefficients,
                )
            )
        else:
            likelihoods = tuple(
                _move_likelihood(
                    board_before_opponent, rack, observed_move,
                    lexicon=current_view.lexicon, temperature=temperature,
                    normalized_softmax=True, leave_coefficient=coefficient,
                )
                for coefficient in style_coefficients
            )
        log_likelihoods = tuple(math.log(x) if x > 0.0 else -math.inf for x in likelihoods)
        try:
            posterior, log_evidence = update_style_log_posterior(style_logs, log_likelihoods)
        except ValueError:
            return 0.0, (), -math.inf
        return math.exp(log_evidence), posterior, log_evidence

    weighted: list[tuple[PersistentRackState, float]] = []
    log_weighted: list[tuple[PersistentRackState, float]] = []
    valid = 0
    normalizer_mass = 0.0
    states = tuple(previous_particles or ())
    persistent = bool(states) and isinstance(states[0], PersistentRackState) and history_length > 0
    if style_coefficients and persistent and any(
        len(state.style_log_posterior) != len(style_coefficients) for state in states
    ):
        return initialize("style_state_width_mismatch")
    if not style_coefficients and any(state.style_log_posterior for state in states):
        return initialize("style_mode_changed")
    persistent_state_valid = 0
    action_supported_ancestors = 0
    supported_ancestors = 0
    positive_move_children = 0

    if persistent:
        ancestors: list[PersistentRackState] = []
        ancestor_masses: list[float] = []
        proposal_samplers: dict[PersistentRackState, _ConditionalHypergeomSampler] = {}
        for state in states:
            prior_weight = max(0.0, float(state.weight))
            remaining_before = Counter(state.remaining_rack)
            refill_pool = _pool_counter(state.refill_pool)
            if state.refill_count < 0 or state.refill_count > sum(refill_pool.values()):
                continue
            if remaining_before + refill_pool != previous_unseen:
                continue
            if sum(remaining_before.values()) + state.refill_count != previous_view.opponent_rack_size:
                continue
            persistent_state_valid += 1
            missing = _subtract(played, remaining_before)
            if missing is None:
                continue
            action_normalizer = _ConditionalHypergeomSampler(
                refill_pool, missing, state.refill_count
            ).probability
            if action_normalizer > 0.0:
                action_supported_ancestors += 1
            proposal_sampler = _ConditionalHypergeomSampler(
                refill_pool, missing, state.refill_count, followup_draw=own_draw
            )
            proposal_normalizer = proposal_sampler.probability
            if proposal_normalizer <= 0.0:
                continue
            if sum(refill_pool.values()) - state.refill_count != previous_view.bag_count:
                continue
            ancestors.append(state)
            ancestor_masses.append(prior_weight * proposal_normalizer)
            proposal_samplers[state] = proposal_sampler
            supported_ancestors += 1

        normalizer_mass = sum(ancestor_masses)
        if normalizer_mass > 0.0:
            parent_indices = _systematic_indices(ancestor_masses, particle_budget, rng)
            for parent_index in parent_indices:
                state = ancestors[parent_index]
                remaining_before = Counter(state.remaining_rack)
                refill_pool = _pool_counter(state.refill_pool)
                missing = _subtract(played, remaining_before)
                if missing is None:
                    continue
                refill, proposal_normalizer = proposal_samplers[state].sample(rng)
                if refill is None or proposal_normalizer <= 0.0:
                    continue
                rack_before = remaining_before.copy()
                rack_before.update(refill)
                bag_before_own = _subtract(refill_pool, refill)
                if bag_before_own is None:
                    continue
                draw_likelihood = _multivariate_hypergeom_likelihood(bag_before_own, own_draw)
                bag_after_own = _subtract(bag_before_own, own_draw)
                remaining_after = _subtract(rack_before, played)
                if draw_likelihood <= 0.0 or bag_after_own is None or remaining_after is None:
                    continue
                move_likelihood, style_log_posterior, log_evidence = action_likelihood_update(
                    _counter_tiles(rack_before), state.style_log_posterior
                )
                if (log_evidence == -math.inf if style_coefficients else move_likelihood <= 0.0) or not math.isfinite(move_likelihood):
                    continue
                positive_move_children += 1
                if remaining_after + bag_after_own != current_unseen:
                    continue
                valid += 1
                # Ancestors were selected proportional to prior_weight * Z_i,
                # and refill is drawn from p(refill, known_draw | required)/Z_i.
                # The remaining importance factor is only the move likelihood.
                weight = move_likelihood
                child = PersistentRackState(
                    tuple(sorted(remaining_after.elements())),
                    _pool_tuple(bag_after_own),
                    opponent_draw_count,
                    weight,
                    style_log_posterior,
                )
                if style_coefficients:
                    log_weighted.append((child, float(log_evidence)))
                else:
                    weighted.append((child, weight))
    else:
        # First observed opponent action: draw the initial rack from public
        # unseen tiles conditioned on containing the observed played multiset.
        # The event probability is the exact importance correction.
        conditioned_sampler = _ConditionalHypergeomSampler(
            previous_unseen, played, previous_view.opponent_rack_size,
            followup_draw=own_draw,
        )
        for _ in range(particle_budget):
            rack, proposal_normalizer = conditioned_sampler.sample(rng)
            if rack is None or proposal_normalizer <= 0.0:
                continue
            bag_before_own = _subtract(previous_unseen, rack)
            if bag_before_own is None:
                continue
            draw_likelihood = _multivariate_hypergeom_likelihood(bag_before_own, own_draw)
            bag_after_own = _subtract(bag_before_own, own_draw)
            remaining_after = _subtract(rack, played)
            if draw_likelihood <= 0.0 or bag_after_own is None or remaining_after is None:
                continue
            move_likelihood, style_log_posterior, log_evidence = action_likelihood_update(
                _counter_tiles(rack), style_prior_log
            )
            if style_coefficients:
                if log_evidence == -math.inf:
                    continue
                log_weight = math.log(proposal_normalizer / particle_budget) + float(log_evidence)
                weight = math.exp(log_weight) if log_weight > -745.0 else 0.0
            else:
                weight = proposal_normalizer * move_likelihood / particle_budget
                log_weight = -math.inf
            if (weight <= 0.0 and not style_coefficients) or not math.isfinite(weight):
                continue
            if remaining_after + bag_after_own != current_unseen:
                continue
            valid += 1
            normalizer_mass += proposal_normalizer / particle_budget
            weighted.append(
                (
                    PersistentRackState(
                        tuple(sorted(remaining_after.elements())),
                        _pool_tuple(bag_after_own),
                        opponent_draw_count,
                        weight,
                        style_log_posterior,
                    ),
                    weight,
                )
            )

    if log_weighted:
        maximum_log_weight = max(log_weight for _, log_weight in log_weighted)
        weighted = [
            (state, math.exp(log_weight - maximum_log_weight))
            for state, log_weight in log_weighted
        ]

    total = sum(weight for _, weight in weighted)
    if valid < 16 or total <= 0.0:
        if persistent and persistent_state_valid == 0:
            reason = "persistent_state_invariant_failure"
        elif persistent and supported_ancestors == 0 and action_supported_ancestors == 0:
            reason = "guided_refill_action_no_support"
        elif persistent and supported_ancestors == 0:
            reason = "guided_refill_known_draw_conflict"
        elif persistent and positive_move_children == 0:
            reason = "observed_move_likelihood_zero"
        else:
            reason = "persistent_posterior_below_16"
        return initialize(reason, valid=valid)
    normalized_states = tuple(
        PersistentRackState(
            state.remaining_rack,
            state.refill_pool,
            state.refill_count,
            weight / total,
            state.style_log_posterior,
        )
        for state, weight in weighted
    )
    ess = 1.0 / sum(state.weight * state.weight for state in normalized_states)
    resampling_events = 0
    current_racks: list[tuple[tuple[str, ...], float]] = []
    for state in normalized_states:
        pool = _pool_counter(state.refill_pool)
        refill = _sample_tokens(pool, state.refill_count, rng)
        if refill is None:
            continue
        rack = Counter(state.remaining_rack)
        rack.update(refill)
        if sum(rack.values()) != current_view.opponent_rack_size:
            continue
        if _subtract(current_unseen, rack) is None:
            continue
        current_racks.append((tuple(sorted(rack.elements())), state.weight))
    if len(current_racks) < 16:
        return initialize("persistent_predictive_rack_invalid", valid=len(current_racks))
    # Resample the rack worlds supplied to search when their ESS is low, but
    # retain the unresampled weighted latent states. The next observation uses
    # those states for action-conditioned ancestor selection, so a search-world
    # resample cannot erase rare rack remainders needed by future plays.
    if ess < resample_below_ess:
        current_racks = list(systematic_resample(current_racks, particle_budget, rng=rng))
        ess = float(particle_budget)
        resampling_events = 1
    return RackPosterior(
        particles=tuple(current_racks),
        particle_count=len(current_racks),
        effective_sample_size=ess,
        sampling_seconds=time.perf_counter() - started,
        updated=True,
        resampling_events=resampling_events,
        history_length=history_length + 1,
        valid_particle_count=valid,
        persistent_states=normalized_states,
        proposal_normalizer_mean=normalizer_mass,
    )


def _move_likelihood(
    board: Board,
    rack: list[Tile],
    observed_move: Move,
    *,
    lexicon,
    temperature: float,
    normalized_softmax: bool = False,
    leave_coefficient: float = 1.0,
) -> float:
    """Likelihood of an observed action under this rack and a static-equity policy."""
    if not math.isfinite(leave_coefficient) or leave_coefficient < 0.0:
        raise ValueError("leave_coefficient must be finite and nonnegative")
    if leave_coefficient != 1.0 and not normalized_softmax:
        raise ValueError("leave_coefficient requires normalized_softmax")
    if normalized_softmax:
        from .native_bridge import (
            native_leave_weighted_softmax_action_probability,
            native_softmax_action_probability,
        )
        from .agents import rust_engine_enabled

        if rust_engine_enabled():
            if leave_coefficient != 1.0:
                probability, _ = native_leave_weighted_softmax_action_probability(
                    board, rack, observed_move, lexicon, temperature, leave_coefficient
                )
                return probability
            probability, _ = native_softmax_action_probability(
                board, rack, observed_move, lexicon, temperature
            )
            return probability
        from .moves import generate_plays

        plays = generate_plays(board, rack, lexicon)
        if not plays:
            return 0.0
        values = [
            equity(board, rack, move, lexicon_name=lexicon.name)
            + (leave_coefficient - 1.0)
            * leave_value(remaining_letters(rack, move.placements), lexicon_name=lexicon.name)
            for move in plays
        ]
        observed_key = _move_key(observed_move)
        actual = next((i for i, move in enumerate(plays) if _move_key(move) == observed_key), None)
        if actual is None:
            return 0.0
        maximum = max(values)
        denominator = sum(math.exp((value - maximum) / temperature) for value in values)
        return math.exp((values[actual] - maximum) / temperature) / denominator

    from .native_bridge import native_best_play_static_equity
    from .agents import rust_engine_enabled

    if rust_engine_enabled():
        best = native_best_play_static_equity(board, rack, lexicon).best
    else:
        from .moves import generate_plays

        plays = generate_plays(board, rack, lexicon)
        best = max(
            plays,
            key=lambda move: (equity(board, rack, move, lexicon_name=lexicon.name), move.score, tie_key(move)),
            default=None,
        )
    if best is None:
        return 0.0
    observed_value = equity(board, rack, observed_move, lexicon_name=lexicon.name)
    best_value = equity(board, rack, best, lexicon_name=lexicon.name)
    return math.exp(min(0.0, (observed_value - best_value) / temperature))


def _move_likelihood_batch(
    board: Board,
    racks: list[list[Tile]],
    observed_move: Move,
    *,
    lexicon,
    temperature: float,
    gaddag_movegen: bool = False,
    leave_coefficient: float = 1.0,
    temperature_mixture: tuple[tuple[float, float], ...] | None = None,
) -> list[float]:
    """Evaluate normalized all-legal action likelihoods for a rack batch."""
    from .agents import rust_engine_enabled

    if temperature_mixture is not None:
        if leave_coefficient != 1.0 or gaddag_movegen:
            raise ValueError("temperature mixtures require standard shared-superrack equity")
        temperatures = tuple(float(t) for t, _ in temperature_mixture)
        weights = tuple(float(w) for _, w in temperature_mixture)
        if (not temperatures or any(not math.isfinite(t) or t <= 0.0 for t in temperatures)
                or any(not math.isfinite(w) or w < 0.0 for w in weights)
                or abs(math.fsum(weights) - 1.0) > 1e-10):
            raise ValueError("invalid normalized temperature mixture")
        if rust_engine_enabled():
            from .native_bridge import native_softmax_action_probabilities_shared_superrack_multi_temperature

            multi = native_softmax_action_probabilities_shared_superrack_multi_temperature(
                board, racks, observed_move, lexicon, temperatures
            )
            return [
                math.fsum(probability * weight for probability, weight in zip(probabilities, weights))
                for probabilities, _ in multi
            ]
        result = []
        for rack in racks:
            likelihoods = [
                _move_likelihood(
                    board, rack, observed_move, lexicon=lexicon,
                    temperature=t, normalized_softmax=True,
                )
                for t in temperatures
            ]
            result.append(math.fsum(p * w for p, w in zip(likelihoods, weights)))
        return result

    if rust_engine_enabled():
        from .native_bridge import (
            native_gaddag_softmax_action_probabilities,
            native_leave_weighted_softmax_action_probabilities,
            native_softmax_action_probabilities,
        )

        if leave_coefficient != 1.0:
            # The M642 likelihood currently uses the standard trie path; full support
            # and action identities are unchanged by the move-generator choice.
            return [
                probability
                for probability, _ in native_leave_weighted_softmax_action_probabilities(
                    board, racks, observed_move, lexicon, temperature, leave_coefficient
                )
            ]

        likelihood_fn = (
            native_gaddag_softmax_action_probabilities
            if gaddag_movegen else native_softmax_action_probabilities
        )

        return [
            probability
            for probability, _ in likelihood_fn(
                board, racks, observed_move, lexicon, temperature
            )
        ]
    return [
        _move_likelihood(
            board, rack, observed_move, lexicon=lexicon,
            temperature=temperature, normalized_softmax=True,
            leave_coefficient=leave_coefficient,
        )
        for rack in racks
    ]


def _physical_rack_prior_importance(
    residual_pool: Counter,
    played: Counter,
    residual_rack: Counter,
) -> float:
    """Importance correction from residual subset proposals to full-rack prior.

    Proposals draw the residual old rack uniformly as physical subsets from
    ``residual_pool``. The target prior draws the complete pre-play rack from
    ``residual_pool + played`` and conditions on containing ``played``. Up to
    constants shared by every proposal, the Radon-Nikodym ratio is the full
    rack multiset multiplicity divided by the residual proposal multiplicity.
    """
    tokens = set(residual_pool) | set(played) | set(residual_rack)
    numerator = 1
    denominator = 1
    for token in tokens:
        residual_count = int(residual_rack.get(token, 0))
        played_count = int(played.get(token, 0))
        available = int(residual_pool.get(token, 0))
        if residual_count > available:
            return 0.0
        numerator *= math.comb(available + played_count, residual_count + played_count)
        denominator *= math.comb(available, residual_count)
    return numerator / denominator


def _move_likelihood_batch_budgeted(
    board: Board,
    racks: list[list[Tile]],
    observed_move: Move,
    *,
    lexicon,
    temperature: float,
    budget_seconds: float,
    leave_coefficient: float = 1.0,
) -> tuple[list[float], bool]:
    from .native_bridge import (
        native_leave_weighted_softmax_action_probabilities_budgeted,
        native_softmax_action_probabilities_budgeted,
    )

    if leave_coefficient == 1.0:
        values, complete = native_softmax_action_probabilities_budgeted(
            board, racks, observed_move, lexicon, temperature, budget_seconds
        )
    else:
        values, complete = native_leave_weighted_softmax_action_probabilities_budgeted(
            board, racks, observed_move, lexicon, temperature,
            leave_coefficient, budget_seconds,
        )
    return ([probability for probability, _ in values], complete)


def _move_key(move: Move) -> tuple:
    return tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))


def _counterfactual_choice_supported(board: Board, rack: list[Tile], observed_move: Move, lexicon) -> bool:
    """Hard support rule: observed play is static-equity top three or within 15 score points of top play."""
    from .native_bridge import native_topk_static_equity

    ranked = native_topk_static_equity(board, rack, lexicon, 3)
    if not ranked:
        return False
    return (
        any(_move_key(move) == _move_key(observed_move) for _, move in ranked)
        or abs(ranked[0][1].score - observed_move.score) <= 15
    )


def observed_action_bag_before(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
) -> int | None:
    """Return the public bag count immediately before the observed opponent action.

    ``previous_view`` is before our own preceding move. Recover our refill from
    the rack transition, then subtract it from that bag count. The posterior
    updater independently validates the full board/unseen/bag transition.
    """
    if previous_view is None or previous_move is None or previous_move.kind != "play":
        return None
    old_own_rack = _counter_rack(previous_view.rack)
    remaining_own_rack = _subtract(old_own_rack, _placement_counter(previous_move.placements))
    if remaining_own_rack is None:
        return None
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own_rack)
    if own_draw is None:
        return None
    return max(0, int(previous_view.bag_count) - sum(own_draw.values()))


def phase_conditioned_action_temperature(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
) -> float:
    """M639's frozen high-phase T6 / otherwise T3 schedule."""
    observed_bag = observed_action_bag_before(previous_view, previous_move, current_view)
    if observed_bag is not None and observed_bag >= 10 and current_view.bag_count >= 10:
        return 6.0
    return 3.0


def update_rack_posterior(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
    *,
    rng: random.Random,
    particle_budget: int = 256,
    temperature: float = 6.0,
    leave_coefficient: float = 1.0,
    counterfactual_choice_filter: bool = False,
    normalized_softmax: bool = False,
    batch_normalized_softmax: bool = False,
    gaddag_movegen: bool = False,
    adaptive_ess_threshold: float | None = None,
    adaptive_batch_size: int = 16,
    max_particle_budget: int | None = None,
    max_inference_seconds: float | None = None,
    inference_batch_size: int = 1,
    deadline_aware_batch: bool = False,
    diagnostic_expose_partial: bool = False,
    physical_prior_correction: bool = False,
    temperature_mixture: tuple[tuple[float, float], ...] | None = None,
) -> RackPosterior:
    """Infer current opponent racks from the last observed public play.

    Only board/rack/unseen/bag transitions are used. Opponent refill letters
    are sampled from each particle's own residual bag; they are never inferred
    from the public unseen multiset, which combines bag and hidden rack.
    """
    import time

    started = time.perf_counter()

    def fallback(reason: str, count: int = 0) -> RackPosterior:
        return RackPosterior((), count, 0.0, time.perf_counter() - started, False, reason)

    if previous_view is None or previous_move is None:
        return fallback("no_previous_action")
    if previous_view.player != current_view.player:
        return fallback("seat_changed")
    if previous_move.kind != "play" or not previous_move.placements:
        return fallback("own_action_not_play")
    if (particle_budget <= 0 or temperature <= 0
            or not math.isfinite(leave_coefficient) or leave_coefficient < 0.0):
        return fallback("invalid_configuration")
    if (
        max_inference_seconds is not None
        and (not math.isfinite(max_inference_seconds) or max_inference_seconds < 0.0)
    ) or inference_batch_size <= 0:
        return fallback("invalid_inference_budget_configuration")
    if deadline_aware_batch and (
        max_inference_seconds is None or not batch_normalized_softmax or not normalized_softmax
    ):
        return fallback("invalid_deadline_aware_configuration")
    if temperature_mixture is not None and (
        not normalized_softmax or not batch_normalized_softmax
        or counterfactual_choice_filter or leave_coefficient != 1.0
        or deadline_aware_batch
    ):
        return fallback("invalid_temperature_mixture_configuration")

    board_before_opponent = previous_view.board.copy()
    for placement in previous_move.placements:
        board_before_opponent.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(board_before_opponent, current_view.board)
    if not opponent_placements:
        return fallback("no_observed_opponent_play")
    played = _placement_counter(opponent_placements)

    old_own_rack = _counter_rack(previous_view.rack)
    remaining_own_rack = _subtract(old_own_rack, _placement_counter(previous_move.placements))
    if remaining_own_rack is None:
        return fallback("own_play_not_in_rack")
    current_own_rack = _counter_rack(current_view.rack)
    own_draw = _difference(current_own_rack, remaining_own_rack)
    if own_draw is None:
        return fallback("own_rack_transition_invalid")

    previous_unseen = Counter(previous_view.unseen)
    current_unseen = Counter(current_view.unseen)
    after_our_draw = _subtract(previous_unseen, own_draw)
    if after_our_draw is None:
        return fallback("own_draw_not_in_unseen")
    expected_unseen = _subtract(after_our_draw, played)
    if expected_unseen is None or expected_unseen != current_unseen:
        return fallback("unseen_transition_mismatch")

    own_draw_count = sum(own_draw.values())
    opponent_draw_count = min(
        sum(played.values()), max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - opponent_draw_count
    expected_opponent_rack_size = (
        previous_view.opponent_rack_size - sum(played.values()) + opponent_draw_count
    )
    if current_view.bag_count != expected_bag:
        return fallback("bag_transition_mismatch")
    if current_view.opponent_rack_size != expected_opponent_rack_size:
        return fallback("opponent_rack_size_mismatch")

    old_rack_size = previous_view.opponent_rack_size
    remaining_size = old_rack_size - sum(played.values())
    pool_for_old_rack = _subtract(after_our_draw, played)
    if remaining_size < 0 or pool_for_old_rack is None:
        return fallback("played_tiles_exceed_old_rack")

    scored = score_placements(
        board_before_opponent,
        opponent_placements,
        current_view.lexicon,
    )
    observed_move = Move(
        kind="play",
        placements=opponent_placements,
        score=scored.score,
        words=scored.words,
        main_word=scored.main_word,
        direction=scored.direction,
        row=scored.row,
        col=scored.col,
    )

    if adaptive_ess_threshold is not None:
        if (
            adaptive_ess_threshold <= 0.0
            or adaptive_batch_size <= 0
            or max_particle_budget is None
            or max_particle_budget < particle_budget
        ):
            return fallback("invalid_adaptive_configuration")
        proposal_batches = [particle_budget]
        remaining_budget = max_particle_budget - particle_budget
        while remaining_budget > 0:
            next_batch = min(adaptive_batch_size, remaining_budget)
            proposal_batches.append(next_batch)
            remaining_budget -= next_batch
    else:
        batch_size = inference_batch_size if max_inference_seconds is not None else particle_budget
        proposal_batches = []
        remaining = particle_budget
        while remaining > 0:
            batch_count = min(batch_size, remaining)
            proposal_batches.append(batch_count)
            remaining -= batch_count

    weighted: dict[tuple[str, ...], float] = {}
    physical_prior_weighted: dict[tuple[str, ...], float] = {}
    diagnostic_proposals: Counter[tuple[str, ...]] = Counter()
    processed = 0
    survivor_count = 0
    adaptive_batches = 0
    adaptive_stop_reason = None
    inference_budget_exhausted = False
    for batch_index, batch_count in enumerate(proposal_batches):
        if (
            max_inference_seconds is not None
            and time.perf_counter() - started >= max_inference_seconds
        ):
            inference_budget_exhausted = True
            break
        pending_batch: list[tuple[tuple[str, ...], list[Tile], float]] = []
        for _ in range(batch_count):
            additional = _sample_tokens(pool_for_old_rack, remaining_size, rng)
            if additional is None:
                continue
            old_rack_tokens = [token for token, amount in sorted(played.items()) for _ in range(amount)]
            old_rack_tokens.extend(additional)
            old_rack = [Tile("?", True) if token == "?" else Tile(token) for token in old_rack_tokens]
            old_rack_counts = Counter(old_rack_tokens)
            residual_bag = _subtract(after_our_draw, old_rack_counts)
            if residual_bag is None:
                continue
            refill = _sample_tokens(residual_bag, opponent_draw_count, rng)
            if refill is None:
                continue
            current_rack_counts = _subtract(old_rack_counts, played)
            if current_rack_counts is None:
                continue
            current_rack_counts.update(refill)
            if sum(current_rack_counts.values()) != current_view.opponent_rack_size:
                continue
            if _subtract(current_unseen, current_rack_counts) is None:
                continue
            current_key = tuple(sorted(current_rack_counts.elements()))
            prior_weight = (
                _physical_rack_prior_importance(
                    pool_for_old_rack,
                    played,
                    _subtract(old_rack_counts, played) or Counter(),
                )
                if physical_prior_correction else 1.0
            )
            if not math.isfinite(prior_weight) or prior_weight <= 0.0:
                continue
            if physical_prior_correction:
                physical_prior_weighted[current_key] = (
                    physical_prior_weighted.get(current_key, 0.0) + prior_weight
                )
            if normalized_softmax and batch_normalized_softmax and not counterfactual_choice_filter:
                pending_batch.append((current_key, old_rack, prior_weight))
                processed += 1
                continue
            if counterfactual_choice_filter:
                weight = 1.0 if _counterfactual_choice_supported(
                    board_before_opponent, old_rack, observed_move, current_view.lexicon
                ) else 0.0
            else:
                likelihood_args = {
                    "lexicon": current_view.lexicon,
                    "temperature": temperature,
                    "normalized_softmax": normalized_softmax,
                }
                if leave_coefficient != 1.0:
                    likelihood_args["leave_coefficient"] = leave_coefficient
                weight = _move_likelihood(
                    board_before_opponent, old_rack, observed_move, **likelihood_args
                )
            processed += 1
            weight *= prior_weight
            if weight <= 0.0 or not math.isfinite(weight):
                continue
            survivor_count += 1
            weighted[current_key] = weighted.get(current_key, 0.0) + weight

        if pending_batch:
            if deadline_aware_batch:
                remaining_seconds = max(
                    0.0,
                    max_inference_seconds - (time.perf_counter() - started),
                )
                budgeted_args = {
                    "lexicon": current_view.lexicon,
                    "temperature": temperature,
                    "budget_seconds": remaining_seconds,
                }
                if leave_coefficient != 1.0:
                    budgeted_args["leave_coefficient"] = leave_coefficient
                likelihoods, batch_complete = _move_likelihood_batch_budgeted(
                    board_before_opponent,
                    [rack for _, rack, _ in pending_batch],
                    observed_move,
                    **budgeted_args,
                )
            else:
                likelihoods = _move_likelihood_batch(
                    board_before_opponent,
                    [rack for _, rack, _ in pending_batch],
                    observed_move,
                    lexicon=current_view.lexicon,
                    temperature=temperature,
                    gaddag_movegen=gaddag_movegen,
                    leave_coefficient=leave_coefficient,
                    temperature_mixture=temperature_mixture,
                )
                batch_complete = True
            if len(likelihoods) != len(pending_batch):
                if not deadline_aware_batch or len(likelihoods) > len(pending_batch):
                    raise RuntimeError("batched likelihood count differs from rack proposal count")
                processed -= len(pending_batch) - len(likelihoods)
            for (current_key, _, prior_weight), weight in zip(pending_batch, likelihoods):
                if diagnostic_expose_partial:
                    diagnostic_proposals[current_key] += 1
                if weight <= 0.0 or not math.isfinite(weight):
                    continue
                survivor_count += 1
                weighted[current_key] = weighted.get(current_key, 0.0) + weight * prior_weight
            if (temperature_mixture is not None and max_inference_seconds is not None
                    and time.perf_counter() - started >= max_inference_seconds):
                inference_budget_exhausted = True
                break
            if not batch_complete:
                inference_budget_exhausted = True
                break

        adaptive_batches += 1
        if (
            max_inference_seconds is not None
            and batch_index + 1 < len(proposal_batches)
            and time.perf_counter() - started >= max_inference_seconds
        ):
            inference_budget_exhausted = True
            break
        if adaptive_ess_threshold is not None and weighted:
            batch_total = sum(weighted.values())
            batch_square_sum = sum(weight * weight for weight in weighted.values())
            batch_ess = batch_total * batch_total / batch_square_sum if batch_square_sum > 0.0 else 0.0
            if batch_ess >= adaptive_ess_threshold:
                adaptive_stop_reason = "ess_threshold"
                break
    if adaptive_ess_threshold is not None and adaptive_stop_reason is None:
        adaptive_stop_reason = "max_particle_budget"

    total_weight = sum(weighted.values())
    physical_prior_total = sum(physical_prior_weighted.values())
    if inference_budget_exhausted:
        result = fallback("inference_budget_exhausted", processed)
        if diagnostic_expose_partial and total_weight > 0.0:
            partial = tuple(
                (rack, weight / total_weight)
                for rack, weight in sorted(weighted.items())
            )
            return RackPosterior(
                **{
                    **result.__dict__,
                    "diagnostic_partial_particles": partial,
                    "diagnostic_proposal_counts": tuple(sorted(diagnostic_proposals.items())),
                    "diagnostic_physical_prior_particles": tuple(
                        (rack, weight / physical_prior_total)
                        for rack, weight in sorted(physical_prior_weighted.items())
                    ) if physical_prior_total > 0.0 else (),
                }
            )
        if diagnostic_expose_partial:
            return RackPosterior(
                **{
                    **result.__dict__,
                    "diagnostic_proposal_counts": tuple(sorted(diagnostic_proposals.items())),
                    "diagnostic_physical_prior_particles": tuple(
                        (rack, weight / physical_prior_total)
                        for rack, weight in sorted(physical_prior_weighted.items())
                    ) if physical_prior_total > 0.0 else (),
                }
            )
        return result
    if counterfactual_choice_filter and survivor_count < 16:
        return fallback("counterfactual_support_below_16", processed)
    if not weighted or total_weight <= 0.0:
        return fallback("posterior_empty", processed)
    normalized = tuple(
        (rack, weight / total_weight)
        for rack, weight in sorted(weighted.items())
    )
    sum_squares = sum(weight * weight for _, weight in normalized)
    ess = 1.0 / sum_squares if sum_squares > 0 else 0.0
    return RackPosterior(
        normalized,
        processed,
        ess,
        time.perf_counter() - started,
        True,
        choice_survivors=survivor_count if counterfactual_choice_filter else 0,
        adaptive_batches=adaptive_batches if adaptive_ess_threshold is not None else 0,
        adaptive_stop_reason=adaptive_stop_reason,
        diagnostic_partial_particles=(
            normalized if diagnostic_expose_partial else ()
        ),
        diagnostic_proposal_counts=(
            tuple(sorted(diagnostic_proposals.items())) if diagnostic_expose_partial else ()
        ),
        diagnostic_physical_prior_particles=(
            tuple(
                (rack, weight / physical_prior_total)
                for rack, weight in sorted(physical_prior_weighted.items())
            )
            if diagnostic_expose_partial and physical_prior_total > 0.0
            else ()
        ),
    )


def update_resample_move_rack_posterior(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
    *,
    rng: random.Random,
    particle_budget: int = 128,
    temperature: float = 6.0,
    move_proposals_per_particle: int = 1,
    inference_budget_seconds: float = 4.0,
) -> RackPosterior:
    """Infer a one-step rack posterior with exact draw chronology + MH moves.

    The target over the opponent's old rack R is proportional to its physical
    multiset mass from the previous unseen pool, the likelihood of our known
    refill draw from the residual bag, and the fixed public-play likelihood.
    The opponent's new refill is drawn only after the observed play is
    accounted for.
    """
    import time

    started = time.perf_counter()
    deadline = started + max(0.0, inference_budget_seconds)
    eligible = False

    def fallback(reason: str, processed: int = 0) -> RackPosterior:
        return RackPosterior(
            (),
            processed,
            0.0,
            time.perf_counter() - started,
            False,
            fallback_reason=reason,
            valid_particle_count=processed,
            resample_move_eligible=eligible,
        )

    if particle_budget <= 0 or move_proposals_per_particle < 0 or temperature <= 0:
        return fallback("invalid_configuration")
    if previous_view is None or previous_move is None:
        return fallback("no_previous_action")
    if previous_view.player != current_view.player:
        return fallback("seat_changed")
    if previous_move.kind != "play" or not previous_move.placements:
        return fallback("own_action_not_play")

    board_before_opponent = previous_view.board.copy()
    for placement in previous_move.placements:
        board_before_opponent.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(
        board_before_opponent, current_view.board
    )
    if not opponent_placements:
        return fallback("no_observed_opponent_play")
    eligible = True
    played = _placement_counter(opponent_placements)

    remaining_own_rack = _subtract(
        _counter_rack(previous_view.rack), _placement_counter(previous_move.placements)
    )
    if remaining_own_rack is None:
        return fallback("own_play_not_in_rack")
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own_rack)
    if own_draw is None:
        return fallback("own_rack_transition_invalid")

    unseen = Counter(previous_view.unseen)
    current_unseen = Counter(current_view.unseen)
    unseen_after_own_draw = _subtract(unseen, own_draw)
    if unseen_after_own_draw is None:
        return fallback("own_draw_not_in_unseen")
    expected_unseen = _subtract(unseen_after_own_draw, played)
    if expected_unseen is None or expected_unseen != current_unseen:
        return fallback("unseen_transition_mismatch")

    own_draw_count = sum(own_draw.values())
    played_count = sum(played.values())
    opponent_draw_count = min(
        played_count, max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - opponent_draw_count
    expected_rack_size = previous_view.opponent_rack_size - played_count + opponent_draw_count
    if current_view.bag_count != expected_bag:
        return fallback("bag_transition_mismatch")
    if current_view.opponent_rack_size != expected_rack_size:
        return fallback("opponent_rack_size_mismatch")
    rack_size = previous_view.opponent_rack_size
    if sum(unseen.values()) != rack_size + previous_view.bag_count:
        return fallback("unseen_inventory_mismatch")

    scored = score_placements(
        board_before_opponent, opponent_placements, current_view.lexicon
    )
    observed_move = Move(
        kind="play",
        placements=opponent_placements,
        score=scored.score,
        words=scored.words,
        main_word=scored.main_word,
        direction=scored.direction,
        row=scored.row,
        col=scored.col,
    )

    weighted_racks: list[tuple[tuple[str, ...], float]] = []
    processed = 0
    proposal_attempts = 0
    proposal_limit = particle_budget * 32
    while len(weighted_racks) < particle_budget and proposal_attempts < proposal_limit:
        if time.perf_counter() >= deadline:
            break
        proposal_attempts += 1
        rack, _ = _conditional_hypergeom_draw(unseen, played, rack_size, rng)
        if rack is None:
            continue
        bag = _subtract(unseen, rack)
        if bag is None:
            continue
        own_draw_likelihood = _multivariate_hypergeom_likelihood(bag, own_draw)
        if own_draw_likelihood <= 0.0:
            processed += 1
            continue
        rack_tiles = _counter_tiles(rack)
        action_likelihood = _move_likelihood(
            board_before_opponent,
            rack_tiles,
            observed_move,
            lexicon=current_view.lexicon,
            temperature=temperature,
        )
        processed += 1
        weight = own_draw_likelihood * action_likelihood
        if weight > 0.0 and math.isfinite(weight):
            weighted_racks.append(
                (tuple(sorted(rack.elements())), weight)
            )
    if not weighted_racks:
        return fallback("inference_deadline_before_population", processed)
    total_weight = sum(weight for _, weight in weighted_racks)
    if total_weight <= 0.0:
        return fallback("posterior_empty", processed)
    normalized_weights = [weight / total_weight for _, weight in weighted_racks]
    ess_before = 1.0 / sum(weight * weight for weight in normalized_weights)
    unique_before = len({rack for rack, _ in weighted_racks})
    population_size = len(weighted_racks)
    population_complete = population_size == particle_budget
    resampled = systematic_resample(weighted_racks, population_size, rng=rng)
    if not resampled:
        return fallback("posterior_resample_empty", processed)

    moved: list[tuple[str, ...]] = []
    attempted = accepted = 0
    complete = True
    deadline_hit = False
    for rack_tokens, _ in resampled:
        rack = Counter(rack_tokens)
        current_likelihood = _move_likelihood(
            board_before_opponent,
            _counter_tiles(rack),
            observed_move,
            lexicon=current_view.lexicon,
            temperature=temperature,
        )
        for _ in range(move_proposals_per_particle):
            if time.perf_counter() >= deadline:
                complete = False
                deadline_hit = True
                break
            leave = _subtract(rack, played)
            bag = _subtract(unseen, rack)
            if leave is None or bag is None or not leave or not bag:
                attempted += 1
                continue
            leave_tokens = [token for token, amount in leave.items() for _ in range(amount)]
            bag_tokens = [token for token, amount in bag.items() for _ in range(amount)]
            out_token = rng.choice(leave_tokens)
            in_token = rng.choice(bag_tokens)
            attempted += 1
            if out_token == in_token:
                accepted += 1
                continue
            proposed = rack.copy()
            proposed[out_token] -= 1
            if proposed[out_token] == 0:
                del proposed[out_token]
            proposed[in_token] += 1
            proposed_bag = _subtract(unseen, proposed)
            if proposed_bag is None or _subtract(proposed_bag, own_draw) is None:
                continue
            proposed_likelihood = _move_likelihood(
                board_before_opponent,
                _counter_tiles(proposed),
                observed_move,
                lexicon=current_view.lexicon,
                temperature=temperature,
            )
            log_alpha = _rack_swap_log_acceptance_from_likelihoods(
                unseen,
                rack,
                proposed,
                own_draw,
                current_likelihood,
                proposed_likelihood,
                out_token,
                in_token,
                played,
            )
            if math.log(max(rng.random(), 1e-300)) < log_alpha:
                rack = proposed
                current_likelihood = proposed_likelihood
                accepted += 1
        moved.append(tuple(sorted(rack.elements())))
        if deadline_hit:
            break
    if not population_complete:
        complete = False

    if not moved:
        return fallback("resample_move_empty", processed)
    # If the deadline interrupted rejuvenation, retain untouched resampled
    # particles for the remaining population so all samples stay valid.
    if len(moved) < particle_budget:
        moved.extend(rack for rack, _ in resampled[len(moved):])
    unique_after = len(set(moved))

    current_racks: list[tuple[str, ...]] = []
    for rack_tokens in moved:
        if time.perf_counter() >= deadline and complete:
            complete = False
        rack = Counter(rack_tokens)
        residual_bag = _subtract(unseen, rack)
        if residual_bag is None:
            continue
        bag_after_own_draw = _subtract(residual_bag, own_draw)
        if bag_after_own_draw is None:
            continue
        refill = _sample_tokens(bag_after_own_draw, opponent_draw_count, rng)
        if refill is None:
            continue
        current_rack = _subtract(rack, played)
        if current_rack is None:
            continue
        current_rack.update(refill)
        if sum(current_rack.values()) != current_view.opponent_rack_size:
            continue
        if _subtract(current_unseen, current_rack) is None:
            continue
        current_racks.append(tuple(sorted(current_rack.elements())))
    if not current_racks:
        return fallback("posterior_transition_empty", processed)

    particle_weight = 1.0 / len(current_racks)
    aggregated: dict[tuple[str, ...], float] = {}
    for rack in current_racks:
        aggregated[rack] = aggregated.get(rack, 0.0) + particle_weight
    sum_squares = sum(weight * weight for weight in aggregated.values())
    ess_after = 1.0 / sum_squares if sum_squares else 0.0
    normalized = tuple(sorted(aggregated.items()))
    return RackPosterior(
        particles=normalized,
        particle_count=len(current_racks),
        effective_sample_size=ess_after,
        sampling_seconds=time.perf_counter() - started,
        updated=True,
        valid_particle_count=processed,
        resampling_events=1,
        history_length=1,
        resample_move_attempted=attempted,
        resample_move_accepted=accepted,
        resample_move_unique_before=unique_before,
        resample_move_unique_after=unique_after,
        resample_move_ess_before=ess_before,
        resample_move_ess_after=ess_after,
        resample_move_complete=complete,
        resample_move_eligible=True,
    )


def update_draw_conditioned_rack_posterior(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
    *,
    rng: random.Random,
    particle_budget: int = 128,
    temperature: float = 6.0,
    inference_budget_seconds: float = 3.0,
) -> RackPosterior:
    """Use an exact proposal conditioned on the known own refill draw.

    The old rack is sampled with mass proportional to its physical deal count
    times the physical probability mass of the known own draw from the
    residual pool, while requiring the public played tiles. Importance weights
    therefore contain only the unchanged public-action likelihood.
    """
    import time

    started = time.perf_counter()
    deadline = started + max(0.0, inference_budget_seconds)
    eligible = False

    def fallback(reason: str, processed: int = 0) -> RackPosterior:
        return RackPosterior(
            (), processed, 0.0, time.perf_counter() - started, False,
            fallback_reason=reason,
            valid_particle_count=processed,
            draw_conditioned_eligible=eligible,
        )

    if particle_budget <= 0 or temperature <= 0:
        return fallback("invalid_configuration")
    if previous_view is None or previous_move is None:
        return fallback("no_previous_action")
    if previous_view.player != current_view.player:
        return fallback("seat_changed")
    if previous_move.kind != "play" or not previous_move.placements:
        return fallback("own_action_not_play")

    board_before_opponent = previous_view.board.copy()
    for placement in previous_move.placements:
        board_before_opponent.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(
        board_before_opponent, current_view.board
    )
    if not opponent_placements:
        return fallback("no_observed_opponent_play")
    eligible = True
    played = _placement_counter(opponent_placements)

    remaining_own_rack = _subtract(
        _counter_rack(previous_view.rack), _placement_counter(previous_move.placements)
    )
    if remaining_own_rack is None:
        return fallback("own_play_not_in_rack")
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own_rack)
    if own_draw is None:
        return fallback("own_rack_transition_invalid")

    unseen = Counter(previous_view.unseen)
    current_unseen = Counter(current_view.unseen)
    unseen_after_own_draw = _subtract(unseen, own_draw)
    if unseen_after_own_draw is None:
        return fallback("own_draw_not_in_unseen")
    expected_unseen = _subtract(unseen_after_own_draw, played)
    if expected_unseen is None or expected_unseen != current_unseen:
        return fallback("unseen_transition_mismatch")

    own_draw_count = sum(own_draw.values())
    played_count = sum(played.values())
    opponent_draw_count = min(
        played_count, max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - opponent_draw_count
    expected_rack_size = previous_view.opponent_rack_size - played_count + opponent_draw_count
    if current_view.bag_count != expected_bag:
        return fallback("bag_transition_mismatch")
    if current_view.opponent_rack_size != expected_rack_size:
        return fallback("opponent_rack_size_mismatch")
    if sum(unseen.values()) != previous_view.opponent_rack_size + previous_view.bag_count:
        return fallback("unseen_inventory_mismatch")

    scored = score_placements(
        board_before_opponent, opponent_placements, current_view.lexicon
    )
    observed_move = Move(
        kind="play",
        placements=opponent_placements,
        score=scored.score,
        words=scored.words,
        main_word=scored.main_word,
        direction=scored.direction,
        row=scored.row,
        col=scored.col,
    )

    weighted_racks: list[tuple[tuple[str, ...], float]] = []
    processed = 0
    attempts = 0
    while len(weighted_racks) < particle_budget and attempts < particle_budget * 16:
        if time.perf_counter() >= deadline:
            break
        attempts += 1
        rack, _ = _conditional_hypergeom_draw(
            unseen, played, previous_view.opponent_rack_size, rng,
            followup_draw=own_draw,
        )
        processed += 1
        if rack is None:
            continue
        action_likelihood = _move_likelihood(
            board_before_opponent,
            _counter_tiles(rack),
            observed_move,
            lexicon=current_view.lexicon,
            temperature=temperature,
        )
        if action_likelihood > 0.0 and math.isfinite(action_likelihood):
            weighted_racks.append((tuple(sorted(rack.elements())), action_likelihood))
    if not weighted_racks:
        return fallback("posterior_empty", processed)

    total_weight = sum(weight for _, weight in weighted_racks)
    normalized_weights = [(rack, weight / total_weight) for rack, weight in weighted_racks]
    ess = 1.0 / sum(weight * weight for _, weight in normalized_weights)
    resampled = systematic_resample(weighted_racks, len(weighted_racks), rng=rng)
    if not resampled:
        return fallback("posterior_resample_empty", processed)

    current_racks: list[tuple[str, ...]] = []
    for rack_tokens, _ in resampled:
        rack = Counter(rack_tokens)
        residual_bag = _subtract(unseen, rack)
        if residual_bag is None:
            continue
        bag_after_own_draw = _subtract(residual_bag, own_draw)
        if bag_after_own_draw is None:
            continue
        refill = _sample_tokens(bag_after_own_draw, opponent_draw_count, rng)
        if refill is None:
            continue
        current_rack = _subtract(rack, played)
        if current_rack is None:
            continue
        current_rack.update(refill)
        if sum(current_rack.values()) != current_view.opponent_rack_size:
            continue
        if _subtract(current_unseen, current_rack) is None:
            continue
        current_racks.append(tuple(sorted(current_rack.elements())))
    if not current_racks:
        return fallback("posterior_transition_empty", processed)

    particle_weight = 1.0 / len(current_racks)
    aggregated: dict[tuple[str, ...], float] = {}
    for rack in current_racks:
        aggregated[rack] = aggregated.get(rack, 0.0) + particle_weight
    sum_squares = sum(weight * weight for weight in aggregated.values())
    posterior_ess = 1.0 / sum_squares if sum_squares else 0.0
    full_update = len(current_racks) == particle_budget
    return RackPosterior(
        particles=tuple(sorted(aggregated.items())),
        particle_count=len(current_racks),
        effective_sample_size=posterior_ess,
        sampling_seconds=time.perf_counter() - started,
        updated=True,
        valid_particle_count=processed,
        resampling_events=1,
        history_length=1,
        resample_move_ess_before=ess,
        resample_move_ess_after=posterior_ess,
        draw_conditioned_eligible=True,
        draw_conditioned_full_update=full_update,
    )
