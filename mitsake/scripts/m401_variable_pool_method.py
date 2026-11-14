"""M-401 two-finalist paired-evidence gate (fresh-root diagnostic)."""
from __future__ import annotations
import hashlib, math, random, statistics, time
from pathlib import Path
from scripts import m388_candidate_support as base
base.HOLDOUT_WORLDS=64
T_CRITICAL=3.106

class InsufficientCandidatePool(ValueError):
 def __init__(self,count):
  self.count=count
  super().__init__(f'M-401 root has only {count} ranked candidates; minimum is 20')

def holdout_call_count(candidate_count,worlds=64):
 if not 20<=candidate_count<=48:raise ValueError('M-401 candidate count must be 20..48')
 return candidate_count*worlds

def _seed(label,row):
 raw=f"M401:{label}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode('ascii')
 return int.from_bytes(hashlib.sha256(raw).digest()[:8],'little')

def _value(view,move,world,seed,deadline):
 if time.perf_counter()>deadline:raise TimeoutError('M-401 root exceeded 120-second cap')
 import scrabble_engine.native_bridge as bridge
 v=bridge.native_diagnostic_depth2_trial_value(view,move,world,seed=seed&((1<<64)-1),transition='legacy')
 if not (-float('inf')<v<float('inf')):raise ValueError('nonfinite M-401 evaluator value')
 return float(v)

def paired_lower_bound(challenger,incumbent):
 if len(challenger)!=12 or len(incumbent)!=12:raise ValueError('gate requires twelve paired final worlds')
 d=[float(c)-float(i) for c,i in zip(challenger,incumbent)]
 mean=statistics.fmean(d);sd=statistics.stdev(d)
 return mean-T_CRITICAL*sd/math.sqrt(len(d)),mean

def select_finalist(samples):
 if len(samples)!=2 or any(len(x)!=12 for x in samples):raise ValueError('two finalists need twelve shared final worlds')
 means=[statistics.fmean(x) for x in samples]
 static_slot=max(range(2),key=lambda j:(means[j],-j))
 qualified=[j for j in range(1,2) if paired_lower_bound(samples[j],samples[0])[0]>0]
 gate_slot=max(qualified,key=lambda j:(means[j],-j)) if qualified else 0
 return static_slot,gate_slot,len(qualified)

def _protected(view,candidates,unseen,opponent_size,seed,deadline):
 if not 20<=len(candidates)<=48:raise ValueError('M-401 requires 20..48 candidates')
 rng=random.Random(seed);core=candidates[:12];challengers=candidates[12:20]
 core_samples=[[] for _ in core];challenger_samples=[[] for _ in challengers];calls=0
 for r in range(4):
  world=base._draw_world(rng,unseen,opponent_size)
  for i,m in enumerate(core):core_samples[i].append(_value(view,m,world,seed+r*1009+i,deadline));calls+=1
 incumbent=max(range(12),key=lambda i:(statistics.fmean(core_samples[i]),-i))
 for r in range(3):
  world=base._draw_world(rng,unseen,opponent_size)
  for i,m in enumerate(challengers):challenger_samples[i].append(_value(view,m,world,seed+50000+r*1009+i,deadline));calls+=1
 top=sorted(range(8),key=lambda i:(-statistics.fmean(challenger_samples[i]),i))[:1]
 finalists=[incumbent]+[12+i for i in top];samples=[[] for _ in finalists]
 for r in range(12):
  world=base._draw_world(rng,unseen,opponent_size)
  for j,cand_i in enumerate(finalists):samples[j].append(_value(view,candidates[cand_i],world,seed+100000+r*1009+cand_i,deadline));calls+=1
 if calls!=96:raise AssertionError(f'M-401 protected used {calls} calls')
 means=[statistics.fmean(x) for x in samples]
 static_slot,gate_slot,qualified_count=select_finalist(samples)
 lowers=[paired_lower_bound(samples[j],samples[0])[0] for j in range(1,2)]
 return {'static_choice':finalists[static_slot],'gate_choice':finalists[gate_slot],
  'evaluations':calls,'static_selected_challenger':finalists[static_slot]>=12,
  'gate_selected_challenger':finalists[gate_slot]>=12,'gate_pass_count':qualified_count,
  'gate_rejected_static_challenger':finalists[static_slot]!=finalists[gate_slot],
  'incumbent_preserved':gate_slot==0,'paired_lower_bounds_min':min(lowers),'paired_lower_bounds_max':max(lowers)}

def _analyze_root(row,lexicon):
 started=time.perf_counter();deadline=started+120.0
 try:
  view,narrow,unseen,opponent_size=base._root_context(row,lexicon)
 except ValueError as exc:
  if 'root has fewer than two unique legal candidates' not in str(exc):raise
  board=base._board(row['board_before']);rack=base._rack(row['acting_rack_before'])
  available=len(base.generate_plays(board,rack,lexicon))
  raise InsufficientCandidatePool(available) from exc
 wide=base.native_rank_search_candidates(view,candidates=48,candidate_pool='equity_score_union')[:48]
 plays=base.generate_plays(view.board,view.rack,lexicon)
 pywide=base._rank_search_candidates(plays,view,candidates=48,candidate_pool='equity_score_union')[:48]
 keys=[base._placements_key(m) for m in wide]
 if keys!=[base._placements_key(m) for m in pywide]:raise ValueError('M-401 Python/Rust candidate parity failure')
 if len(wide)<20:raise InsufficientCandidatePool(len(wide))
 if len(wide)>48 or len(set(keys))!=len(keys) or keys[:12]!=[base._placements_key(m) for m in narrow]:raise ValueError('M-401 candidate uniqueness/nested-prefix failure')
 legal={base._placements_key(m) for m in plays}
 if any(k not in legal for k in keys):raise ValueError('M-401 illegal candidate')
 base._value=_value
 baseline=base._sequential(narrow,view,unseen,opponent_size,_seed('discovery:narrow',row),base.ACTIVE_NARROW,base.ROUNDS_NARROW,deadline)
 protected=_protected(view,wide,unseen,opponent_size,_seed('discovery:protected',row),deadline)
 candidate_count=len(wide)
 holdout_calls=holdout_call_count(candidate_count)
 hs=_seed('holdout:variable_pool',row);hrng=random.Random(hs);sums=[0.0]*candidate_count
 for w in range(64):
  world=base._draw_world(hrng,unseen,opponent_size)
  for i,m in enumerate(wide):sums[i]+=_value(view,m,world,hs+w,deadline)
 means=[x/64 for x in sums];oracle=max(range(candidate_count),key=lambda i:(means[i],-i))
 narrow_i=keys.index(base._placements_key(narrow[baseline['choice']]))
 static_i=protected['static_choice'];gate_i=protected['gate_choice']
 elapsed=time.perf_counter()-started
 if elapsed>120:raise TimeoutError('M-401 root exceeded 120-second cap')
 return {'seed':int(row['seed']),'game_index':int(row['game_index']),'turn_index':int(row['turn_index']),
  'narrow_holdout_regret':means[oracle]-means[narrow_i],
  'static_protected_holdout_regret':means[oracle]-means[static_i],
  'gated_holdout_regret':means[oracle]-means[gate_i],
  'gated_minus_static_regret':(means[oracle]-means[gate_i])-(means[oracle]-means[static_i]),
  'gated_minus_narrow_regret':(means[oracle]-means[gate_i])-(means[oracle]-means[narrow_i]),
  'narrow_evaluations':baseline['evaluations'],'protected_evaluations':protected['evaluations'],
  'candidate_universe_count':candidate_count,'holdout_calls':holdout_calls,'holdout_worlds':64,'calls_completed':192+holdout_calls,
  'static_selected_challenger':protected['static_selected_challenger'],
  'gate_selected_challenger':protected['gate_selected_challenger'],
  'gate_pass_count':protected['gate_pass_count'],'gate_rejected_static_challenger':protected['gate_rejected_static_challenger'],
  'incumbent_preserved':protected['incumbent_preserved'],
  'paired_lower_bounds_min':protected['paired_lower_bounds_min'],'paired_lower_bounds_max':protected['paired_lower_bounds_max'],
  'elapsed_seconds':elapsed}
