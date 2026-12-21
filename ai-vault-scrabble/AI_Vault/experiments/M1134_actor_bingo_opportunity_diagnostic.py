"""Compare each actor's rack and board bingo opportunities in M1126 depth2 traces."""
from __future__ import annotations

import json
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
OUT = EXP / "M1134_actor_bingo_opportunity_results.json"
PROGRESS = EXP / "M1134_actor_bingo_opportunity_progress.jsonl"
ACTORS = ("Mitsake", "Quackle Toronto")


def phase_for(bag):
    return "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else "bag_lt_7"


def add_observation(counters, actor, outcome, phase, view, bingos, rack_bingos, selected):
    for key, counter in (("overall", counters[actor]["overall"]),
                         ("by_result", counters[actor]["by_result"][outcome]),
                         ("by_phase", counters[actor]["by_phase"][phase])):
        counter["decisions"] += 1
        counter["board_bingo_positions"] += bool(bingos)
        counter["board_bingo_moves"] += len(bingos)
        counter["rack_intrinsic_positions"] += bool(rack_bingos)
        counter["rack_intrinsic_bingo_moves"] += len(rack_bingos)
        counter["selected_bingo"] += selected
        counter["selected_bingo_when_available"] += selected and bool(bingos)
        counter["missed_board_bingo_opportunity"] += bool(bingos) and not selected
        counter["rack_bingo_blocked_by_board"] += bool(rack_bingos) and not bool(bingos)
        counter["board_enables_bingo_without_rack_word"] += bool(bingos) and not bool(rack_bingos)


def summarize(counter):
    out = dict(counter)
    n = max(1, counter["decisions"])
    opportunities = counter["board_bingo_positions"]
    rack_opportunities = counter["rack_intrinsic_positions"]
    out["board_opportunity_rate"] = opportunities / n
    out["rack_intrinsic_rate"] = rack_opportunities / n
    out["bingo_conversion_given_board_opportunity"] = counter["selected_bingo_when_available"] / max(1, opportunities)
    out["miss_rate_given_board_opportunity"] = counter["missed_board_bingo_opportunity"] / max(1, opportunities)
    out["board_block_rate_given_rack_word"] = counter["rack_bingo_blocked_by_board"] / max(1, rack_opportunities)
    return out


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    counts = {a:{"overall":Counter(),"by_result":defaultdict(Counter),"by_phase":defaultdict(Counter)} for a in ACTORS}
    PROGRESS.write_text("",encoding="utf-8")
    started=time.perf_counter()
    processed=0
    for cluster in range(1,41):
        pair=json.loads((EXP/f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game in pair["games"]:
            spread=float(game["game_summary"]["mitsake_spread"])
            outcome="win" if spread>0 else "loss" if spread<0 else "draw"
            pending=None
            for line in (EXP/game["trace"]).read_text(encoding="utf-8").splitlines():
                event=json.loads(line)
                if event.get("event")=="decision_start":
                    pending=event
                    continue
                if event.get("event")!="decision_complete" or pending is None:
                    continue
                actor=event.get("engine")
                if actor not in counts:
                    pending=None
                    continue
                view=parse_view(pending["view"],lex)
                plays=generate_plays(view.board,view.rack,lex)
                bingos=[m for m in plays if len(m.placements)==7]
                rack_plays=generate_plays(Board(),view.rack,lex)
                rack_bingos=[m for m in rack_plays if len(m.placements)==7]
                action=event.get("action",{})
                selected=action.get("kind")=="play" and len(action.get("placements",[]))==7
                actor_outcome=outcome if actor=="Mitsake" else ("win" if outcome=="loss" else "loss" if outcome=="win" else "draw")
                phase=phase_for(view.bag_count)
                add_observation(counts,actor,actor_outcome,phase,view,bingos,rack_bingos,selected)
                processed+=1
                if processed%100==0:
                    progress={"decisions":processed,"elapsed_seconds":time.perf_counter()-started}
                    with PROGRESS.open("a",encoding="utf-8") as stream:
                        stream.write(json.dumps(progress)+"\n")
                        stream.flush()
                    print(f"decisions={processed} elapsed={progress['elapsed_seconds']:.1f}s",flush=True)
                pending=None
    report={"experiment":"M1134","status":"RETROSPECTIVE_DESCRIPTIVE_ONLY","arm":"M1126_depth2",
            "runtime_seconds":time.perf_counter()-started,"decision_count":processed,
            "lexicon_path":str(default_lexicon_path()),"actors":{},
            "limitations":["M1126 outcomes are retrospective and confounded", "each actor's own rack is available only in that actor's recorded view; these private racks were used for diagnostics and must not be used as Mitsake policy inputs", "bingo availability is not win probability"]}
    for actor in ACTORS:
        report["actors"][actor]={
            "overall":summarize(counts[actor]["overall"]),
            "by_game_result":{k:summarize(v) for k,v in counts[actor]["by_result"].items()},
            "by_bag_phase":{k:summarize(v) for k,v in counts[actor]["by_phase"].items()}}
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"runtime_seconds":report["runtime_seconds"],"decision_count":processed,
        "overall":{a:report["actors"][a]["overall"] for a in ACTORS}},indent=2))
    return 0


if __name__=="__main__": raise SystemExit(main())
