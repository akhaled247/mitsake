"""M-1039 local deadline propagation and parity diagnostic."""
from __future__ import annotations
import hashlib, json, os, platform, subprocess, sys, time
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1039_parallel_inner_movegen_deadline_preregistration.md"
OUT = EXP / "M-1039_profile.json"
LEXICON = PACKAGE / "lexicons" / "nwl23.txt"
FIXTURES = ((103910007, "early", 4), (103910017, "mid", 20), (103910027, "late", None))
BASE = dict(candidates=12, trials=64, rollout_depth=2, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity_score_union",
            depth2_inner_eval="score", depth2_objective="spread", reply_eval="max_score",
            rollout_utility="legacy", depth2_transition="legacy",
            reject_score_sacrifice_override=True, search_depth2_allocator="uniform",
            search_depth2_parallel_inner_movegen=True)

def digest(x): return hashlib.sha256(repr(x).encode()).hexdigest()

def make_position(lex, seed, phase, plies):
    from scrabble_engine.game import Game
    from scrabble_engine.agents import GreedyAgent
    g=Game.new(lex, seed=seed); greedy=GreedyAgent()
    for i in range(100):
        if plies is not None and i >= plies: break
        if phase == "late" and 7 <= len(g.bag) <= 14: break
        g.apply(greedy.choose(g.public_view()))
    return g

def run(g, seed, cap, cooperative):
    import copy
    from scrabble_engine.agents import SearchAgent
    a=SearchAgent(seed=seed, rollout_depth_ms_cap=cap,
       search_cooperative_movegen_deadline=cooperative, **BASE)
    t=time.perf_counter(); move=a.choose(g.public_view(g.turn)); wall=time.perf_counter()-t
    s=a.last_stats
    if s is None: raise RuntimeError("missing stats")
    legal=move is not None
    if legal:
        copy.deepcopy(g).apply(move)
    return dict(action=repr(move), action_digest=digest(move), legal=legal, wall_seconds=wall,
      cap_overrun_ms=max(0, wall*1000-cap), full_trials=int(s.depth2_trials_full),
      fallback_trials=int(s.depth2_trials_fallback_depth1), cap_hit=bool(s.depth2_cap_hit),
      movegen_interrupted=bool(s.movegen_deadline_interrupted),
      root_interrupted=bool(s.root_movegen_interrupted), simulations=int(s.simulations))

def main():
    if OUT.exists(): raise SystemExit(f"refuse overwrite: {OUT}")
    from scrabble_engine.lexicon import get_cached_lexicon
    os.environ["SCRABBLE_ENGINE"]="rust"
    lex=get_cached_lexicon(str(LEXICON.resolve())); positions=[]; parity=True
    for fixture, phase, plies in FIXTURES:
        g=make_position(lex, fixture, phase, plies)
        if phase == "late" and not 7 <= len(g.bag) <= 14: raise RuntimeError("late fixture missed frozen bag window")
        ss=fixture ^ 0x1039A000
        pos=dict(fixture_seed=fixture, phase=phase, plies=len(g.history), bag_count=len(g.bag),
                 public_digest=digest(g.public_view(g.turn)))
        for label, cap in (("parity", 3600000.0), ("bounded",1200.0)):
            c=run(g,ss,cap,False); t=run(g,ss,cap,True)
            pos[label]={"control":c,"treatment":t}
            if label == "parity":
                parity &= c["full_trials"] == t["full_trials"] == 768 and c["action_digest"] == t["action_digest"] and c["legal"] and t["legal"] and not c["movegen_interrupted"] and not t["movegen_interrupted"]
            else:
                if not c["legal"] or not t["legal"] or t["wall_seconds"]*1000 > 1320: parity=False
        positions.append(pos)
    payload=dict(experiment_id="M-1039", status="PARITY_PASS" if parity else "DIAGNOSTIC_GATE_FAILED",
       local_only=True, no_official_seeds=True, m1038="held_reserved_not_invoked", positions=positions,
       platform=platform.platform(), git_head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip())
    OUT.write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8"); print(json.dumps(payload,indent=2))
if __name__ == "__main__":
    sys.path.insert(0,str(PACKAGE)); main()
