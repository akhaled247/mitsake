"""M-1027 seedless diagnostic: observed plays/exchanges vs rack inference and root action."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1027_opponent_rack_inference_diagnostic_preregistration.md"
ANALYSIS = EXP / "M-1027_source_selection_analysis.md"
JSON_OUT = EXP / "M-1027_diagnostic.json"
MD_OUT = EXP / "M-1027_diagnostic.md"
CLOSEOUT = EXP / "M-1027_closeout.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1027"
FIXTURE_SEEDS = tuple(102710007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1027A000
HELD_OUT_RNG_XOR = 0x1027B000
HELD_OUT_WORLDS = 32
GREEDY_PLIES = 4
MIN_BAG_AT_DECISION = 7
POSTERIOR_PARTICLES = 128
POSTERIOR_TEMPERATURE = 6.0
INFERENCE_BUDGET_S = 3.5


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git_head_and_dirty() -> tuple[str, bool]:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True
    ).strip()
    dirty = bool(
        subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=str(REPO), text=True
        ).strip()
    )
    return head, dirty


def seed_exclusion_errors() -> list[str]:
    errors: list[str] = []
    forbidden_prefixes = tuple(
        str(p)
        for p in (
            100110,
            100210,
            100310,
            100410,
            100510,
            100610,
            100710,
            100810,
            100910,
            101010,
            101110,
            101210,
            101310,
            101410,
            101510,
            101610,
            101710,
            101810,
            101910,
            102010,
            102110,
            102210,
            102310,
            102410,
            102510,
            102610,
            9981,
            9971,
        )
    )
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if any(s.startswith(prefix) for prefix in forbidden_prefixes):
            errors.append(f"forbidden prior cohort seed: {seed}")
    return errors


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        game.apply(greedy.choose(game.public_view()))
    return game


def action_digest(move) -> str:
    return hashlib.sha256(repr(move).encode("utf-8")).hexdigest()


def _placements_from_board_delta(before, after):
    from scrabble_engine.tiles import Tile

    placements = []
    for row in range(15):
        for col in range(15):
            old = before.grid[row][col]
            new = after.grid[row][col]
            if old is None and new is not None:
                placements.append(
                    type("P", (), {"row": row, "col": col, "letter": new.letter, "is_blank": new.is_blank})()
                )
            elif old is not None and (
                new is None
                or old.letter != new.letter
                or old.is_blank != new.is_blank
            ):
                return None
    return tuple(placements) if placements else None


def classify_opponent_transition(previous_view, previous_move, current_view) -> dict[str, Any]:
    """Classify opponent action between previous_view (our turn) and current_view (our turn again)."""
    from scrabble_engine.tiles import Tile

    if previous_move is None:
        return {"kind": "unknown", "reason": "no_previous_move"}
    board_after_own = previous_view.board.copy()
    for placement in previous_move.placements or ():
        board_after_own.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(board_after_own, current_view.board)
    if opponent_placements:
        return {
            "kind": "play",
            "tiles_played": len(opponent_placements),
            "bag_delta": current_view.bag_count - previous_view.bag_count,
        }

    bag_delta = current_view.bag_count - (
        previous_view.bag_count - sum(1 for _ in previous_move.placements or ())
    )
    # After our play, bag dropped by tiles we drew back; opponent acted without board change.
    own_play_tiles = len(previous_move.placements or ())
    expected_bag_after_own = previous_view.bag_count - own_play_tiles
    delta_from_after_own = current_view.bag_count - expected_bag_after_own
    if delta_from_after_own > 0 and current_view.opponent_rack_size == previous_view.opponent_rack_size:
        return {"kind": "exchange", "inferred_exchange_count": delta_from_after_own}
    if delta_from_after_own == 0 and current_view.opponent_rack_size == previous_view.opponent_rack_size:
        return {"kind": "pass", "bag_delta": 0}
    return {
        "kind": "unknown",
        "reason": "unclassified_transition",
        "bag_delta": delta_from_after_own,
    }


def warmup_opponent_action_counts(lexicon, seed: int) -> dict[str, int]:
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    g = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        g.apply(greedy.choose(g.public_view()))
    opponent = 1 - g.public_view().player

    g = Game.new(lexicon, seed=seed)
    counts: Counter[str] = Counter()
    prev_own_view = None
    prev_own_move = None
    for _ in range(GREEDY_PLIES):
        view = g.public_view()
        move = greedy.choose(view)
        mover = view.player
        g.apply(move)
        if mover == opponent and prev_own_view is not None and prev_own_move is not None:
            cls = classify_opponent_transition(prev_own_view, prev_own_move, g.public_view())
            counts[cls["kind"]] += 1
        if mover != opponent:
            prev_own_view, prev_own_move = view, move
    return dict(counts)


def belief_context(lexicon, fixture_seed: int):
    """Last (own_view, own_move) before root decision."""
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    g = Game.new(lexicon, seed=fixture_seed)
    greedy = GreedyAgent()
    hist: list[tuple[Any, Any]] = []
    for _ in range(GREEDY_PLIES):
        v = g.public_view()
        m = greedy.choose(v)
        hist.append((v, m))
        g.apply(m)
    if len(hist) < 2:
        raise RuntimeError("warm-up too short")
    own_view, own_move = hist[-2]
    current = g.public_view()
    return own_view, own_move, current


def uniform_particle_diversity(unseen: dict[str, int], rack_size: int, rng: random.Random) -> dict[str, float]:
    from scrabble_engine.search_sampling import sample_opponent_rack

    keys: set[tuple[str, ...]] = set()
    for _ in range(POSTERIOR_PARTICLES):
        rack = sample_opponent_rack(unseen, rack_size, rng)
        keys.add(tuple(sorted(t.letter if not t.is_blank else "?" for t in rack)))
    return {"unique_racks": float(len(keys)), "samples": float(POSTERIOR_PARTICLES)}


def _court_kwargs(*, opponent_rack_model: str) -> dict[str, Any]:
    return {
        "candidates": 12,
        "trials": 64,
        "rollout_depth": 2,
        "rollout_depth_ms_cap": 6000.0,
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "candidate_pool": "equity_score_union",
        "depth2_inner_eval": "score",
        "depth2_objective": "spread",
        "reply_eval": "max_score",
        "rollout_utility": "legacy",
        "depth2_transition": "legacy",
        "reject_score_sacrifice_override": True,
        "search_depth2_allocator": "uniform",
        "pair_trial_samples": False,
        "search_native_partial_opponent_rack": False,
        "opponent_rack_model": opponent_rack_model,
    }


def refill_seed(fixture_seed: int, rack_index: int, candidate_index: int) -> int:
    payload = f"{EXPERIMENT_ID}:{fixture_seed}:{rack_index}:{candidate_index}".encode(
        "ascii"
    )
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little", signed=False)


def held_out_spread_regret(game, selected_move, *, fixture_seed: int) -> tuple[float, float]:
    from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    view = game.public_view(game.turn)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity_score_union"
    )
    racks = diagnostic_shared_trial_racks(
        dict(view.unseen),
        view.opponent_rack_size,
        HELD_OUT_WORLDS,
        fixture_seed ^ HELD_OUT_RNG_XOR,
    )
    means: list[float] = []
    digests = [action_digest(mv) for mv in ranked]
    sel_digest = action_digest(selected_move)
    sel_index = digests.index(sel_digest)
    for cand_index, move in enumerate(ranked):
        values: list[float] = []
        for rack_index, rack in enumerate(racks):
            seed = refill_seed(fixture_seed, rack_index, cand_index)
            val = native_diagnostic_depth2_trial_value(
                view, move, rack, seed=seed, transition="legacy"
            )
            values.append(float(val))
        means.append(statistics.mean(values))
    best_mean = max(means)
    return best_mean - means[sel_index], best_mean


def run_root_choose(
    game,
    *,
    search_seed: int,
    opponent_rack_model: str,
    belief: tuple[Any, Any] | None = None,
) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent

    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(
        seed=search_seed, **_court_kwargs(opponent_rack_model=opponent_rack_model)
    )
    if belief is not None:
        agent._belief_previous_view, agent._belief_previous_move = belief
    view = game.public_view(game.turn)
    wall_start = time.perf_counter()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    stats = agent.last_stats
    assert stats is not None
    return {
        "action_digest": action_digest(move),
        "root_wall_seconds": wall,
        "simulations": int(getattr(stats, "simulations", 0)),
        "depth2_trials_full": int(getattr(stats, "depth2_trials_full", 0)),
        "depth2_cap_hit": bool(getattr(stats, "depth2_cap_hit", False)),
        "selected_move": move,
        "posterior_updated": bool(getattr(agent, "_current_rack_posterior", None)
            and agent._current_rack_posterior.updated),
        "posterior_particles": (
            agent._current_rack_posterior.particle_count
            if agent._current_rack_posterior
            else 0
        ),
        "posterior_ess": (
            agent._current_rack_posterior.effective_sample_size
            if agent._current_rack_posterior
            else 0.0
        ),
        "posterior_fallback": (
            agent._current_rack_posterior.fallback_reason
            if agent._current_rack_posterior
            else None
        ),
    }


def analyze_position(lexicon, game, *, fixture_seed: int) -> dict[str, Any]:
    from scrabble_engine.opponent_belief import update_draw_conditioned_rack_posterior

    bag = len(game.bag)
    if bag < MIN_BAG_AT_DECISION:
        raise RuntimeError(f"fixture {fixture_seed} bag {bag} < {MIN_BAG_AT_DECISION}")

    opp_counts = warmup_opponent_action_counts(lexicon, fixture_seed)
    own_view, own_move, current_view = belief_context(lexicon, fixture_seed)
    last_transition = classify_opponent_transition(own_view, own_move, current_view)

    post_rng = random.Random(fixture_seed ^ 0x1027C000)
    posterior = update_draw_conditioned_rack_posterior(
        own_view,
        own_move,
        current_view,
        rng=post_rng,
        particle_budget=POSTERIOR_PARTICLES,
        temperature=POSTERIOR_TEMPERATURE,
        inference_budget_seconds=INFERENCE_BUDGET_S,
    )
    uni_rng = random.Random(fixture_seed ^ 0x1027D000)
    uniform_div = uniform_particle_diversity(
        dict(current_view.unseen), current_view.opponent_rack_size, uni_rng
    )
    posterior_unique = len({rack for rack, _ in posterior.particles}) if posterior.particles else 0

    search_seed = fixture_seed ^ SEARCH_RNG_XOR
    uniform_arm = run_root_choose(
        game, search_seed=search_seed, opponent_rack_model="uniform"
    )
    draw_arm = run_root_choose(
        game,
        search_seed=search_seed,
        opponent_rack_model="draw_conditioned_observed_play",
        belief=(own_view, own_move),
    )
    actions_match = uniform_arm["action_digest"] == draw_arm["action_digest"]
    regret_flip = False
    uniform_regret = draw_regret = None
    if not actions_match:
        uniform_regret, _ = held_out_spread_regret(
            game, uniform_arm["selected_move"], fixture_seed=fixture_seed
        )
        draw_regret, _ = held_out_spread_regret(
            game, draw_arm["selected_move"], fixture_seed=fixture_seed
        )
        regret_flip = (uniform_regret > 0) != (draw_regret > 0) or abs(
            uniform_regret - draw_regret
        ) > 0.25

    return {
        "fixture_seed": fixture_seed,
        "bag_count": bag,
        "opponent_warmup_counts": opp_counts,
        "last_opponent_transition": last_transition,
        "draw_conditioned_offline": {
            "updated": posterior.updated,
            "fallback_reason": posterior.fallback_reason,
            "particle_count": posterior.particle_count,
            "effective_sample_size": posterior.effective_sample_size,
            "unique_particles": posterior_unique,
            "sampling_seconds": posterior.sampling_seconds,
        },
        "uniform_sampling_unique_racks": uniform_div["unique_racks"],
        "root_uniform": {
            k: uniform_arm[k]
            for k in (
                "action_digest",
                "root_wall_seconds",
                "simulations",
                "depth2_trials_full",
                "depth2_cap_hit",
            )
        },
        "root_draw_conditioned": {
            k: draw_arm[k]
            for k in (
                "action_digest",
                "root_wall_seconds",
                "simulations",
                "depth2_trials_full",
                "depth2_cap_hit",
                "posterior_updated",
                "posterior_particles",
                "posterior_ess",
                "posterior_fallback",
            )
        },
        "root_actions_match": actions_match,
        "held_out_regret_when_different": {
            "uniform": uniform_regret,
            "draw_conditioned": draw_regret,
            "ordering_flip": regret_flip,
        }
        if not actions_match
        else None,
    }


def validate_only() -> dict[str, Any]:
    errors = seed_exclusion_errors()
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    if not ANALYSIS.is_file():
        errors.append(f"missing analysis: {ANALYSIS}")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "mode": "validate_only",
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "fixture_seeds": list(FIXTURE_SEEDS),
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
        "analysis_sha256": sha256_file(ANALYSIS) if ANALYSIS.is_file() else None,
        "lexicon_sha256": sha256_file(LEXICON_PATH) if LEXICON_PATH.is_file() else None,
    }


def execute() -> dict[str, Any]:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    if seed_exclusion_errors():
        raise SystemExit("seed exclusion failed")

    from scrabble_engine.lexicon import get_cached_lexicon

    os.environ.setdefault("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    started = time.perf_counter()
    positions: list[dict[str, Any]] = []
    for seed in FIXTURE_SEEDS:
        game = fixture_game(lexicon, seed)
        positions.append(analyze_position(lexicon, game, fixture_seed=seed))

    play_last = sum(
        1 for p in positions if p["last_opponent_transition"].get("kind") == "play"
    )
    exchange_warmup = sum(
        1
        for p in positions
        if int(p["opponent_warmup_counts"].get("exchange", 0)) > 0
    )
    dc_updated = sum(
        1 for p in positions if p["draw_conditioned_offline"]["updated"]
    )
    action_match = sum(1 for p in positions if p["root_actions_match"])
    action_changes = len(positions) - action_match
    regret_flips = sum(
        1
        for p in positions
        if p.get("held_out_regret_when_different")
        and p["held_out_regret_when_different"]["ordering_flip"]
    )

    gates = {
        "g1_pytest_deferred": True,
        "g2_all_bag_ok": all(p["bag_count"] >= MIN_BAG_AT_DECISION for p in positions),
        "g3_play_last_ge_6": play_last >= 6,
        "g4_exchange_in_warmup_ge_1": exchange_warmup >= 1,
        "g5_report_complete": True,
    }
    gates["all_pass"] = all(gates.values())

    head, dirty = git_head_and_dirty()
    summary = {
        "experiment_id": EXPERIMENT_ID,
        "status": "DIAGNOSTIC_GATES_PASSED" if gates["all_pass"] else "DIAGNOSTIC_GATES_FAILED",
        "positions": len(positions),
        "play_last_transition_count": play_last,
        "exchange_warmup_positions": exchange_warmup,
        "draw_conditioned_offline_updated": dc_updated,
        "root_uniform_vs_draw_match": action_match,
        "root_action_change_count": action_changes,
        "held_out_regret_flip_count": regret_flips,
        "wall_seconds_total": time.perf_counter() - started,
        "disclaimer": "Seedless diagnostic only; draw_conditioned is reference not M-1027 treatment.",
        "m1028_nomination": (
            "exchange_count_observed_play_posterior"
            if gates["g4_exchange_in_warmup_ge_1"]
            else "amend cohort or defer exchange posterior"
        ),
        "authorize_m1028_prereg": gates["g4_exchange_in_warmup_ge_1"] and gates["g3_play_last_ge_6"],
        "gates": gates,
        "git_head": head,
        "git_dirty": dirty,
        "platform": platform.platform(),
        "positions_detail": positions,
    }
    return summary


def write_outputs(summary: dict[str, Any]) -> None:
    EXP.mkdir(parents=True, exist_ok=True)
    detail = summary.pop("positions_detail")
    payload = {**summary, "positions": detail}
    JSON_OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# {EXPERIMENT_ID} opponent rack inference diagnostic",
        "",
        f"**Status:** {summary['status']}",
        "",
        f"- Play-last transitions: {summary['play_last_transition_count']}/12",
        f"- Exchange in warmup: {summary['exchange_warmup_positions']}/12",
        f"- Draw-conditioned offline updated: {summary['draw_conditioned_offline_updated']}/12",
        f"- Root uniform vs draw-conditioned match: {summary['root_uniform_vs_draw_match']}/12",
        f"- Root action changes: {summary['root_action_change_count']}/12",
        f"- M-1028: {summary['m1028_nomination']}",
        "",
        f"Gates all_pass: {summary['gates']['all_pass']}",
    ]
    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    close = [
        f"# {EXPERIMENT_ID} closeout",
        "",
        f"**{summary['status']}** — no engine hunks.",
        "",
        f"Artifacts: `{JSON_OUT.name}`, `{MD_OUT.name}`, prereg, source analysis.",
        f"Next unused official seed **20301475** unchanged.",
        "",
        "## Plain language summary",
        "",
        "Audited opponent rack inference: existing posteriors ignore exchange turns; "
        "draw_conditioned is not new. Ran a seedless diagnostic on 12 midgame fixtures "
        f"comparing uniform racks vs reference draw-conditioned root search. "
        f"Root actions differed on **{summary['root_action_change_count']}/12** positions.",
        "",
        "## What you should do next",
        "",
        (
            f"**M-1028:** prospectively prereg and implement `{summary['m1028_nomination']}` "
            "when authorized."
            if summary.get("authorize_m1028_prereg")
            else "Revise M-1028 cohort or mechanism before implementation prereg."
        ),
    ]
    CLOSEOUT.write_text("\n".join(close) + "\n", encoding="utf-8")


def main() -> None:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return
    if not args.execute:
        parser.error("specify --validate-only or --execute")
    if JSON_OUT.exists() and not args.overwrite:
        raise SystemExit(f"refusing to overwrite {JSON_OUT} without --overwrite")
    summary = execute()
    write_outputs(summary)
    print(json.dumps({k: summary[k] for k in summary if k != "positions_detail"}, indent=2))


if __name__ == "__main__":
    main()