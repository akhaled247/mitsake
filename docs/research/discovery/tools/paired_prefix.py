"""Retrospective public prefix audit on the released M1474, M1475, M1476 arms.

Read-only. No engine, outcomes in the root index, random draws or live panels.
Run without arguments for the M1474/76 prefix index. The separate --horizon
mode accounts for M1475 results only AFTER fixing all divergence categories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import zip_longest
from pathlib import Path

VAULT = Path(__file__).resolve().parents[4] / "ai-vault-scrabble/AI_Vault/experiments"
N = {"M1474": 120, "M1475": 120, "M1476": 200}
VIEW = set("board rack unseen scores player opponent_rack_size bag_count endgame_mode consecutive_zeros".split())
PAIR = "game_index seed turn_index search_seat player agent_id board_before scores_before rack_sizes_before bag_count_before public_view_before".split()
ACTION = "move_kind board_after".split()
KEYS = PAIR + ACTION + ["game_over"]
INVENTORY = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ?", (
    9, 2, 2, 4, 12, 2, 3, 2, 9, 1, 1, 4, 2, 6, 8, 2, 1, 6, 4, 6, 4, 2, 2, 1, 2, 1, 2
), strict=True))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validate_public(r):
    view = r["public_view_before"]
    who = r["player"]
    if who != r["search_seat"]:
        require(view is None and r["agent_id"] == "macondo-zig-auto", "unexpected opponent record")
        return
    require(r["agent_id"] == "search" and isinstance(view, dict) and set(view) == VIEW, "view schema")
    board = ["".join(cell or "." for cell in row) for row in view["board"]]
    require(len(board) == 15 and all(len(line) == 15 for line in board), "board shape")
    require(board == r["board_before"] and view["scores"] == r["scores_before"], "view position")
    require(who == view["player"] and view["endgame_mode"] == "wespa_double", "rules or seat")
    require(0 <= view["consecutive_zeros"] < 6, "scoreless count")
    require(len(view["rack"]) == r["rack_sizes_before"][who], "own size")
    other = view["opponent_rack_size"]
    require(other == r["rack_sizes_before"][1 - who], "other size")
    unseen = view["unseen"]
    require(view["bag_count"] == r["bag_count_before"] == sum(unseen.values()) - other, "bag size")
    require(all(type(n) is int and n > 0 for n in unseen.values()), "unseen counts")
    inventory = Counter("?" if c.islower() else c for row in board for c in row if c != ".")
    inventory.update(view["rack"])
    inventory.update(unseen)
    require(dict(inventory) == INVENTORY, "tile inventory")


def arm(eid, role, *, include_own_exchange=False):
    prefix = f"{eid}_main_{role}_"
    audit = read(VAULT / (prefix + "audit.json"))
    n = N[eid]
    require(audit["stage"] == "integrity_pass" and not audit["integrity_errors"], "integrity")
    require(audit["games_completed"] == n == 2 * audit["clusters_expected"], "incomplete audit")
    turns, panel = [VAULT / (prefix + s) for s in ("turns.jsonl", "panel.json")]
    hashes = {}
    for path in (turns, panel):
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        require(hashes[path.name] == audit["input_sha256"][path.name], "changed " + path.name)
    config = read(panel)
    require(config["games"] == n and config["preserve_agent_racks"] and config["seat_swap_pairs"], "pairing")
    require(config["turn_telemetry_includes_search_public_views"] and
            not config["turn_telemetry_includes_macondo_rack"], "information boundary")
    require(config["opponent_version"] == "macondo-zig-v1.0.8+NWL23" and
            config["search_exact_endgame_tile_threshold"] == 6, "wrong court")
    require(config["search_bagless_horizon_endgame"] == (eid == "M1475" and role == "candidate"), "horizon")
    games = defaultdict(list)
    with turns.open(encoding="utf-8-sig") as src:
        for line in src:
            raw = json.loads(line)
            require(raw["event_type"] == "completed_decision" and "acting_rack_before" not in raw, "turn")
            r = {k: raw[k] for k in KEYS if k != "public_view_before"}
            r["public_view_before"] = raw.get("public_view_before")
            validate_public(r)
            if include_own_exchange and r["agent_id"] == "search" and r["move_kind"] == "exchange":
                r["own_exchange"] = raw["move_before"]["exchange"]
            g = games[r["game_index"]]
            require(r["turn_index"] == len(g), "missing turn")
            if g:
                require(not g[-1]["game_over"] and g[-1]["player"] != r["player"], "turn sequence")
                require(g[-1]["board_after"] == r["board_before"], "board changed")
                require(all(r[k] == g[0][k] for k in ("search_seat", "seed")), "game changed")
            g.append(r)
    require(sum(map(len, games.values())) == audit["turn_events"], "count")
    require(set(games) == set(range(n)) and all(g[-1]["game_over"] for g in games.values()), "termination")
    deals = {g[0]["seed"] for g in games.values()}
    require(len(deals) == n // 2, "deal count")
    for i in range(0, n, 2):
        a, b = games[i][0], games[i + 1][0]
        require(a["seed"] == b["seed"] and {a["search_seat"], b["search_seat"]} == {0, 1}, "seat pair")
    return games, hashes, deals


def phase(n):
    return "31+" if n >= 31 else "15-30" if n >= 15 else "7-14" if n >= 7 else "1-6" if n else "0"


def transpose(board):
    return ["".join(row) for row in zip(*board, strict=True)]


def paired(control, candidate, output):
    """Return only the index of the first different public action in each game."""
    counts, deals = defaultdict(Counter), defaultdict(set)
    first, events = {}, Counter()
    for i, a in control.items():
        uncertain = False
        for j, (r, s) in enumerate(zip_longest(a, candidate[i])):
            require(r and s and all(r[k] == s[k] for k in PAIR), "unequal inputs or unmatched suffix")
            p = phase(r["bag_count_before"])
            deals[p].add(i // 2)
            who = "search" if r["agent_id"] == "search" else "opponent"
            counts[p][who] += 1
            if any(r[k] != s[k] for k in ACTION):
                counts[p][who + "_first"] += 1
                first[i] = j
                if uncertain:
                    events["changed_after_common_exchange"] += 1
                if who == "search" and transpose(r["board_before"]) == r["board_before"] and (
                    transpose(r["board_after"]) == s["board_after"]
                ):
                    events["diagonal_pair"] += 1
                    events["diagonal_opening"] += j == 0
                if j == 0 and who == "search":
                    events["opening_change"] += 1
                break
            if r["move_kind"] == "exchange":
                uncertain = True  # No exchanged identities used.
        else:
            first[i] = None
            events["same"] += 1
        events["common_exchange_games"] += uncertain
    output["by_bag"] = {p: {"deals": len(deals[p]), **counts[p]} for p in counts}
    output["events"] = dict(events)
    return first


def first_active(game):
    return next((j for j, r in enumerate(game) if r["agent_id"] == "search"
                 and r["bag_count_before"] == 0 and 7 <= sum(r["rack_sizes_before"]) <= 14), None)


def strata(control, candidate, first):
    labels = []
    for i in range(N["M1475"]):
        a, b, j = control[i], candidate[i], first[i]
        k, l = first_active(a), first_active(b)
        if k is not None and (j is None or k <= j):
            require(l == k and a[k]["public_view_before"] == b[k]["public_view_before"], "entry mismatch")
        if j is None:
            label = "same_no_entry" if k is None else "same_with_entry"
        elif a[j]["agent_id"] == "search":
            require(k is not None and k <= j and a[j]["bag_count_before"] == 0, "early policy difference")
            label = "search_first"
        elif k is not None and k < j:
            label = "opponent_after_entry"
        else:
            require(a[j]["bag_count_before"] > 0, "unexpected empty bag before first difference")
            label = "opponent_before_entry"
        labels.append((label, k, l, j))
    return labels


def horizon(control, candidate, labels):
    panels = [read(VAULT / f"M1475_main_{role}_panel.json") for role in ("control", "candidate")]
    summary = read(VAULT / "M1475_summary.json")
    stats = defaultdict(Counter)
    pairs = defaultdict(set)
    by_deal = defaultdict(Counter)
    for i, (label, k, l, j) in enumerate(labels):
        values = []
        deal = control[i][0]["seed"]
        for panel, arm_games in zip(panels, (control, candidate), strict=True):
            row = panel["games_detail"][i]
            seat = arm_games[i][0]["search_seat"]
            require(row["index"] == i and row["seed"] == deal and not row["truncated"], "panel index")
            require(row["agent_a_starts"] == (seat == 0), "panel seat")
            scores = row["scores"]
            spread = scores[seat] - scores[1 - seat]
            mp = int(spread > 0) + 0.5 * int(spread == 0)
            require(spread == row["spread_search"] and mp == row["outcome_a"], "panel scoring")
            values.append((mp, spread))
        mp, spread = (b - a for a, b in zip(*values, strict=True))
        if j is None:
            require((mp, spread) == (0, 0), "unequal result from matching actions")
        stats[label].update(games=1, gain=int(mp > 0), loss=int(mp < 0), mp=mp, spread=spread,
                            control_entries=int(k is not None), candidate_entries=int(l is not None),
                            first_entry_change=int(j is not None and k == j))
        pairs[label].add(deal)
        by_deal[deal].update(mp=mp / 2, spread=spread / 2)
    require(len(summary["clusters"]) == len(by_deal) == 60, "deal completeness")
    for row in summary["clusters"]:
        values = by_deal.pop(row["seed"])
        require((values["mp"], values["spread"]) == (row["delta_mp"], row["delta_spread"]), "deal mismatch")
    return {label: {"deals": len(pairs[label]), **data} for label, data in stats.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", action="store_true", help="separate retrospective M1475 accounting")
    args = parser.parse_args()
    results = {"research_stage": "exploration", "scope": "retrospective only"}
    used = set()
    for eid in (("M1475",) if args.horizon else ("M1474", "M1476")):
        control, a, deals = arm(eid, "control")
        candidate, b, other = arm(eid, "candidate")
        require(deals == other and used.isdisjoint(deals), "unmatched or repeated deal")
        used.update(deals)
        output = {"games": len(control), "deals": len(deals), "sha256": {**a, **b}}
        first = paired(control, candidate, output)
        if args.horizon:
            labels = strata(control, candidate, first)
            output["accounting"] = horizon(control, candidate, labels)
        results[eid] = output
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
