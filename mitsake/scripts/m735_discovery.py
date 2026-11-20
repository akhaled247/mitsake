"""Pure M735 counterexample discovery and matched-cohort analysis."""
from __future__ import annotations
import hashlib, math, random, statistics
from collections import Counter
from collections.abc import Sequence
from typing import Any

def champion_selected_action(view: Any, seed: int) -> Any:
    """Evaluate the registry champion with its settings made explicit for M735."""
    from scrabble_engine.agents import SearchAgent
    agent=SearchAgent(
        seed=int(seed), candidates=6, trials=4, exact_endgame=True,
        opponent_rack_model="uniform", reply_eval="max_score",
        rollout_utility="legacy", pair_trial_samples=False,
        isolated_trial_sampling=False, rollout_depth=1,
        rollout_depth_ms_cap=2500.0, reject_score_sacrifice_override=True,
        candidate_pool="equity",
    )
    return agent.choose(view)


def move_identity(action: Any) -> Any:
    """Stable action identity independent of score/display metadata."""
    if not hasattr(action,"kind"):
        try: hash(action); return action
        except TypeError: return repr(action)
    return (str(action.kind), tuple(sorted((int(p.row),int(p.col),str(p.letter),bool(p.is_blank)) for p in action.placements)), tuple(action.exchange))

def support_with_champion_action(ranked_actions: Sequence[Any], champion_action: Any, *, key=move_identity) -> list[Any]:
    """Keep first 12 ranked legal actions and append the champion action if absent."""
    if len(ranked_actions)<12: raise ValueError("M735 requires at least 12 ranked legal actions")
    base=list(ranked_actions[:12]); keys=[key(a) for a in base]
    if len(set(keys))!=len(keys): raise ValueError("M735 ranked support contains duplicate actions")
    if key(champion_action) not in keys: base.append(champion_action)
    return base

def _matrix(values:Sequence[Sequence[float]],worlds:int,label:str)->list[list[float]]:
    rows=[list(map(float,row)) for row in values]
    if not rows or any(len(row)!=worlds for row in rows): raise ValueError(f"{label} must contain a nonempty candidates x {worlds} matrix")
    if any(not math.isfinite(x) for row in rows for x in row): raise ValueError(f"{label} contains a nonfinite value")
    return rows

def pilot_disagreement(candidate_values:Sequence[Sequence[float]],champion_index:int)->dict[str,Any]:
    values=_matrix(candidate_values,8,"M735 pilot")
    if not 0<=champion_index<len(values): raise ValueError("invalid champion action index")
    means=[statistics.fmean(row) for row in values]; best=max(range(len(means)),key=lambda i:(means[i],-i))
    return {"means":means,"best_index":best,"disagreement":means[best]-means[champion_index]}

def holdout_regret(candidate_values:Sequence[Sequence[float]],champion_index:int)->dict[str,Any]:
    values=_matrix(candidate_values,128,"M735 holdout")
    if not 0<=champion_index<len(values): raise ValueError("invalid champion action index")
    means=[statistics.fmean(row) for row in values]; best=max(range(len(means)),key=lambda i:(means[i],-i))
    return {"means":means,"best_index":best,"champion_regret":means[best]-means[champion_index]}

def match_roots(rows:Sequence[dict[str,Any]],*,caliper_floor:int=10,caliper_fraction:float=.10)->list[tuple[dict[str,Any],dict[str,Any]]]:
    """Adjacent optimal 1-D legal-count matches within each fixed bag band."""
    if caliper_floor<0 or not 0<=caliper_fraction<1: raise ValueError("invalid matching caliper")
    ids=[(int(r["seed"]),int(r["game_index"])) for r in rows]
    if len(set(ids))!=len(ids): raise ValueError("duplicate root identity")
    bands={"bag_1_10":[],"bag_11_20":[]}
    for r in rows:
        bag=int(r["bag_count"]); legal=int(r["legal_move_count"])
        if not 1<=bag<=20 or legal<12: raise ValueError("ineligible M735 root")
        bands["bag_1_10" if bag<=10 else "bag_11_20"].append(r)
    pairs=[]
    for band,group in bands.items():
        group=sorted(group,key=lambda r:(int(r["legal_move_count"]),int(r["seed"]),int(r["game_index"])))
        i=0
        while i+1<len(group):
            a,b=group[i:i+2]; x,y=int(a["legal_move_count"]),int(b["legal_move_count"])
            cap=max(caliper_floor,math.ceil(caliper_fraction*max(x,y)))
            if y-x<=cap:
                pairs.append((a,b)); i+=2
            else:
                # Greedy adjacent matching in sorted one-dimensional branch count:
                # the lower-count root cannot match any later root inside its caliper.
                i+=1
    return pairs

def select_mined_pairs(pairs:Sequence[tuple[dict[str,Any],dict[str,Any]]],*,per_band:int=10)->list[dict[str,Any]]:
    if per_band<1: raise ValueError("per_band must be positive")
    grouped={"bag_1_10":[],"bag_11_20":[]}
    for a,b in pairs:
        band="bag_1_10" if int(a["bag_count"])<=10 else "bag_11_20"
        if (int(b["bag_count"])<=10)!=(band=="bag_1_10"): raise ValueError("pair crosses bag bands")
        if "disagreement" not in a or "disagreement" not in b: raise ValueError("missing pilot disagreement")
        mined,control=sorted((a,b),key=lambda r:(-float(r["disagreement"]),int(r["seed"]),int(r["game_index"])))
        grouped[band].append({"mined":mined,"control":control,"pilot_gap":float(mined["disagreement"])-float(control["disagreement"])})
    selected=[]
    for band,group in grouped.items():
        if len(group)<per_band: raise ValueError(f"insufficient matched pairs in {band}")
        group.sort(key=lambda p:(-float(p["mined"]["disagreement"]),int(p["mined"]["seed"]),int(p["mined"]["game_index"])))
        selected.extend(group[:per_band])
    return selected

def paired_bootstrap(deltas:Sequence[float],*,resamples:int=20000,seed:int=7351901)->dict[str,Any]:
    vals=list(map(float,deltas))
    if not vals or any(not math.isfinite(x) for x in vals) or resamples<1: raise ValueError("invalid paired differences or resample count")
    rng=random.Random(seed); n=len(vals); means=[]
    for _ in range(resamples): means.append(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)))
    means.sort(); return {"mean":statistics.fmean(vals),"ci95":[means[int(.025*(resamples-1))],means[int(.975*(resamples-1))]],"resamples":resamples,"seed":seed}

def derive_world_seed(root_seed:int,game_index:int,world_index:int,stream:str)->int:
    if stream not in {"pilot","holdout"} or world_index<0: raise ValueError("invalid M735 world stream/index")
    payload=f"M735:{stream}:{int(root_seed)}:{int(game_index)}:{int(world_index)}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8],"little")


def root_world_seed(seed:int,game_index:int,turn_index:int)->int:
    payload=f"M735:root:{int(seed)}:{int(game_index)}:{int(turn_index)}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8],"little")

def sample_common_worlds(unseen_tokens:Sequence[str],opponent_size:int,*,root_seed:int,game_index:int,stream:str)->list[dict[str,Any]]:
    if stream not in {"pilot","holdout"}: raise ValueError("invalid M735 world stream")
    count=8 if stream=="pilot" else 128
    if opponent_size<1 or opponent_size>len(unseen_tokens): raise ValueError("invalid opponent rack size")
    unseen=[str(x) for x in unseen_tokens]
    rng=random.Random(int(root_seed) if stream=="pilot" else int(root_seed)^0x735128)
    worlds=[]
    for i in range(count):
        rack=rng.sample(unseen,opponent_size)
        if len(rack)!=opponent_size or not Counter(rack)<=Counter(unseen): raise AssertionError("M735 world violates tile inventory")
        worlds.append({"world_index":i,"rack":rack,"evaluator_seed":derive_world_seed(root_seed,game_index,i,stream)})
    return worlds

def evaluate_support_worlds(view:Any,candidates:Sequence[Any],worlds:Sequence[dict[str,Any]])->list[list[float]]:
    """Evaluate candidates on common sampled racks with the frozen legal-state depth-2 oracle."""
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value
    from scrabble_engine.m692_public_data import serialize_view
    if not candidates or not worlds: raise ValueError("M735 evaluation needs candidates and worlds")
    before=serialize_view(view); matrix=[[] for _ in candidates]
    for world in worlds:
        rack=world["rack"]; seed=int(world["evaluator_seed"])
        if len(rack)!=int(view.opponent_rack_size) or not Counter(rack)<=Counter({str(k):int(v) for k,v in view.unseen.items()}):
            raise ValueError("M735 sampled world is not public-inventory consistent")
        for i,move in enumerate(candidates):
            value=float(native_diagnostic_depth2_trial_value(view,move,rack,seed=seed,transition="legal_state",reply_model="max_score"))
            if not math.isfinite(value): raise ValueError("M735 evaluator returned a nonfinite value")
            matrix[i].append(value)
    if serialize_view(view)!=before: raise AssertionError("M735 evaluator mutated its public view")
    expected=8 if len(worlds)==8 else 128 if len(worlds)==128 else None
    if expected is None or any(len(row)!=expected for row in matrix): raise ValueError("M735 world count mismatch")
    return matrix

def prepare_root(row:dict[str,Any],lexicon:Any,*,champion_seed:int|None=None)->dict[str,Any]:
    """Rebuild and verify public root, native top-12 support, and champion-action inclusion."""
    try:
        from m377_paired_sequential_move_identification import _root_context
    except ModuleNotFoundError:
        from scripts.m377_paired_sequential_move_identification import _root_context
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.agents import _rank_search_candidates
    view,native_top12,unseen_tokens,opponent_size=_root_context(row,lexicon)
    if len(native_top12)!=12: raise ValueError("M735 needs 12 unique native top candidates")
    py_plays=generate_plays(view.board,view.rack,view.lexicon)
    py_top12=_rank_search_candidates(py_plays,view,candidates=12,candidate_pool="equity_score_union")[:12]
    if [move_identity(x) for x in native_top12]!=[move_identity(x) for x in py_top12]: raise ValueError("M735 Rust/Python native support order mismatch")
    seed=int(champion_seed if champion_seed is not None else root_world_seed(row["seed"],row["game_index"],row["turn_index"]))
    champion=champion_selected_action(view,seed)
    if champion.kind!="play" or move_identity(champion) not in {move_identity(x) for x in py_plays}: raise ValueError("M735 champion selected a nonlegal/nonplay action")
    support=support_with_champion_action(native_top12,champion)
    champion_index=next(i for i,x in enumerate(support) if move_identity(x)==move_identity(champion))
    return {"view":view,"native_top12":native_top12,"support":support,"champion_action":champion,"champion_index":champion_index,"support_size":len(support),"unseen_tokens":unseen_tokens,"opponent_size":opponent_size,"root_seed":root_world_seed(row["seed"],row["game_index"],row["turn_index"])}


def evaluate_root_stage(row:dict[str,Any],lexicon:Any,stream:str)->dict[str,Any]:
    """Run the frozen champion-action support screen or independent holdout on one root."""
    from scrabble_engine.m692_public_data import serialize_view
    context=prepare_root(row,lexicon)
    view=context["view"]; candidates=context["support"]; champion_index=context["champion_index"]
    root_seed=context["root_seed"]
    worlds=sample_common_worlds(context["unseen_tokens"],context["opponent_size"],root_seed=root_seed,game_index=int(row["game_index"]),stream=stream)
    before=serialize_view(view)
    started=__import__("time").perf_counter()
    matrix=evaluate_support_worlds(view,candidates,worlds)
    if serialize_view(view)!=before: raise AssertionError("M735 public root changed during evaluation")
    summary=(pilot_disagreement(matrix,champion_index) if stream=="pilot" else holdout_regret(matrix,champion_index))
    return {"seed":int(row["seed"]),"game_index":int(row["game_index"]),"turn_index":int(row["turn_index"]),
      "stage":stream,"bag_count":int(row["bag_count_before"]),"legal_move_count":int(row["legal_move_count"]),
      "support_size":len(candidates),"champion_index":champion_index,"champion_action":move_identity(context["champion_action"]),
      "worlds":len(worlds),"calls":len(candidates)*len(worlds),
      "world_seeds_sha256":hashlib.sha256(",".join(str(x["evaluator_seed"]) for x in worlds).encode("ascii")).hexdigest(),
      "value_matrix":matrix,"elapsed_seconds":__import__("time").perf_counter()-started,**summary}
