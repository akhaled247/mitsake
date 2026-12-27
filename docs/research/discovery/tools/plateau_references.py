"""Small deterministic references for the guarded-policy analysis.

Only the explicit release list below is read. No game or RNG invocation.
The main operations print aggregate JSON. No player racks or words are emitted.
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PAIRS = (("M1417", "M1418"), ("M1451", "M1460"),
         ("M1466", "M1468"), ("M1473", "M1474"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _halves(rows):
    sums = [(0, 0)]
    for mp, spread in rows:
        sums = [(u + sign * mp, v + sign * spread)
                for u, v in sums for sign in (-1, 1)]
    return sums


def screen_counts(rows):
    """Exact counts by total quarter-MP under the registered joint screen.

    Inputs are integral quarter-MP and half-spread units per seed cluster.
    Both effects change sign together. Count zero-effect flips separately.
    """
    n = len(rows)
    require(1 <= n <= 24 and all(type(x) is int for row in rows for x in row),
            "small integer screen required")
    right = defaultdict(list)
    for u, v in _halves(rows[n // 2:]):
        right[u].append(v)
    for scores in right.values():
        scores.sort()
    counts = Counter()
    for u, v in _halves(rows[:n // 2]):
        for x, scores in right.items():
            if (u + x) * 50 >= 4 * n:  # MP >= 1/50
                ways = len(scores) - bisect_right(scores, -v)  # spread > 0
                if ways:
                    counts[u + x] += ways
    return counts


def _cluster_data(name, expected_n, used):
    path = VAULT / f"{name}_summary.json"
    data = load(path)
    require(data["integrity"] == "PASS_BEFORE_OUTCOME_ANALYSIS", f"{name} audit")
    clusters = data["clusters"]
    require(len(clusters) == expected_n and data["games_per_arm"] == 2 * expected_n,
            f"{name} size mismatch")
    rows = []
    for cluster in clusters:
        seed = int(cluster["seed"])
        require(seed not in used, "overlapping seed blocks")
        used.add(seed)
        mp = Fraction(str(cluster["delta_mp"])) * 4
        spread = Fraction(str(cluster["delta_spread"])) * 2
        require(-4 <= mp <= 4 and mp.denominator == spread.denominator == 1,
                f"{name} invalid effect grid")
        rows.append((int(mp), int(spread)))
    for idx, (scale, metric) in enumerate(((4, "mp"), (2, "spread"))):
        calculated = sum(r[idx] for r in rows) / (scale * expected_n)
        require(abs(calculated - data["paired_delta_" + metric]) < 1e-12,
                f"{name} {metric} mean")
    return rows, data, digest(path)


def selection():
    used = set()
    out = []
    for screen, confirm in PAIRS:
        rows, s, s_hash = _cluster_data(screen, 20, used)
        _, c, c_hash = _cluster_data(confirm, 60, used)
        n = len(rows)
        counts = screen_counts(rows)
        passing = sum(counts.values())
        observed = sum(row[0] for row in rows)
        require(passing and observed in counts and sum(row[1] for row in rows) > 0,
                "observed screen did not pass")
        out.append({
            "screen": screen, "confirmation": confirm,
            "observed_screen": s["paired_delta_mp"], "observed_confirm": c["paired_delta_mp"],
            "pass_signs": passing, "all_signs": 2 ** n, "pass_fraction": passing / 2 ** n,
            "conditional_mean": sum(k * w for k, w in counts.items()) / (4 * n * passing),
            "conditional_fraction_ge_observed": sum(
                w for k, w in counts.items() if k >= observed
            ) / passing,
            "summary_sha256": [s_hash, c_hash],
        })
    return {"model": "independent symmetric joint cluster signs, audits fixed, descriptive",
            "distinct_clusters": len(used), "pairs": out}


def control_data(experiment):
    require(experiment in ("M1476", "M1474", "M1475", "M1468", "M1460"),
            "control outside release list")
    prefix = experiment + "_main_control"
    n = 200 if experiment == "M1476" else 120
    path = VAULT / (prefix + "_turns.jsonl")
    panel_path = VAULT / (prefix + "_panel.json")
    audit = load(VAULT / (prefix + "_audit.json"))
    require(not audit["integrity_errors"] and audit["games_completed"] == n,
            "control audit incomplete")
    for f in (path, panel_path):
        require(audit["input_sha256"][f.name] == digest(f), f"changed {f.name}")
    panel = load(panel_path)
    expected = dict(games=n, seat_swap_pairs=True, preserve_agent_racks=True,
                    opponent_version="macondo-zig-v1.0.8+NWL23",
                    candidates=6, trials=4, lexicon="nwl23", search_rollout_depth=1,
                    search_candidate_pool="equity", search_rollout_utility="legacy",
                    search_reply_eval="max_score", search_reject_score_sacrifice_override=True,
                    search_consider_exchanges=False, search_pair_trial_samples=False,
                    search_pre_endgame_aware_eval=False, search_endgame_aware_eval=False)
    for k, val in expected.items():
        require(panel.get(k) == val, f"unexpected {experiment} control field {k}")
    return path, panel


def _check_control():
    path, _ = control_data("M1476")
    freeze = load(VAULT / "M1476_source_freeze.json")["source_sha256"]
    checked = set()
    for k, h in freeze.items():
        if k.startswith(("mitsake/scrabble_engine/", "mitsake/scrabble_native/src/")) or (
            k.endswith((".pyd", ".klv2", "nwl23.txt"))
        ):
            require(digest(ROOT / k) == h, f"source drift at {k}")
            checked.add((ROOT / k).resolve())
    require(len(checked) == 177, "freeze coverage changed")
    return path, checked


def support_counts(ranked, chosen):
    """Keys are immutable tuples of (r, c, letter, blank)."""
    require(0 < len(ranked) <= 6 and len(set(ranked)) == len(ranked), "bad support")
    top = next(iter(ranked))
    viable = [a for a, score in ranked.items() if score >= ranked[top]]
    require(chosen in viable, "recorded action absent or blocked")

    def consumed(a):
        return tuple(sorted("?" if blank else letter for _, _, letter, blank in a))

    leaves = Counter(map(consumed, viable))
    return Counter(
        plays=1, admitted=len(ranked), reachable=len(viable), sole=len(viable) == 1,
        no_choice=len(ranked) == 1, anchor_only_by_guard=len(viable) == 1 < len(ranked),
        multiple_leaves=len(leaves) > 1, same_leave_pair=max(leaves.values()) > 1,
        leader_sibling=leaves[consumed(top)] > 1, override=chosen != top,
        same_leave_override=chosen != top and consumed(chosen) == consumed(top),
        blocked=len(ranked) - len(viable),
    )


def _phase(size):
    return "31+" if size >= 31 else "15-30" if size >= 15 else "7-14" if size >= 7 else (
        "1-6" if size else "0"
    )


def verified_native():
    path, checked = _check_control()
    sys.path.insert(0, str(ROOT / "mitsake"))
    import scrabble_native
    from scrabble_engine.klv2_reader import configured_klv2_path
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    extension = Path(scrabble_native.__file__).resolve()
    if extension.suffix == ".py":
        extension, = extension.parent.glob("*.pyd")
    for f in (extension, configured_klv2_path(), Path(default_lexicon_path())):
        require(f.resolve() in checked, "asset outside verified freeze")
    return path, checked, get_cached_lexicon(str(default_lexicon_path()))


def opportunities():
    path, checked, lex = verified_native()
    import scrabble_native
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import native_rank_search_candidates
    totals = defaultdict(Counter)
    supports = defaultdict(Counter)
    first = {}
    turns = Counter()
    with path.open(encoding="utf8") as handle:
        for line in handle:
            row = json.loads(line)
            g, t = row["game_index"], row["turn_index"]
            require(t == turns[g] and row["search_seat"] == g % 2, "turn order")
            turns[g] += 1
            search = row["player"] == row["search_seat"]
            who = "search" if search else "opponent"
            bag = row["bag_count_before"]
            phase = _phase(bag)
            before = "".join(row["board_before"])
            after = "".join(row["board_after"])
            require(len(before) == len(after) == 225 and all(
                a == "." or a == b for a, b in zip(before, after)), "board mismatch")
            added = before.count(".") - after.count(".")
            play = row["move_kind"] == "play"
            require(0 <= added <= 7 and (added > 0) == play, "placement count")
            big = play and row["move_score"] >= 50
            raw = int(row["move_notation"].split()[-1]) if play else 0
            metrics = Counter(turns=1, plays=play, points=row["move_score"],
                              passes=row["move_kind"] == "pass", exchanges=row["move_kind"] == "exchange",
                              raw_fifty=raw >= 50, raw_fifty_short=raw >= 50 and added < 7,
                              seven=added == 7, fifty=big, fifty_short=big and added < 7,
                              seven_under=added == 7 and not big)
            totals[who].update(metrics)
            totals[f"{who}/{phase}"].update(metrics)
            if t < 2:
                require((g // 2, who, t) not in first, "duplicate opening")
                first[g // 2, who, t] = row["move_score"]
                totals[f"{who}/turn{t}"].update(metrics)
            if not (search and play and bag >= 7):
                continue
            view = deserialize_view(row["public_view_before"], lex)
            require(view.player == row["player"] and view.bag_count == bag, "public view")
            moves = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            ranked = {m.placement_key(): m.score for m in moves}
            require(len(ranked) == len(moves), "duplicated action")
            action = tuple((i // 15, i % 15, b.upper(), b.islower())
                           for i, (a, b) in enumerate(zip(before, after)) if a != b)
            counts = support_counts(ranked, action)
            require(ranked[action] == row["move_before"]["score"], "score mismatch")
            trials = row["search_completed_simulations"]
            counts["partial_work"] = trials != 4 * len(moves)
            counts["trials"] = trials
            counts["sole_trials"] = trials if counts["sole"] else 0
            for label in ("all", phase, "opening" if t < 2 else "later"):
                supports[label].update(counts)
    require(len(turns) == 200 and sum(turns.values()) == 4863 and len(first) == 400,
            "control census incomplete")
    require(scrabble_native.nwl23_klv2_loaded(), "leave table missing")
    contrast = []
    for i in range(100):
        gains = [first[i, w, 1] - first[i, w, 0] for w in ("search", "opponent")]
        contrast.append(gains[0] - gains[1])
    from statistics import mean, stdev
    return {"source": path.name, "sha256": digest(path), "freeze_checked": len(checked),
            "games": len(turns), "actors": totals, "support": supports,
            "opening_interaction": {"mean": mean(contrast), "cluster_se": stdev(contrast) / 10}}


def tempo():
    """Separate turn incidence, scoring, and settlement. No hidden allocations."""
    path, _ = _check_control()
    panel = load(VAULT / "M1476_main_control_panel.json")
    games = {g["index"]: g for g in panel["games_detail"]}
    phases = defaultdict(Counter)
    race = defaultdict(Counter)
    totals = defaultdict(Counter)
    after_empty = {}
    start = {}
    finish = set()
    with path.open(encoding="utf8") as handle:
        for line in handle:
            r = json.loads(line)
            g, actor = r["game_index"], r["player"]
            seat = r["search_seat"]
            who = "S" if actor == seat else "O"
            bag = r["bag_count_before"]
            group = phases[_phase(bag)]
            if bag > 0 and r["bag_count_after"] == 0:
                require(g not in after_empty, "second exhaustion")
                after_empty[g] = (who, r["rack_sizes_after"][actor])
            played = int(r["move_notation"].split()[-1]) if r["move_kind"] == "play" else 0
            change = [x - y for x, y in zip(r["scores_after"], r["scores_before"], strict=True)]
            require(change[actor] == r["move_score"], "move and ledger differ")
            if not r["game_over"]:
                require(change[actor] == played and change[1 - actor] == 0, "unsettled mismatch")
            group[who + "_turns"] += 1
            group[who + "_play"] += played
            for tag, i in (("S", seat), ("O", 1 - seat)):
                group[tag + "_adjust"] += change[i] - (played if actor == i else 0)
                totals[g][tag] += change[i]
            if bag == 0 and g not in start:
                last, remaining = after_empty[g]
                require(last != who, "turn did not alternate")
                require(r["rack_sizes_before"][1-actor] == remaining, "rack-size mismatch")
                start[g] = who
                race[who]["first"] += 1
                race[who]["emptying_player_remaining"] += remaining
            if r["game_over"]:
                require(g not in finish and g in start, "unexpected ending")
                finish.add(g)
                ending = who + "_out" if r["end_reason"] == "playout" else r["end_reason"]
                race[start[g]][ending] += 1
    require(len(finish) == len(games) == 200, "incomplete games")
    for g in finish:
        require(totals[g]["S"] == games[g]["score_a"] and totals[g]["O"] == games[g]["score_b"],
                "terminal totals do not reconcile")
    for row in phases.values():
        n, m = row["S_turns"], row["O_turns"]
        a, b = row["S_play"] / n, row["O_play"] / m
        row["turn_count_component"] = (n - m) * (a + b) / 2
        row["points_per_turn_component"] = (n + m) * (a - b) / 2
        row["net"] = row["S_play"] - row["O_play"] + row["S_adjust"] - row["O_adjust"]
    return {"sums_over_games": len(games), "phases": phases, "first_at_empty": race}


def paired_rates(records):
    """O minus S ratio of pooled counts, shared deal cluster influence."""
    from math import sqrt
    n = len(records)
    require(n >= 2, "at least two clusters")
    totals = Counter()
    for r in records:
        totals.update(r)
    rates = {}
    for actor in ("O", "S"):
        require(totals[actor] > 0 and all(
            0 <= r[actor + "1"] <= r[actor] for r in records), "invalid denominator")
        rates[actor] = totals[actor + "1"] / totals[actor]

    def influence(r, actor):
        return (r[actor + "1"] - rates[actor] * r[actor]) / totals[actor]

    diff = [influence(r, "O") - influence(r, "S") for r in records]
    return dict(totals=totals, difference=rates["O"] - rates["S"],
                cluster_se=sqrt(n / (n - 1) * sum(x*x for x in diff)))


def transitions():
    seen = set()
    results = {}
    for exp in ("M1476", "M1474", "M1475", "M1468", "M1460"):
        path, panel = control_data(exp)
        games = panel["games_detail"]
        n = panel["games"]
        require(len(games) == n, "missing games")
        for i, g in enumerate(games):
            require(g["index"] == i and g["agent_a_starts"] == (i % 2 == 0)
                    and not g["truncated"], "seat mismatch")
            if i % 2 == 0:
                require(g["seed"] not in seen, "overlapping deal")
                seen.add(g["seed"])
            else:
                require(g["seed"] == games[i-1]["seed"], "pairing mismatch")
        by_k = {k: [Counter() for _ in range(n//2)] for k in ("all", 2, 3, 4, 5, 6)}
        turns = Counter()
        last = {}
        with path.open(encoding="utf8") as f:
            for line in f:
                r = json.loads(line)
                g, t = r["game_index"], r["turn_index"]
                require(0 <= g < n and turns[g] == t and r["player"] == t % 2 and
                        r["search_seat"] == g % 2, "turn order")
                turns[g] += 1
                k, after = r["bag_count_before"], r["bag_count_after"]
                require(t == 0 or (k, False) == last[g], "continuity")
                last[g] = (after, r["game_over"])
                if k < 2 or k > 6:
                    continue
                who = "S" if r["player"] == r["search_seat"] else "O"
                before = "".join(r["board_before"])
                board = "".join(r["board_after"])
                d = before.count(".") - board.count(".")
                require(r["rack_sizes_before"] == [7, 7] and
                        all(a == "." or a == b for a, b in zip(before, board, strict=True))
                        and 0 <= d <= 7 and r["move_kind"] == ("play" if d else "pass")
                        and after == max(0, k - d), "invalid bag change")
                for key in (k, "all"):
                    row = by_k[key][g//2]
                    row[who] += 1
                    row[who + "1"] += after == 1
                    row[who + "0"] += after == 0
        require(len(last) == n and all(end for _, end in last.values()), "missing terminal")
        results[exp] = {"deals": n // 2, "sha256": digest(path),
                        "rates": {str(k): paired_rates(v) for k, v in by_k.items()}}
    return {"disjoint_deals": len(seen), "controls": results}


def boundary_roots():
    """Compare recorded support with the same generator's untruncated equity ranks."""
    path, _, lex = verified_native()
    import scrabble_native
    from scrabble_engine.evaluate import remaining_letters
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import native_list_plays, native_rank_search_candidates
    with path.open(encoding="utf8") as f:
        for line in f:
            row = json.loads(line)
            k = row["bag_count_before"]
            if row["player"] != row["search_seat"] or not 2 <= k <= 6:
                continue
            require(row["move_kind"] == "play", "expected play")
            view = deserialize_view(row["public_view_before"], lex)
            require(view.player == row["player"] and view.bag_count == k and
                    len(view.rack) == view.opponent_rack_size == 7, "inconsistent view")
            ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            top = {m.placement_key(): m.score for m in ranked}
            require(len(top) == len(ranked) and scrabble_native.nwl23_klv2_loaded(), "ranking")
            chosen = tuple(sorted((p["row"], p["col"], p["letter"], p["is_blank"])
                                  for p in row["move_before"]["placements"]))
            support_counts(top, chosen)
            full, equity = {}, {}
            for m in native_list_plays(view.board, view.rack, lex):
                key = m.placement_key()
                require(key not in full, "duplicate placement")
                full[key] = m
                left = remaining_letters(view.rack, m.placements)
                leave = scrabble_native.nwl23_macondo_leave(left)
                require(leave is not None, "unsupported KLV2 value")
                equity[key] = (m.score + leave, m.score)
            require(list(equity[a] for a in top) == sorted(equity.values(), reverse=True)[:6]
                    and all(full[a].score == score for a, score in top.items()), "rank drift")
            require(row["move_score"] == top[chosen] and
                    row["bag_count_after"] == max(0, k - len(chosen)), "action mismatch")
            yield row["game_index"], view, full, equity, top, chosen


def availability():
    from statistics import median
    by_k = defaultdict(Counter)
    gaps = defaultdict(list)
    games = defaultdict(set)
    for g, view, full, equity, top, chosen in boundary_roots():
        k = view.bag_count
        lead = next(iter(top))
        legal = [a for a in full if len(a) == k - 1]
        admitted = [a for a in top if len(a) == k - 1]
        feasible = [a for a in admitted if top[a] >= top[lead]]
        counts = Counter(roots=1, legal=bool(legal), admitted=bool(admitted),
                         feasible=bool(feasible), chosen=chosen in feasible,
                         lead=lead in admitted, empties=len(chosen) >= k)
        if legal:
            best = max(equity[a][0] for a in legal)
            score = max(full[a].score for a in legal)
            gaps["best_equity_v_lead"].append(equity[lead][0] - best)
            gaps["best_score_v_lead"].append(top[lead] - score)
            gaps["best_score_v_chosen"].append(top[chosen] - score)
            counts["within_five_score"] = score >= top[chosen] - 5
            close = [a for a in legal if full[a].score >= top[chosen] - 5 and
                     equity[a][0] >= equity[lead][0] - 5]
            both = bool(close)
            counts["within_five_both"] = both
            if both and chosen not in feasible:
                exact_stage = ("rank" if set(close).intersection(feasible) else
                               "guard" if set(close).intersection(admitted) else "support")
                counts["close_action_" + exact_stage] = 1
            if chosen not in feasible:
                stage = ("rank" if feasible else "guard" if admitted else "support")
                counts["miss_" + stage] = 1
                counts["available_no_score_sacrifice"] = score >= top[lead]
                counts["close_" + stage] = both
                counts["close_vs_empty"] = both and len(chosen) >= k
                for label in (stage, "all_available", "close" if both else "far"):
                    games[label].add(g)
        for label in (str(k), "all"):
            by_k[label].update(counts)
    require(by_k["all"]["roots"] == 141 and by_k["all"]["chosen"] == 17, "incomplete census")
    return {"by_bag": by_k, "median_costs_legal": {k: median(v) for k, v in gaps.items()},
            "game_incidence_if_unchosen": {k: len(v) for k, v in games.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    operations = {"selection": selection, "opportunities": opportunities, "tempo": tempo,
                  "transitions": transitions, "availability": availability}
    parser.add_argument("operation", choices=operations)
    args = parser.parse_args()
    print(json.dumps(operations[args.operation](), sort_keys=True, indent=2))
