"""Compare actor-selected rack leaves with common KLV2 static alternatives."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"mitsake"))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scrabble_engine.evaluate import leave_value,remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path,lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP=Path(__file__).resolve().parent
OUT=EXP/"M1135_actor_leave_alternatives_results.json"
PROGRESS=EXP/"M1135_actor_leave_alternatives_progress.jsonl"
ACTORS=("Mitsake","Quackle Toronto")
PHASES=("early","middle","late","bag_lt_7")


@lru_cache(maxsize=8192)
def leave_cached(letters:tuple[str,...])->float:
    return leave_value(list(letters),lexicon_name="nwl23")


def phase(bag):
    return "early" if bag>=45 else "middle" if bag>=20 else "late" if bag>=7 else "bag_lt_7"


def placement_key(rows):
    return tuple(sorted((int(p["row"]),int(p["col"]),str(p["letter"]).upper(),bool(p["is_blank"])) for p in rows))


def main()->int:
    lex=get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lex.name):
        raise RuntimeError("local NWL23 KLV2 unavailable; refuse mismatched comparison")
    totals={a:{p:Counter() for p in PHASES} for a in ACTORS}
    PROGRESS.write_text("",encoding="utf-8")
    start=time.perf_counter(); processed=0
    for cluster in range(1,41):
        pair=json.loads((EXP/f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in pair["games"]:
            pending=None
            for line in (EXP/game["trace"]).read_text(encoding="utf-8").splitlines():
                event=json.loads(line)
                if event.get("event")=="decision_start":
                    pending=event; continue
                if event.get("event")!="decision_complete" or pending is None: continue
                actor=event.get("engine")
                if actor not in totals:
                    pending=None; continue
                view=parse_view(pending["view"],lex)
                ph=phase(view.bag_count)
                c=totals[actor][ph]
                action=event.get("action",{})
                c["decisions"]+=1
                c["exchange_or_pass"]+=action.get("kind")!="play"
                if action.get("kind")!="play": pending=None; continue
                plays=generate_plays(view.board,view.rack,lex)
                key=placement_key(action.get("placements",[]))
                selected=next((m for m in plays if m.placement_key()==key),None)
                if selected is None:
                    raise RuntimeError(f"recorded actor action not legal: cluster={cluster} actor={actor}")
                if selected.score!=int(event.get("score",selected.score)):
                    c["score_mismatch"]+=1
                scored=[]
                for move in plays:
                    lv=leave_cached(tuple(sorted(remaining_letters(view.rack,move.placements))))
                    scored.append((move.score+lv,move,lv))
                best_eq,best_move,best_lv=max(scored,key=lambda row:(row[0],tuple(reversed(row[1].placement_key()))))
                selected_eq,_,selected_lv=next(row for row in scored if row[1].placement_key()==key)
                c["play_decisions"]+=1
                c["selected_leave_sum"]+=selected_lv
                c["best_static_leave_sum"]+=best_lv
                c["selected_minus_best_static_leave_sum"]+=selected_lv-best_lv
                c["static_equity_regret_sum"]+=best_eq-selected_eq
                c["selected_static_top"]+=selected_eq==best_eq
                c["alternative_changes_leave"]+=selected_lv!=best_lv
                c["selected_bingos"]+=len(selected.placements)==7
                processed+=1
                if processed%100==0:
                    row={"legal_play_decisions":processed,"elapsed_seconds":time.perf_counter()-start}
                    with PROGRESS.open("a",encoding="utf-8") as f: f.write(json.dumps(row)+"\n"); f.flush()
                    print(f"legal play decisions={processed} elapsed={row['elapsed_seconds']:.1f}s",flush=True)
                pending=None
    summaries={}
    for actor in ACTORS:
        agg=Counter()
        by_phase={}
        for ph,c in totals[actor].items():
            by_phase[ph]=dict(c)
            n=max(1,c["play_decisions"])
            by_phase[ph].update({"mean_selected_leave":c["selected_leave_sum"]/n,
                "mean_best_static_leave":c["best_static_leave_sum"]/n,
                "mean_selected_minus_best_static_leave":c["selected_minus_best_static_leave_sum"]/n,
                "mean_static_equity_regret":c["static_equity_regret_sum"]/n,
                "static_equity_top_rate":c["selected_static_top"]/n,
                "alternative_leave_change_rate":c["alternative_changes_leave"]/n})
            agg.update(c)
        n=max(1,agg["play_decisions"])
        summaries[actor]={"by_phase":by_phase,"overall":{
            "decisions":agg["decisions"],"play_decisions":agg["play_decisions"],"exchange_or_pass":agg["exchange_or_pass"],
            "score_mismatch":agg["score_mismatch"],"mean_selected_leave":agg["selected_leave_sum"]/n,
            "mean_best_static_leave":agg["best_static_leave_sum"]/n,
            "mean_selected_minus_best_static_leave":agg["selected_minus_best_static_leave_sum"]/n,
            "mean_static_equity_regret":agg["static_equity_regret_sum"]/n,
            "static_equity_top_rate":agg["selected_static_top"]/n,
            "alternative_leave_change_rate":agg["alternative_changes_leave"]/n,
            "selected_bingo_rate":agg["selected_bingos"]/n}}
    report={"experiment":"M1135","status":"RETROSPECTIVE_DESCRIPTIVE_ONLY","arm":"M1126_depth2",
        "runtime_seconds":time.perf_counter()-start,"lexicon_path":str(default_lexicon_path()),
        "klv2_path":str(configured_klv2_path()),"klv2_sha256":hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest(),
        "actors":summaries,"limitations":["actor racks are private to that actor and used only for retrospective analysis", "KLV2 is a common static comparator, not Quackle's own evaluation or an oracle", "outcomes are not used as policy inputs"]}
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({a:report["actors"][a]["overall"] for a in ACTORS},indent=2))
    return 0


if __name__=="__main__": raise SystemExit(main())
