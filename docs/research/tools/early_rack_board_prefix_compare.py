"""Compare same-prefix changed eligible Search turns from paired turn JSONL files."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("turn_dir",type=Path); ap.add_argument("--min-bag",type=int,default=20); ap.add_argument("--out",type=Path,default=None); args=ap.parse_args()
    data={"control":{},"candidate":{}}
    for path in sorted(args.turn_dir.glob("*_turns.jsonl")):
        arm=path.name.split("_")[0]
        if arm not in data: continue
        for line in path.open(encoding="utf-8"):
            e=json.loads(line)
            if e.get("event_type")!="completed_decision": continue
            key=(int(e["seed"]),int(e["game_index"]))
            data[arm].setdefault(key,[]).append(e)
    for arm in data:
        for key in data[arm]: data[arm][key].sort(key=lambda x:int(x["turn_index"]))
    common_search=changed_search=aligned_eligible=changed_eligible=diverged=pairs=0
    for key in sorted(set(data["control"])&set(data["candidate"])):
        c=data["control"][key]; d=data["candidate"][key]; pairs+=1
        for ec,ed in zip(c,d):
            if int(ec["turn_index"])!=int(ed["turn_index"]): break
            if (ec.get("board_before")!=ed.get("board_before") or
                ec.get("scores_before")!=ed.get("scores_before") or
                ec.get("bag_count_before")!=ed.get("bag_count_before") or
                ec.get("player")!=ed.get("player")): break
            search_turn=int(ec["player"])==int(ec["search_seat"])
            eligible=search_turn and int(ec.get("bag_count_before",0))>=args.min_bag
            same=(ec.get("move_kind")==ed.get("move_kind") and ec.get("move_notation")==ed.get("move_notation") and ec.get("move_score")==ed.get("move_score"))
            if eligible:
                aligned_eligible+=1
                if not same: changed_eligible+=1
            if search_turn:
                common_search+=1
                if not same: changed_search+=1
            if not same:
                diverged+=1; break
    out={"paired_games":pairs,"diverged":diverged,"common_search_turns":common_search,"changed_search_turns":changed_search,"aligned_eligible_turns":aligned_eligible,"changed_eligible_turns":changed_eligible,"changed_eligible_rate":changed_eligible/aligned_eligible if aligned_eligible else None,"min_bag":args.min_bag}
    if args.out: args.out.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,indent=2))
if __name__=="__main__": main()
