"""Exact finite-model diagnostic of veto-triggered 16-trial refinement."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from plateau_references import digest, require, support_counts, verified_native  # noqa: E402
from selector_distribution import ReplyRacks, decision  # noqa: E402


def archive(limit=None):
    path, _, lex = verified_native()
    import scrabble_native
    from scrabble_engine.evaluate import remaining_letters
    from scrabble_engine.klv2_reader import klv2_leave
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import (
        native_list_plays,
        native_max_play_score_batch,
        native_rank_search_candidates,
    )
    from scrabble_engine.tiles import Tile

    total = {
        "roots": 0,
        "veto_mass_sum": 0.0,
        "current_loss4_sum": 0.0,
        "veto_refine_loss_sum": 0.0,
        "constrained_loss4_sum": 0.0,
        "always16_loss_sum": 0.0,
        "improvement_sum": 0.0,
        "roots_improved": 0,
        "roots_worsened": 0,
        "roots_equal": 0,
        "roots_triggered": 0,
        "checked_reply_maxima": 0,
        "projected_reply_maxima": 0,
    }
    by_bag = Counter()
    checked_roots = 0
    with path.open(encoding="utf8") as f:
        for line in f:
            event = json.loads(line)
            bag = event["bag_count_before"]
            if not (0 < bag < 7 and event["agent_id"] == "search"
                    and event["move_kind"] == "play"):
                continue
            view = deserialize_view(event["public_view_before"], lex)
            require(view.opponent_rack_size == len(view.rack) == 7
                    and view.bag_count == bag, "unexpected rack size")
            ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            keys = {m.placement_key(): m.score for m in ranked}
            require(len(keys) == len(ranked), "duplicate placement")
            chosen = tuple(sorted((p["row"], p["col"], p["letter"], p["is_blank"])
                                  for p in event["move_before"]["placements"]))
            support_counts(keys, chosen)
            require(event["search_completed_simulations"] == 4 * len(keys),
                    "partial decision")
            lattice = ReplyRacks(view.unseen)
            pool = {x: Tile(x, x == "?") for x in lattice.letters}
            full = tuple(pool[x] for x in view.unseen.elements())
            checks = (list(range(len(lattice.worlds))) if len(lattice.worlds) <= 10 else
                      [0, len(lattice.worlds) // 2, len(lattice.worlds) - 1])
            samples = [
                tuple(pool[x] for x, n in zip(lattice.letters, lattice.worlds[i][2])
                      for _ in range(n))
                for i in checks
            ]
            constants, laws = [], []
            for move in ranked:
                board = view.board.copy()
                for p in move.placements:
                    board.place(p.row, p.col, Tile(p.letter, p.is_blank))
                left = remaining_letters(view.rack, move.placements)
                leave = klv2_leave(left, lexicon_name=lex.name)
                require(leave is not None
                        and leave == scrabble_native.nwl23_macondo_leave(left),
                        "leave mismatch")
                constants.append(move.score + leave)
                demands = (
                    (tuple("?" if p.is_blank else p.letter for p in reply.placements),
                     reply.score)
                    for reply in native_list_plays(board, full, lex)
                )
                scores = lattice.maxima(demands)
                check = native_max_play_score_batch(board, samples, lex)
                require([r.max_score for r in check] == [scores[i] for i in checks],
                        "projection differs from native independent rack search")
                laws.append(lattice.histogram(scores))
                total["checked_reply_maxima"] += len(check)
                total["projected_reply_maxima"] += len(scores)
            feasible = [m.score >= ranked[0].score for m in ranked]
            p4, q4, veto4 = decision(constants, laws, feasible, 4)
            p16, q16, veto16 = decision(constants, laws, feasible, 16)
            means = [Fraction(c) - Fraction(sum(s * n for s, n in h.items()),
                                            sum(h.values()))
                     for c, h in zip(constants, laws)]
            oracle = max(m for m, ok in zip(means, feasible) if ok)
            anchor_loss = oracle - means[0]

            def loss(probs):
                return sum(w * (oracle - m) for w, m in zip(probs, means))

            loss4 = float(loss(p4))
            lossq4 = float(loss(q4))
            loss16 = float(loss(p16))
            v4 = float(veto4)
            anchor_loss_f = float(anchor_loss)
            refine_loss = loss4 + v4 * (loss16 - anchor_loss_f)
            improvement = loss4 - refine_loss

            total["roots"] += 1
            total["veto_mass_sum"] += v4
            total["current_loss4_sum"] += loss4
            total["veto_refine_loss_sum"] += refine_loss
            total["constrained_loss4_sum"] += lossq4
            total["always16_loss_sum"] += loss16
            total["improvement_sum"] += improvement
            total["roots_triggered"] += int(veto4 > 0)
            total["roots_improved"] += int(improvement > 1e-12)
            total["roots_worsened"] += int(improvement < -1e-12)
            total["roots_equal"] += int(abs(improvement) <= 1e-12)
            by_bag[bag] += 1
            checked_roots += 1
            if limit is not None and checked_roots >= limit:
                break
    require(limit is not None or checked_roots == 213, "incomplete root census")
    return {
        "experiment": "selective_refinement_exact",
        "scope": "prefix" if limit else "all 213 M1476 bag1-6 Search plays",
        "archive_sha256": digest(path),
        "model": "uniform hidden split, iid trials, complete work",
        "roots": checked_roots,
        "by_bag": dict(sorted(by_bag.items())),
        "sums": total,
        "means": {
            "veto_probability": total["veto_mass_sum"] / checked_roots,
            "current_loss4_mean": total["current_loss4_sum"] / checked_roots,
            "veto_refine_loss_mean": total["veto_refine_loss_sum"] / checked_roots,
            "constrained_loss4_mean": total["constrained_loss4_sum"] / checked_roots,
            "always16_loss_mean": total["always16_loss_sum"] / checked_roots,
            "improvement_mean": total["improvement_sum"] / checked_roots,
        },
        "gate": {
            "aggregate_improves": total["improvement_sum"] > 0,
            "more_roots_improved_than_worsened":
                total["roots_improved"] > total["roots_worsened"],
        },
    }


if __name__ == "__main__":
    print(json.dumps(archive(), sort_keys=True, indent=2))
