"""Independent opening-geometry continuation check on fresh local deals.

Continuation B: deterministic greedy maximum-score opponent reply and own next
response (no KLV2 leave value). Fresh local opening racks; no official seeds.
"""
from __future__ import annotations

from collections import Counter
from math import comb, sqrt
from statistics import mean, stdev
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from opening_geometry import (  # noqa: E402
    _board,
    _board_key,
    crossfit,
    donor_pairs,
    orbit,
    physical,
    paired_jackknife,
)
from plateau_references import ROOT, require, verified_native  # noqa: E402

sys.path.insert(0, str(ROOT / "mitsake"))
SEED_START = 148700001
N = 60


def _horizon_greedy(key, opp_rack, refills, lex):
    from scrabble_engine.native_bridge import native_best_play
    from scrabble_engine.tiles import Tile

    board = _board(key)

    def pick(rack):
        result = native_best_play(board, rack, lex)
        play = result.best
        if play is None:
            return None, 0
        return play, int(play.score)

    reply, reply_score = pick(opp_rack)
    if reply is not None:
        for p in reply.placements:
            board.place(p.row, p.col, Tile(p.letter, p.is_blank))
    own, missing, own_pass = 0.0, 0.0, 0.0
    for rack, weight in refills:
        move, value = pick(rack)
        own += weight * value
        if move is None:
            missing += weight
            own_pass += weight
    return reply_score, own, int(reply is None), missing, own_pass


def paired_horizon_greedy(ids, counts, racks, available, chosen, alt, lex):
    from scrabble_engine.tiles import DISTRIBUTION, Tile
    from itertools import combinations
    own = Counter(DISTRIBUTION) - available
    require(physical(chosen) == physical(alt), "different turnover")
    retained = tuple(sorted((own - Counter(physical(chosen))).elements()))
    require(len(retained) + len(chosen) == 7, "inconsistent opening rack")
    row = Counter()
    for h, r in donor_pairs(ids, counts, available):
        draws = Counter(combinations(sorted(counts[r].elements()), len(chosen)))
        denom = comb(7, len(chosen))
        require(sum(draws.values()) == denom, "lost refill weight")
        refills = [(tuple(Tile(x, x == "?") for x in retained + drawn), ways / denom)
                   for drawn, ways in draws.items()]
        old_s, old_v, old_p, old_m, old_op = _horizon_greedy(chosen, racks[h], refills, lex)
        new_s, new_v, new_p, new_m, new_op = _horizon_greedy(alt, racks[h], refills, lex)
        row.update(
            paired_donors=1,
            labeled_refills=denom,
            own_evaluations=2 * len(refills),
            old_opponent_pass=old_p,
            new_opponent_pass=new_p,
            old_own_pass_mass=old_m,
            new_own_pass_mass=new_m,
            old_own_pass_count=old_op,
            new_own_pass_count=new_op,
            opponent_greedy_saved=old_s - new_s,
            own_greedy_gain=new_v - old_v,
            net_greedy=(old_s - new_s) + (new_v - old_v),
        )
    return row


def archive():
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import (
        native_max_play_score,
        native_max_play_score_batch,
        native_rank_search_candidates,
    )
    from scrabble_engine.tiles import DISTRIBUTION

    _, checked, lex = verified_native()
    views, racks, counts, seed_list = [], [], [], []
    skipped_seeds = []
    seed = SEED_START
    while len(views) < N:
        game = Game.new(lex, seed=seed)
        view = game.public_view(0)
        require(len(view.rack) == 7 and len(view.board.grid) > 0, "bad opening view")
        if not generate_plays(view.board, view.rack, lex):
            skipped_seeds.append(seed)
            seed += 1
            continue
        views.append(view)
        racks.append(list(view.rack))
        counts.append(Counter(x.token() for x in view.rack))
        seed_list.append(seed)
        seed += 1

    deck = Counter(DISTRIBUTION)
    extended = Counter()
    metrics = Counter()
    switches_total = 0
    per_deal = [Counter() for _ in range(N)]
    for i, view in enumerate(views):
        agent = SearchAgent(
            seed=148700000 + i,
            candidates=6, trials=4, rollout_depth=1,
            rollout_depth_ms_cap=2500.0, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity",
            reply_eval="max_score", rollout_utility="legacy",
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
        chosen_move = agent.choose(view)
        chosen = tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                              for p in chosen_move.placements))
        top = {m.placement_key(): m.score for m in native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity")}
        require(len(top) == 6 and chosen in top, "chosen opening outside top-six")
        require(top[chosen] == int(chosen_move.score), "opening score mismatch")
        first_max = native_max_play_score(view.board, view.rack, lex).max_score
        require(first_max >= int(chosen_move.score), "opening maximum mismatch")
        metrics["support"] += len(top)
        metrics["distinct_orbits"] += len({orbit(x) for x in top})
        metrics["twin_in_support"] += chosen in top and (
            tuple(sorted((c, r, face, blank) for r, c, face, blank in chosen)) in top)
        donors = [j for j in range(N) if j != i and not counts[j] - (deck - counts[i])]
        same = [key for key in top if top[key] == top[chosen]
                and physical(key) == physical(chosen)]
        values = {}
        for key in same:
            results = native_max_play_score_batch(_board(key), [racks[j] for j in donors], lex)
            values[key] = {j: int(result.max_score) for j, result in zip(donors, results, strict=True)}
        metrics["has_sibling"] += len(same) > 1
        metrics["has_nonsymmetric_sibling"] += len({orbit(x) for x in same}) > 1
        switches = []
        fit = crossfit(values, chosen, switches)
        metrics.update(fit)
        switches_total += len(switches)
        for pick, ids in switches:
            require(i not in ids and orbit(pick) != orbit(chosen), "invalid held-out switch")
            row = paired_horizon_greedy(ids, counts, racks, deck - counts[i], chosen, pick, lex)
            extended.update(row)
            per_deal[i].update(row)

    require(extended["paired_donors"] == switches_total * 4, "held-out scope mismatch")
    max_evals = (2 * N) * 4 * 35 * 2
    require(extended["own_evaluations"] <= max_evals, "evaluation cap exceeded")
    denom = 8 * N
    per_deal_scaled = []
    for row in per_deal:
        per_deal_scaled.append({k: row.get(k, 0) / 8.0
                                for k in ("opponent_greedy_saved", "own_greedy_gain", "net_greedy")})
    result = {
        "diagnostic": "opening_geometry_independent_greedy_continuation",
        "fresh_local_deals": N,
        "seed_range": [min(seed_list), max(seed_list)],
        "skipped_seeds": skipped_seeds,
        "switches": switches_total,
        "horizon_sums": dict(extended),
        "denominator": denom,
        "means_per_fold_donor": {
            k: extended[k] / denom for k in
            ("opponent_greedy_saved", "own_greedy_gain", "net_greedy")
        },
        "per_deal_descriptive_se": {
            k: stdev([row[k] for row in per_deal_scaled]) / sqrt(N)
            for k in ("opponent_greedy_saved", "own_greedy_gain", "net_greedy")
        },
        "sibling_metrics": dict(metrics),
        "engine_source_files": len(checked),
        "official_seeds_used": False,
        "strength_inference_permitted": False,
    }
    return result


if __name__ == "__main__":
    import json
    print(json.dumps(archive(), indent=2, sort_keys=True))
