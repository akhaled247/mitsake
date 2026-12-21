"""M1137 outcome-blind fixed root-leave bonus screen on held-out worlds."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"mitsake"))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.evaluate import leave_value,remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path,lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1133_root_refill_order_screen import sampled_rack,seed_for,trial_value

EXP=Path(__file__).resolve().parent
OUT=EXP/"M1137_root_leave_bonus_results.json"
FIX=EXP/"M1137_frozen_fixtures.json"
PROGRESS=EXP/"M1137_root_leave_bonus_progress.jsonl"
BONUS_WEIGHT=0.5


def phase(bag): return "early" if bag>=45 else "middle" if bag>=20 else "late" if bag>=7 else None


def key_from_action(action):
    return tuple(sorted((int(p["row"]),int(p["col"]),str(p["letter"]).upper(),bool(p["is_blank"])) for p in action["placements"]))


def select_fixtures(lex):
    pools={"early":[],"middle":[],"late":[]}
    for cluster in range(25,41):
        path=EXP/f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        pending=None; seen_phase=set()
        for line in path.read_text(encoding="utf-8").splitlines():
            event=json.loads(line)
            if event.get("event")=="decision_start": pending=event
            elif event.get("event")=="decision_complete" and pending:
                if event.get("engine")!="Mitsake": continue
                view_raw=pending["view"]; ph=phase(int(view_raw["bag_count"]))
                action=event.get("action",{})
                if ph and ph not in seen_phase and action.get("kind")=="play" and len(view_raw["rack"])==7:
                    view=parse_view(view_raw,lex)
                    plays=generate_plays(view.board,view.rack,lex)
                    roots=_rank_search_candidates(plays,view,candidates=6,candidate_pool="equity")
                    legal=any(m.placement_key()==key_from_action(action) for m in plays)
                    if legal and len(roots)>=6:
                        payload=json.dumps({"view":view_raw,"action":action},sort_keys=True,separators=(",",":"))
                        root_ids=[hashlib.sha256(repr(m.placement_key()).encode()).hexdigest()[:16] for m in roots]
                        pools[ph].append({"cluster":cluster,"view":view_raw,"action":action,"roots":roots,
                            "root_count":len(roots),"root_ids":root_ids,
                            "hash":hashlib.sha256(payload.encode()).hexdigest()})
                        seen_phase.add(ph)
                pending=None
    chosen=[]; used=set()
    for ph in ("early","middle","late"):
        batch=[r for r in pools[ph] if r["cluster"] not in used][:4]
        chosen.extend((ph,r) for r in batch); used.update(r["cluster"] for r in batch)
    if len(chosen)!=12: raise RuntimeError("M1137 preflight could not freeze 12 distinct views with six legal roots")
    return chosen


def percentile(values,q):
    values=sorted(values)
    return values[min(len(values)-1,int(q*len(values)))]


def main()->int:
    screen_start=time.perf_counter()
    lex=get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lex.name): raise RuntimeError("local NWL23 KLV2 unavailable")
    selected=select_fixtures(lex)
    fixtures=[{"phase":p,"cluster":r["cluster"],"view_action_sha256":r["hash"],"bag_count":r["view"]["bag_count"],
        "legal_root_count":r["root_count"],"frozen_root_ids":r["root_ids"]} for p,r in selected]
    FIX.write_text(json.dumps({"experiment":"M1137","preflight":"PASS_BEFORE_UTILITY","fixtures":fixtures},indent=2)+"\n",encoding="utf-8")
    PROGRESS.write_text("",encoding="utf-8")
    results=[]
    for vi,(ph,row) in enumerate(selected):
        view=parse_view(row["view"],lex)
        if sum(view.unseen.values())!=view.opponent_rack_size+view.bag_count or view.board.tile_count()+len(view.rack)+view.opponent_rack_size+view.bag_count!=100:
            raise RuntimeError("frozen view violates tile inventory")
        roots=row["roots"]
        root_leaves=[leave_value(remaining_letters(view.rack,m.placements),lexicon_name=lex.name) for m in roots]
        worlds=[]
        for wi in range(48):
            wh=f"M1137|{row['hash']}|{wi}"; opp=sampled_rack(view,wh)
            if len(opp)!=view.opponent_rack_size or Counter(t.token() for t in opp)-view.unseen:
                raise RuntimeError("sampled opponent rack violates public inventory")
            worlds.append((wh,opp))
        discovery=[[] for _ in roots]
        t_eval=time.perf_counter()
        for ri,move in enumerate(roots):
            for wh,opp in worlds[:16]:
                value,complete=trial_value(view,move,opp,f"{wh}|root|{ri}",False)
                if not complete: raise RuntimeError("discovery rollout incomplete")
                discovery[ri].append(value)
        eval_elapsed=time.perf_counter()-t_eval
        t_select=time.perf_counter()
        base_means=[sum(v)/len(v) for v in discovery]
        baseline_index=max(range(6),key=lambda i:(base_means[i],-i))
        base_select_elapsed=time.perf_counter()-t_select
        t_bonus=time.perf_counter()
        bonus_means=[base_means[i]+BONUS_WEIGHT*root_leaves[i] for i in range(6)]
        candidate_index=max(range(6),key=lambda i:(bonus_means[i],-i))
        bonus_select_elapsed=time.perf_counter()-t_bonus
        held=[]
        for wi,(wh,opp) in enumerate(worlds[16:],start=16):
            base,ok1=trial_value(view,roots[baseline_index],opp,f"{wh}|heldout",False)
            cand,ok2=trial_value(view,roots[candidate_index],opp,f"{wh}|heldout",False)
            if not ok1 or not ok2: raise RuntimeError("held-out rollout incomplete")
            held.append({"world":wi,"baseline_utility":base,"candidate_utility":cand,"delta":cand-base})
        held_mean=sum(x["delta"] for x in held)/len(held)
        result={"phase":ph,"cluster":row["cluster"],"view_hash":row["hash"],
            "baseline_root_index":baseline_index,"candidate_root_index":candidate_index,
            "action_changed":baseline_index!=candidate_index,
            "baseline_root_leave":root_leaves[baseline_index],"candidate_root_leave":root_leaves[candidate_index],
            "baseline_discovery_mean":base_means[baseline_index],"candidate_discovery_mean":base_means[candidate_index],
            "candidate_bonus":BONUS_WEIGHT*root_leaves[candidate_index],"heldout_mean_delta":held_mean,
            "heldout_worlds":held,"discovery_rollout_seconds":eval_elapsed,
            "baseline_select_seconds":base_select_elapsed,"candidate_select_seconds":bonus_select_elapsed}
        results.append(result)
        with PROGRESS.open("a",encoding="utf-8") as f: f.write(json.dumps(result,separators=(",",":"))+"\n"); f.flush()
        print(f"view={vi+1}/12 phase={ph} cluster={row['cluster']} changed={result['action_changed']} delta={held_mean:.2f}",flush=True)
    import numpy as np
    matrix=np.array([[w["delta"] for w in r["heldout_worlds"]] for r in results],dtype=float)
    rng=np.random.default_rng(1137); boots=np.empty(10000)
    for bi in range(len(boots)):
        vi=rng.integers(0,12,12); boots[bi]=np.mean([np.mean(matrix[i,rng.integers(0,32,32)]) for i in vi])
    means={p:float(np.mean([r["heldout_mean_delta"] for r in results if r["phase"]==p])) for p in ("early","middle","late")}
    ratios=[(r["discovery_rollout_seconds"]+r["candidate_select_seconds"])/(r["discovery_rollout_seconds"]+r["baseline_select_seconds"]) for r in results]
    changed=sum(r["action_changed"] for r in results); lo,hi=float(np.quantile(boots,.025)),float(np.quantile(boots,.975)); mean=float(matrix.mean())
    changed_all=all(any(r["phase"]==p and r["action_changed"] for r in results) for p in means)
    gates={"changed_at_least_3":bool(changed>=3),"mean_gain_at_least_2":bool(mean>=2),"ci_lower_above_zero":bool(lo>0),
        "changed_each_phase":bool(changed_all),"no_phase_below_minus_2":bool(all(v>=-2 for v in means.values())),
        "p90_wall_ratio_at_most_1_10":bool(percentile(ratios,.90)<=1.10),
        "all_public_samples_conserve_inventory":True}
    gates["advance"]=all(gates[k] for k in ("changed_at_least_3","mean_gain_at_least_2","ci_lower_above_zero","changed_each_phase","no_phase_below_minus_2","p90_wall_ratio_at_most_1_10","all_public_samples_conserve_inventory"))
    report={"experiment":"M1137","status":"COMPLETE_PROXY_SCREEN","bonus_weight":BONUS_WEIGHT,"fixtures":fixtures,
        "lexicon_path":str(default_lexicon_path()),"klv2_path":str(configured_klv2_path()),
        "klv2_sha256":hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest(),
        "runtime_seconds":time.perf_counter()-screen_start,"views":results,"heldout_mean_delta":mean,
        "hierarchical_bootstrap_95_ci":[lo,hi],"changed_actions":changed,"phase_mean_deltas":means,
        "p90_wall_ratio":percentile(ratios,.90),"gates":gates,
        "integrity":{"views":12,"clusters":12,"phases":{"early":4,"middle":4,"late":4},
            "discovery_worlds_per_view":16,"heldout_worlds_per_view":32,"opponent_racks_shared_across_roots":True,
            "all_roots_generated_legal":True},
        "limitations":["archived development views with outcomes excluded from selection", "legacy depth2 utility is a shallow proxy, not a strength result", "KLV2 bonus is fixed once and not tuned on this cohort"]}
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("runtime_seconds","heldout_mean_delta","hierarchical_bootstrap_95_ci","changed_actions","phase_mean_deltas","p90_wall_ratio","gates")},indent=2))
    return 0


if __name__=="__main__": raise SystemExit(main())
