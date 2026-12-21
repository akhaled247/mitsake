"""Compare played rack leaves with static-equity alternatives in M1126 traces."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import Placement
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1132_selected_leave_results.json"
ARMS = ("M1126_control", "M1126_depth2")
PHASES = ("early", "middle", "late")


def placements_key(rows):
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"])) for p in rows))


def percentile(sorted_values, q):
    if not sorted_values:
        return None
    return sorted_values[min(len(sorted_values)-1, int(q * len(sorted_values)))]


@lru_cache(maxsize=8192)
def cached_nwl23_leave(letters: tuple[str, ...]) -> float:
    return leave_value(list(letters), lexicon_name="nwl23")


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    use_klv2 = lexicon_uses_klv2(lex.name)
    if not use_klv2:
        raise RuntimeError("M1126 NWL23 KLV2 table unavailable; refuse mismatched static-equity diagnostic")
    totals = {a: {p: Counter() for p in PHASES} for a in ARMS}
    clusters = {a: {i: {p: Counter() for p in PHASES} for i in range(1,41)} for a in ARMS}
    started = time.perf_counter()
    processed = 0
    for arm in ARMS:
        for ci in range(1,41):
            pair = json.loads((EXP / f"{arm}_cluster{ci:02d}.summary.json").read_text(encoding="utf-8"))
            for game in pair["games"]:
                pending = None
                for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines():
                    event = json.loads(line)
                    if event.get("event") == "decision_start":
                        pending = event
                    elif event.get("event") == "decision_complete" and pending:
                        if event.get("engine") != "Mitsake":
                            continue
                        action = event.get("action", {})
                        if action.get("kind") != "play":
                            pending = None
                            continue
                        view = parse_view(pending["view"], lex)
                        phase = "early" if view.bag_count >= 45 else "middle" if view.bag_count >= 20 else "late"
                        plays = generate_plays(view.board, view.rack, lex)
                        chosen_key = placements_key(action.get("placements", []))
                        chosen = next((m for m in plays if m.placement_key() == chosen_key), None)
                        if chosen is None or chosen.score != int(event.get("score", -1)):
                            raise RuntimeError(f"M1126 recorded action mismatch at {arm} cluster {ci}")
                        scored = []
                        for move in plays:
                            leave = remaining_letters(view.rack, move.placements)
                            lv = cached_nwl23_leave(tuple(sorted(leave)))
                            scored.append((move.score + lv, move, lv))
                        best_eq, best_move, best_lv = max(scored, key=lambda x: (x[0], tuple(reversed(x[1].placement_key()))))
                        chosen_eq = next(x[0] for x in scored if x[1].placement_key() == chosen_key)
                        chosen_leave = next(x[2] for x in scored if x[1].placement_key() == chosen_key)
                        row = {"selected_leave": chosen_leave,
                               "best_static_equity_leave": best_lv,
                               "selected_minus_best_equity_leave": chosen_leave-best_lv,
                               "selected_static_equity": chosen_eq,
                               "best_static_equity": best_eq,
                               "static_equity_regret": best_eq-chosen_eq,
                               "selected_was_static_equity_top": chosen_eq == best_eq,
                               "selected_score": chosen.score,
                               "best_equity_score": best_move.score,
                               "alternative_changes_leave": best_lv != chosen_leave}
                        for c in (totals[arm][phase], clusters[arm][ci][phase]):
                            c["plays"] += 1
                            for key in ("selected_leave", "best_static_equity_leave", "selected_minus_best_equity_leave",
                                        "selected_static_equity", "best_static_equity", "static_equity_regret",
                                        "selected_score", "best_equity_score"):
                                c[key+"_sum"] += row[key]
                            c["selected_was_static_equity_top"] += row["selected_was_static_equity_top"]
                            c["alternative_changes_leave"] += row["alternative_changes_leave"]
                        processed += 1
                        if processed % 200 == 0:
                            print(f"replayed={processed} elapsed={time.perf_counter()-started:.1f}s", flush=True)
                        pending = None
    report = {"experiment":"M1132", "status":"RETROSPECTIVE_DESCRIPTIVE_ONLY", "runtime_seconds":time.perf_counter()-started,
              "lexicon":str(default_lexicon_path()), "klv2_path":str(configured_klv2_path()), "klv2_sha256":hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest(),
              "leave_model":"current local KLV2 through evaluate.equity/leave_value", "by_phase":{}, "all_phases":{},
              "limitations":["retrospective panel diagnostic, not a strength endpoint", "static equity is only a comparator, not an oracle", "depth2 actions and resulting boards/racks differ across arms"]}
    rng = random.Random(1132)
    for phase in (*PHASES, "all"):
        report_phase = report["all_phases"] if phase == "all" else report["by_phase"].setdefault(phase,{})
        arm_summaries = {}
        for arm in ARMS:
            cs = [clusters[arm][i][p] for i in range(1,41) for p in PHASES] if phase == "all" else [clusters[arm][i][phase] for i in range(1,41)]
            agg = Counter()
            for c in cs: agg.update(c)
            n = agg["plays"]
            arm_summaries[arm] = {"plays":n,
                "mean_selected_leave":agg["selected_leave_sum"]/n,
                "mean_best_static_equity_leave":agg["best_static_equity_leave_sum"]/n,
                "mean_selected_minus_best_equity_leave":agg["selected_minus_best_equity_leave_sum"]/n,
                "mean_static_equity_regret":agg["static_equity_regret_sum"]/n,
                "static_equity_top_action_rate":agg["selected_was_static_equity_top"]/n,
                "alternative_leave_change_rate":agg["alternative_changes_leave"]/n}
        paired = []
        for ci in range(1,41):
            vals = {}
            for arm in ARMS:
                cs = [clusters[arm][ci][p] for p in PHASES] if phase == "all" else [clusters[arm][ci][phase]]
                n = sum(c["plays"] for c in cs)
                vals[arm] = sum(c["selected_leave_sum"] for c in cs)/n if n else None
            if all(vals[a] is not None for a in ARMS):
                paired.append(vals["M1126_depth2"]-vals["M1126_control"])
        boot = []
        for _ in range(10000):
            boot.append(sum(paired[rng.randrange(len(paired))] for _ in paired)/len(paired))
        boot.sort()
        report_phase.update({"arms":arm_summaries,
            "paired_cluster_selected_leave_delta_depth2_minus_control":sum(paired)/len(paired),
            "paired_cluster_bootstrap_95_ci":[percentile(boot,.025), percentile(boot,.975)],
            "paired_clusters":len(paired)})
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"runtime_seconds":report["runtime_seconds"],"by_phase":report["by_phase"],"all_phases":report["all_phases"]},indent=2))
    return 0


if __name__ == "__main__": raise SystemExit(main())
