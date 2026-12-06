"""Posthoc fixed-world evaluation of M908 selected moves; descriptive only."""
from __future__ import annotations
import hashlib, json, math, pathlib, random, statistics, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[1]; REPO=ROOT.parent
EXP=REPO/'ai-vault-scrabble/AI_Vault/experiments/M-908'; OUT=EXP/'fixed_evaluator_diagnosis.json'
ARMS=('uniform_12x8_400ms','uniform_24x4_400ms'); WORLDS=256
sys.path.insert(0,str(ROOT))
from scripts.m310_candidate_audit import _board,_rack,_public_unseen
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import Move,generate_plays
from scrabble_engine.rules import Placement
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if OUT.exists(): raise FileExistsError(OUT)
 reservation=json.loads((EXP.parent/'M-908_seed_reservation.json').read_text())
 if reservation.get('status')!='COMPLETE_ANALYZED' or not reservation.get('outcome_analysis_performed'):
  raise ValueError('registered primary analysis must be complete')
 grouped={a:{} for a in ARMS}; paths=[]
 for seed in range(20297612,20297624):
  for arm in ARMS:
   p=EXP/'data'/str(seed)/arm/'turns.jsonl'; paths.append(p)
   for line in p.open(encoding='utf-8'):
    r=json.loads(line)
    if r.get('agent_id')=='search':
     key=(r['seed'],r['game_index'],r['player'],tuple(r['board_before']),r['acting_rack_before'],tuple(r['scores_before']),r['bag_count_before'],int(r['public_view_before']['consecutive_zeros']))
     if key in grouped[arm]: raise ValueError(f'duplicate state {key[:3]}')
     grouped[arm][key]=r
 common=sorted(set(grouped[ARMS[0]])&set(grouped[ARMS[1]]),key=repr); lex=get_cached_lexicon(str(default_lexicon_path())); observations=[]; start=time.perf_counter()
 for ix,key in enumerate(common,1):
  control,treatment=(grouped[a][key] for a in ARMS)
  if control['move_kind']!='play' or treatment['move_kind']!='play': raise ValueError('non-play state in cohort')
  row=control; board=_board(row['board_before']); rack=_rack(row['acting_rack_before']); unseen=_public_unseen(row['board_before'],rack); opponent=int(row['rack_sizes_before'][1-int(row['player'])]); tokens=[x for x,n in sorted(unseen.items()) for _ in range(n)]
  if len(tokens)!=opponent+int(row['bag_count_before']): raise ValueError('unseen tile accounting mismatch')
  view=PublicView(board=board,rack=rack,unseen=unseen,opponent_rack_size=opponent,bag_count=int(row['bag_count_before']),scores=tuple(map(int,row['scores_before'])),player=int(row['player']),lexicon=lex,endgame_mode='wespa_double',consecutive_zeros=int(row['public_view_before']['consecutive_zeros']))
  legal={tuple(sorted((p.row,p.col,p.letter,bool(p.is_blank)) for p in m.placements)) for m in generate_plays(board,rack,lex)}; moves=[]
  for z in (control,treatment):
   act=z['move_before']; move=Move(kind='play',placements=tuple(Placement(row=int(p['row']),col=int(p['col']),letter=p['letter'],is_blank=bool(p['is_blank'])) for p in act['placements']),score=int(act['score']),words=tuple(act['words']))
   move_key=tuple(sorted((p.row,p.col,p.letter,bool(p.is_blank)) for p in move.placements))
   if move_key not in legal: raise ValueError(f'illegal recorded move {key[:3]}')
   if z['search_decision_diagnostics']['selected_notation']!=z['move_notation']: raise ValueError('selected move mismatch')
   moves.append(move)
  sd=int.from_bytes(hashlib.sha256(b'M908-posthoc:'+json.dumps(key,separators=(',',':')).encode()).digest()[:8],'little'); rng=random.Random(sd); paired=[]
  for j in range(WORLDS):
   world=rng.sample(tokens,opponent); seed=(sd+j)&((1<<64)-1)
   c=native_diagnostic_depth2_trial_value(view,moves[0],world,seed=seed); t=native_diagnostic_depth2_trial_value(view,moves[1],world,seed=seed); paired.append(t-c)
  observations.append({'seed':key[0],'game_index':key[1],'player':key[2],'control_move':control['move_notation'],'treatment_move':treatment['move_notation'],'treatment_minus_control_mean':statistics.fmean(paired),'paired_world_sd':statistics.stdev(paired)})
  if ix%5==0 or ix==len(common): print(f'{ix}/{len(common)} states elapsed={time.perf_counter()-start:.1f}s',flush=True)
 d=[x['treatment_minus_control_mean'] for x in observations]; mean=statistics.fmean(d); se=statistics.stdev(d)/math.sqrt(len(d)) if len(d)>1 else None
 # Two-sided t interval, df=54; critical value for 95% from scipy if available, otherwise fixed df=54 value.
 try:
  from scipy.stats import t as student_t
  critical=float(student_t.ppf(.975,len(d)-1))
 except ImportError: critical=2.0049
 report={'experiment_id':'M-908-posthoc-fixed-evaluator-diagnosis','status':'DESCRIPTIVE_ONLY','primary_analysis_sha256':sha(EXP/'analysis.json'),'method_source':'mitsake/scrabble_native/src/search.rs depth-2 legal-state max-score diagnostic via native_diagnostic_depth2_trial_value','method_source_sha256':sha(ROOT/'scrabble_native/src/search.rs'),'script_sha256':sha(pathlib.Path(__file__)),'worlds_per_state':WORLDS,'matched_state_count':len(d),'mean_treatment_minus_control':mean,'state_level_standard_error':se,'state_level_95pct_t_interval':[mean-critical*se,mean+critical*se] if se is not None else None,'states_treatment_higher':sum(x>0 for x in d),'states_tied':sum(x==0 for x in d),'states_control_higher':sum(x<0 for x in d),'states':observations,'raw_input_sha256':{str(p.relative_to(EXP)):sha(p) for p in paths},'limitations':['States were selected posthoc from M908 games, not an independent cohort.','The fixed depth-2 evaluator is not game-outcome ground truth.','State-level t interval describes this selected set only and does not replace M908 primary paired game inference.','No promotion or default change is authorized.']}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8'); print(json.dumps({k:v for k,v in report.items() if k not in ('states','raw_input_sha256','limitations')},indent=2))
if __name__=='__main__': main()
