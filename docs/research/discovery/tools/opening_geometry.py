"""Paired board contrasts with other-deal probes, released M1476 controls.

A descriptive population over compatible donor hands, never a reconstruction
of an opponent hand. Prints only aggregates. No simulation or seed invocation.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import sqrt
from statistics import mean, stdev

from plateau_references import digest, require, support_counts, verified_native


def transpose(key):
    return tuple(sorted((c, r, face, blank) for r, c, face, blank in key))


def orbit(key):
    return min(key, transpose(key))


def physical(key):
    return tuple(sorted("?" if b else x for _, _, x, b in key))


def _board_key(rows):
    return tuple((i, j, x.upper(), x.islower()) for i, row in enumerate(rows)
                 for j, x in enumerate(row) if x != ".")


def _board(key):
    from scrabble_engine.board import Board
    from scrabble_engine.tiles import Tile
    board = Board()
    for r, c, x, b in key:
        board.place(r, c, Tile(x, b))
    return board


def crossfit(scores, reference, switches=None):
    """Select by training donors only. Scores keyed by candidate then donor."""
    ids = set(scores[reference])
    require(all(set(row) == ids for row in scores.values()), "unpaired donors")
    folds = [[i for i in sorted(ids) if i % 2 == bit] for bit in (0, 1)]
    require(all(folds), "empty donor fold")
    out = Counter()

    def value(a, fold):
        return Fraction(sum(scores[a][j] for j in fold), len(fold))

    for a, b in (folds, folds[::-1]):
        picked = min(scores, key=lambda x: (value(x, a), x != reference, x))
        if switches is not None and picked != reference:
            switches.append((picked, b))
        out["switch"] += int(picked != reference) / 2
        out["train"] += float(value(reference, a) - value(picked, a)) / 2
        out["holdout"] += float(value(reference, b) - value(picked, b)) / 2
    return out


def paired_jackknife(rows, n):
    """Delete a whole deal as a board and as a donor. Equal board weighting."""
    require(n > 1 and len(rows) > 1 and set(rows) <= set(range(n)), "insufficient boards")
    totals = {}
    for i, row in rows.items():
        require(len(row) > 1 and i not in row and set(row) <= set(range(n)), "invalid donors")
        totals[i] = sum(row.values())
    point = mean(totals[i]/len(row) for i, row in rows.items())
    deletes = [mean((totals[i]-row.get(k, 0))/(len(row)-(k in row))
                    for i, row in rows.items() if i != k) for k in range(n)]
    avg = mean(deletes)
    return dict(boards=len(rows), donor_pairs=sum(map(len, rows.values())), difference=point,
                jackknife_se=sqrt((n-1)/n * sum((x-avg)**2 for x in deletes)))


def donor_pairs(ids, counts, available):
    """Take four fixed midpoints and a compatible separate refill donor."""
    require(len(ids) >= 4 and len(set(ids)) == len(ids), "too few distinct donors")
    for j in range(4):
        pos = (2*j+1)*len(ids)//8
        h = ids[pos]
        partner = next((k for k in ids[pos+1:]+ids[:pos]
                        if not counts[h]+counts[k]-available), None)
        require(partner is not None, "no refill donor")
        yield h, partner


def _horizon(key, opp, refills, lex):
    from scrabble_engine.native_bridge import native_best_play_static_equity
    from scrabble_engine.evaluate import remaining_letters
    from scrabble_engine.tiles import Tile
    import scrabble_native
    board = _board(key)

    def pick(rack):
        play = native_best_play_static_equity(board, rack, lex).best
        if play is None:
            return None, 0
        leave = scrabble_native.nwl23_macondo_leave(remaining_letters(rack, play.placements))
        require(leave is not None, "missing leave value")
        return play, play.score + leave

    reply, other = pick(opp)
    score = reply.score if reply else 0
    if reply:
        for p in reply.placements:
            board.place(p.row, p.col, Tile(p.letter, p.is_blank))
    own, missing = 0, 0
    for rack, weight in refills:
        m, value = pick(rack)
        own += weight * value
        missing += weight * int(m is None)
    return score, other, own, int(reply is None), missing


def paired_horizon(ids, counts, racks, available, chosen, alt, scores, lex):
    from itertools import combinations
    from math import comb
    from scrabble_engine.tiles import DISTRIBUTION, Tile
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
        old_s, old_e, old_v, old_p, old_m = _horizon(chosen, racks[h], refills, lex)
        new_s, new_e, new_v, new_p, new_m = _horizon(alt, racks[h], refills, lex)
        row.update(dict(
            paired_donors=1, labeled_refills=denom, own_evaluations=2*len(refills),
            old_opponent_pass=old_p, new_opponent_pass=new_p,
            old_own_pass_mass=old_m, new_own_pass_mass=new_m,
            max_score_saved=scores[chosen][h]-scores[alt][h],
            static_score_saved=old_s-new_s, static_equity_saved=old_e-new_e,
            own_gain=new_v-old_v, net=new_v-old_v+old_e-new_e,
        ))
    return row


def archive(horizon=False):
    path, _, lex = verified_native()
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import (native_max_play_score, native_max_play_score_batch,
                                                native_rank_search_candidates)
    from scrabble_engine.tiles import DISTRIBUTION
    starts = {}
    with path.open(encoding="utf8") as f:
        for line in f:
            row = json.loads(line)
            g, t = row["game_index"], row["turn_index"]
            if t >= 2:
                continue
            require(g % 2 == row["search_seat"] and row["player"] == t
                    and (g, t) not in starts, "invalid seat pair")
            starts[g, t] = row
    require(len(starts) == 400, "incomplete opening census")
    n = 100
    views = [deserialize_view(starts[2*i, 0]["public_view_before"], lex) for i in range(n)]
    racks = [v.rack for v in views]
    counts = [Counter(x.token() for x in rack) for rack in racks]
    deck = Counter(DISTRIBUTION)
    metrics, extended = Counter(), Counter()
    by_board = {}
    placements = {}
    growth = defaultdict(list)
    for i, view in enumerate(views):
        a, b, c = starts[2*i, 0], starts[2*i+1, 0], starts[2*i+1, 1]
        second = deserialize_view(c["public_view_before"], lex)
        require(b["board_after"] == c["board_before"] and a["move_kind"] == "play"
                and counts[i] == Counter(x.token() for x in second.rack)
                and len(view.rack) == 7, "paired hand mismatch")
        chosen, other = _board_key(a["board_after"]), _board_key(b["board_after"])
        top = {m.placement_key(): m.score for m in native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity")}
        support_counts(top, chosen)
        require(len(top) == 6 and top[chosen] == a["move_score"], "opening mismatch")
        first_max = native_max_play_score(view.board, view.rack, lex).max_score
        second_max = native_max_play_score(second.board, second.rack, lex).max_score
        require(first_max >= a["move_score"] and second_max >= c["move_score"], "score mismatch")
        gain = c["move_score"] - a["move_score"]
        growth["maximum"].append(second_max - first_max)
        growth["observed"].append(gain)
        growth["sacrifice"].append(second_max - first_max - gain)

        def compatible(used):
            require(not used - deck, "physical impossibility")
            return [j for j in range(n) if j != i and not counts[j] - (deck - used)]

        def probe(key, donors):
            results = native_max_play_score_batch(_board(key), [racks[j] for j in donors], lex)
            return {j: r.max_score for j, r in zip(donors, results, strict=True)}

        public = Counter(physical(chosen)) | Counter(physical(other))
        donors = compatible(public)
        left, right = probe(chosen, donors), probe(other, donors)
        by_board[i] = {j: left[j]-right[j] for j in donors}
        if b["move_kind"] == "play":
            placements[i] = by_board[i]
        donors = compatible(counts[i])
        same = [key for key in top if top[key] == top[chosen] and
                physical(key) == physical(chosen)]
        values = {key: probe(key, donors) for key in same}
        metrics["support"] += len(top)
        metrics["distinct_orbits"] += len({orbit(x) for x in top})
        metrics["twin_in_support"] += transpose(chosen) in top
        metrics["has_sibling"] += len(same) > 1
        metrics["has_nonsymmetric_sibling"] += len({orbit(x) for x in same}) > 1
        metrics["sibling_probes"] += len(donors)
        twin = transpose(chosen)
        transposed = values[twin] if twin in values else probe(twin, donors)
        require(transposed == values[chosen], "transposed max score changed")
        switches = []
        fit = crossfit(values, chosen, switches)
        metrics.update(fit)
        if horizon:
            for pick, ids in switches:
                require(i not in ids and orbit(pick) != orbit(chosen), "invalid held-out switch")
                extended.update(paired_horizon(ids, counts, racks, deck-counts[i],
                                               chosen, pick, values, lex))
        metrics["apparent_best"] += mean(values[chosen].values()) - min(
            mean(x.values()) for x in values.values())
    if horizon:
        require(extended["paired_donors"] == 67*4 and extended["own_evaluations"] <= 18760,
                "held-out scope mismatch")
    return {"input_sha256": digest(path), "deals": n, "horizon_sums": extended,
            "S_minus_O": paired_jackknife(by_board, n),
            "both_plays": paired_jackknife(placements, n),
            "S_reply_minus_opening": {k: [mean(v), stdev(v)/sqrt(n)] for k, v in growth.items()},
            "sibling_sums_over_deals": metrics}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", action="store_true", help="include two-turn sensitivity")
    print(json.dumps(archive(parser.parse_args().horizon), sort_keys=True, indent=2))
