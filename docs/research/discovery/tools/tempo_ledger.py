"""Audit the released M1476 control. Emit public aggregate counts only.

Uses the frozen Python generator, public board differences and score ledger.
Do not use game seeds for simulation or reconstruct an opponent rack.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import sqrt
import os
from pathlib import Path
import sys

from paired_prefix import VAULT, INVENTORY, arm, read, require

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "python"
from scrabble_engine.board import PREMIUMS
from scrabble_engine.evaluate import remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, klv2_leave
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import LETTER_VALUES

FACE_TOTAL = sum(n * LETTER_VALUES.get(c, 0) for c, n in INVENTORY.items())


def local_inputs():
    freeze = read(VAULT / "M1476_source_freeze.json")["source_sha256"]
    paths = [Path(default_lexicon_path()), configured_klv2_path()]
    paths.extend(ROOT / "mitsake/scrabble_engine" / (s + ".py") for s in (
        "moves", "rules", "tiles", "board", "klv2_reader", "move_gen_context",
        "lexicon", "evaluate", "m692_public_data"
    ))
    for path in paths:
        relative = path.resolve().relative_to(ROOT).as_posix()
        require(sha256(path.read_bytes()).hexdigest() == freeze[relative], "frozen input drift")
    return get_cached_lexicon(str(paths[0]))


def additions(before, after):
    new = []
    for i, (x, y) in enumerate(zip("".join(before), "".join(after), strict=True)):
        if x != y:
            require(x == "." and y != ".", "non-additive board")
            new.append((*divmod(i, 15), y.upper(), y.islower()))
    return tuple(new)


def points(board, changes):
    # Each new horizontal or vertical word is counted once. A newly
    # covered premium also applies to the cross at that square.
    fresh = {(r, c) for r, c, *_ in changes}
    total = 50 if len(fresh) == 7 else 0
    spans = set()

    def filled(r, c):
        return 0 <= r < 15 and 0 <= c < 15 and board[r][c] != "."

    for i, j in fresh:
        for dr, dc in ((1, 0), (0, 1)):
            r, c = i, j
            while filled(r - dr, c - dc):
                r, c = r - dr, c - dc
            key = (r, c, dr, dc)
            if key in spans or not filled(r + dr, c + dc):
                continue
            spans.add(key)
            subtotal, mult = 0, 1
            while filled(r, c):
                bonus = PREMIUMS[r][c] if (r, c) in fresh else ""
                mult *= {"DW": 2, "TW": 3}.get(bonus, 1)
                subtotal += {"DL": 2, "TL": 3}.get(bonus, 1) * LETTER_VALUES.get(board[r][c], 0)
                r, c = r + dr, c + dc
            total += mult * subtotal
    return total


def opportunities(public, chosen, raw, lex):
    view = deserialize_view(public, lex)
    need = view.bag_count - 1
    ranked = {}
    for move in generate_plays(view.board, view.rack, lex):
        left = remaining_letters(view.rack, move.placements)
        leave = klv2_leave(left, lexicon_name=lex.name)
        require(leave is not None, "missing leave")
        k = move.placement_key()
        require(k not in ranked, "duplicate physical placement")
        ranked[k] = move.score + leave, move.score
    require(chosen in ranked and ranked[chosen][1] == raw, "recorded play missing")
    lead = max(ranked.values())
    cutoff = sorted(ranked.values(), reverse=True)[min(6, len(ranked)) - 1]
    definite = {k for k, v in ranked.items() if v > cutoff}
    tied = {k for k, v in ranked.items() if v == cutoff}
    seats = min(6, len(ranked)) - len(definite)
    require(chosen in definite | tied and raw >= lead[1], "chosen play inadmissible")
    if chosen in tied:
        definite.add(chosen)
        tied.remove(chosen)
        seats -= 1

    def bounds(allowed):
        certain = bool(allowed & definite) or seats > len(tied - allowed)
        possible = certain or (seats > 0 and bool(allowed & tied))
        return int(certain), int(possible)

    legal = {k for k in ranked if len(k) == need}
    guarded = {k for k in legal if ranked[k][1] >= lead[1]}
    top, best = bounds(legal), bounds(guarded)
    cost_free = {k for k in guarded if ranked[k][1] >= raw}
    free = bounds(cost_free)
    return Counter(legal=bool(legal), top_lo=top[0], top_hi=top[1],
                   eligible_lo=best[0], eligible_hi=best[1],
                   no_score_cost_lo=free[0], no_score_cost_hi=free[1],
                   forced_raw_loss=bool(legal) and max(ranked[k][1] for k in legal) < raw,
                   forced_loss_20=bool(legal) and max(ranked[k][1] for k in legal) <= raw - 20,
                   legal_plays=len(ranked))


def main():
    games, hashes, deals = arm("M1476", "control")
    lex = local_inputs()
    details = read(VAULT / "M1476_main_control_panel.json")["games_detail"]
    by_bag, race, combined = defaultdict(Counter), defaultdict(Counter), Counter()
    cluster = [Counter() for _ in deals]
    prior = None
    with (VAULT / "M1476_main_control_turns.jsonl").open(encoding="utf-8-sig") as f:
        for line in f:
            r = json.loads(line)
            i, t, actor = r["game_index"], r["turn_index"], r["player"]
            seat, bag = r["search_seat"], r["bag_count_before"]
            side = "S" if actor == seat else "O"
            if t == 0:
                require(prior is None and bag == 86 and r["scores_before"] == [0, 0], "initial")
                zeros, emptied, left_value = 0, None, FACE_TOTAL
            else:
                require(prior is not None and prior["game_index"] == i, "game continuity")
                for col in ("rack_sizes", "bag_count", "scores"):
                    require(prior[col + "_after"] == r[col + "_before"], "ledger continuity")
            new = additions(r["board_before"], r["board_after"])
            raw = points(r["board_after"], new)
            left_value -= sum(0 if blank else LETTER_VALUES[ch] for _, _, ch, blank in new)
            sizes = r["rack_sizes_before"].copy()
            sizes[actor] -= len(new)
            drawn = min(7 - sizes[actor], bag)
            sizes[actor] += drawn
            remaining = bag - drawn
            require(sizes == r["rack_sizes_after"] and remaining == r["bag_count_after"], "refill")
            require(sum(sizes) + remaining == "".join(r["board_after"]).count(".") - 125, "tile count")
            if bag and not remaining:
                require(emptied is None, "bag emptied twice")
                emptied = side
            if 2 <= bag <= 6:
                flag = int(remaining == 1)
                require(flag == (len(new) == bag - 1), "spend vs refill")
                for target in (by_bag[bag], cluster[i // 2]):
                    target[side] += 1
                    target[side + "1"] += flag
                if side == "S":
                    public = games[i][t]["public_view_before"]
                    by_bag[bag].update(opportunities(public, new, raw, lex))
            zeros = zeros + 1 if raw == 0 else 0
            scores = r["scores_before"].copy()
            scores[actor] += raw
            reason = None
            if not sizes[actor]:
                reason = "playout"
                scores[actor] += 2 * left_value
                race[emptied][side + "_out"] += 1
                combined[side + "_award"] += 2 * left_value
            elif zeros == 6:
                reason = "six_zeros"
                deductions = [x - y for x, y in zip(scores, r["scores_after"])]
                require(min(deductions) >= 0 and sum(deductions) == left_value, "residual points")
                scores = r["scores_after"]
                race[emptied]["six_zeros"] += 1
                combined["S_deduct"] += deductions[seat]
                combined["O_deduct"] += deductions[1 - seat]
            require(r["game_over"] == bool(reason) and scores == r["scores_after"], "score reconciliation")
            if reason:
                require(r["end_reason"] == reason and emptied is not None, "termination")
                panel = details[i]
                require(i == panel["index"] and scores[seat] == panel["score_a"]
                        and scores[1 - seat] == panel["score_b"], "terminal panel")
                combined["games"] += 1
            combined[side + "_raw"] += raw
            combined["turns"] += 1
            prior = None if reason else r
    require(combined["games"] == len(games) and prior is None, "game count")
    all_rows = sum(by_bag.values(), Counter())
    rates = {s: all_rows[s + "1"] / all_rows[s] for s in "OS"}
    impacts = [sum(sign * (row[s + "1"] - row[s] * rates[s]) / all_rows[s]
                   for s, sign in (("O", 1), ("S", -1))) for row in cluster]
    se = sqrt(len(deals) / (len(deals) - 1) * sum(x*x for x in impacts))
    print(json.dumps(dict(hashes=hashes, overall=combined, by_emptier=race, by_bag=by_bag,
                          totals=all_rows, gap=rates["O"] - rates["S"], se=se, deals=len(deals))))


if __name__ == "__main__":
    main()
