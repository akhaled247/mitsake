"""Matched-cluster, bag-phase rack-intrinsic bingoability diagnostic."""
from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1131_matched_rack_bingo_phase_results.json"
PHASES = ("early", "middle", "late")


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    cluster = {arm: {i: defaultdict(Counter) for i in range(1, 41)}
               for arm in ("M1126_control", "M1126_depth2")}
    started = time.perf_counter()
    processed = 0
    for arm in cluster:
        for ci in range(1, 41):
            pair = json.loads((EXP / f"{arm}_cluster{ci:02d}.summary.json").read_text(encoding="utf-8"))
            for game in pair["games"]:
                pending = None
                for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines():
                    event = json.loads(line)
                    if event.get("event") == "decision_start": pending = event
                    elif event.get("event") == "decision_complete" and pending:
                        if event.get("engine") != "Mitsake": continue
                        view = parse_view(pending["view"], lex)
                        phase = "early" if view.bag_count >= 45 else "middle" if view.bag_count >= 20 else "late"
                        bingoable = any(len(m.placements) == 7 for m in generate_plays(Board(), view.rack, lex))
                        c = cluster[arm][ci][phase]
                        c["positions"] += 1
                        c["rack_bingoable"] += bingoable
                        processed += 1
                        if processed % 200 == 0:
                            print(f"rack replays={processed} elapsed={time.perf_counter()-started:.1f}s", flush=True)
                        pending = None
    arms = tuple(cluster)
    rng = random.Random(1131)
    report = {"experiment":"M1131", "status":"RETROSPECTIVE_MATCHED_CLUSTER_DIAGNOSTIC",
              "cluster_count":40, "runtime_seconds":time.perf_counter()-started,
              "by_phase":{p:{} for p in PHASES}, "overall":{}}
    for phase in (*PHASES, "all"):
        paired = []
        for ci in range(1,41):
            vals = {}
            for arm in arms:
                rows = [cluster[arm][ci][p] for p in PHASES] if phase == "all" else [cluster[arm][ci][phase]]
                n = sum(x["positions"] for x in rows)
                b = sum(x["rack_bingoable"] for x in rows)
                vals[arm] = (n, b, b/n if n else None)
            if vals[arms[0]][0] and vals[arms[1]][0]: paired.append((ci, vals))
        diffs = [b[arms[1]][2]-b[arms[0]][2] for _,b in paired]
        boot = []
        for _ in range(10000):
            sample = [diffs[rng.randrange(len(diffs))] for _ in diffs]
            boot.append(sum(sample)/len(sample))
        boot.sort()
        overall = {arm:{"positions":sum(sum(cluster[arm][ci][p]["positions"] for p in PHASES) if phase=="all" else cluster[arm][ci][phase]["positions"] for ci in range(1,41)),
                         "rack_bingoable":sum(sum(cluster[arm][ci][p]["rack_bingoable"] for p in PHASES) if phase=="all" else cluster[arm][ci][phase]["rack_bingoable"] for ci in range(1,41))} for arm in arms}
        for arm in arms: overall[arm]["rate"] = overall[arm]["rack_bingoable"]/overall[arm]["positions"]
        summary = {"arms":overall,"paired_cluster_rate_delta_depth2_minus_control":sum(diffs)/len(diffs),
                   "paired_cluster_bootstrap_95_ci":[boot[int(.025*len(boot))],boot[min(len(boot)-1,int(.975*len(boot))) ]],
                   "paired_clusters":len(paired)}
        (report["overall"] if phase=="all" else report["by_phase"][phase]) .update(summary)
    report["limitations"]=["outcome-conditioned M1126 analysis is retrospective", "rack-intrinsic bingoability ignores board geometry and strategic value", "paired cluster differences are descriptive, not an adoption test"]
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    return 0


if __name__ == "__main__": raise SystemExit(main())
