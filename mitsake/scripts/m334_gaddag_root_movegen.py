"""Exact paired root move-list parity and latency screen for the wide GADDAG (M-334)."""
from __future__ import annotations
import argparse,ctypes,json,math,statistics,sys,time
from collections import Counter
from ctypes import wintypes
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

class ProcessMemoryCounters(ctypes.Structure):
    _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD),
      ('PeakWorkingSetSize',ctypes.c_size_t),('WorkingSetSize',ctypes.c_size_t),
      ('QuotaPeakPagedPoolUsage',ctypes.c_size_t),('QuotaPagedPoolUsage',ctypes.c_size_t),
      ('QuotaPeakNonPagedPoolUsage',ctypes.c_size_t),('QuotaNonPagedPoolUsage',ctypes.c_size_t),
      ('PagefileUsage',ctypes.c_size_t),('PeakPagefileUsage',ctypes.c_size_t),('PrivateUsage',ctypes.c_size_t)]
def _memory():
    counters=ProcessMemoryCounters(); counters.cb=ctypes.sizeof(counters)
    psapi=ctypes.WinDLL('Psapi.dll'); kernel=ctypes.WinDLL('Kernel32.dll')
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(ProcessMemoryCounters),wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype=wintypes.BOOL
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(counters),counters.cb):raise ctypes.WinError()
    return {'working_set_bytes':counters.WorkingSetSize,'peak_working_set_bytes':counters.PeakWorkingSetSize,
            'private_bytes':counters.PrivateUsage,'peak_private_bytes':counters.PeakPagefileUsage}
def _action_key(move):
    placements=tuple(sorted((p.row,p.col,p.letter,p.is_blank) for p in move.placements))
    return placements,move.score,move.main_word,tuple(move.words),move.direction,move.row,move.col

def _p90(xs):
    ys=sorted(xs);return ys[min(len(ys)-1,int(.9*len(ys)))] if ys else None

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--turn-jsonl',type=Path,required=True)
    ap.add_argument('--output-json',type=Path,required=True)
    ap.add_argument('--lexicon',default=str(default_lexicon_path()))
    args=ap.parse_args();lex=get_cached_lexicon(args.lexicon)
    selected=[]; seen=set()
    for item in _eligible(args.turn_jsonl):
        seed,game,reply,prev,current=item
        if game not in seen:seen.add(game);selected.append((seed,game,reply,current))
    build_started=time.perf_counter();native_bridge._ensure_trie(lex);trie_seconds=time.perf_counter()-build_started
    build_started=time.perf_counter();native_bridge._ensure_gaddag(lex);gaddag_seconds=time.perf_counter()-build_started
    memory_after_build=_memory()
    rows=[];errors=[]
    for index,(seed,game,reply,current) in enumerate(selected):
        key=f'{seed}:{game}:{reply["turn_index"]}'
        try:
            view=_view(current,lex)
            baseline=native_bridge.native_list_plays
            treatment=native_bridge.native_list_plays_gaddag
            # Warm both code paths, reversing order to counter systematic cache/order effects.
            order=(baseline,treatment) if index%2==0 else (treatment,baseline)
            for fn in order:fn(view.board,view.rack,lex)
            times={'trie':[],'gaddag':[]}; parity=True; action_count=None
            for rep in range(3):
                fns=(('trie',baseline),('gaddag',treatment))
                if (index+rep)%2:fns=fns[::-1]
                observed={}
                for name,fn in fns:
                    started=time.perf_counter();moves=fn(view.board,view.rack,lex);elapsed=(time.perf_counter()-started)*1000
                    keys=sorted(_action_key(move) for move in moves)
                    observed[name]=keys;times[name].append(elapsed)
                    if action_count is None:action_count=len(keys)
                    elif action_count!=len(keys):parity=False
                parity=parity and observed['trie']==observed['gaddag']
            bt=statistics.median(times['trie']);gt=statistics.median(times['gaddag'])
            rows.append({'key':key,'seed':seed,'game_index':game,'reply_turn_index':int(reply['turn_index']),
                'action_count':action_count,'exact_action_parity':parity,
                'trie_times_ms':times['trie'],'gaddag_times_ms':times['gaddag'],
                'trie_median_ms':bt,'gaddag_median_ms':gt,'paired_speedup_fraction':(bt-gt)/bt if bt else None})
            print(f'position {index+1}/{len(selected)} {key} actions={action_count} parity={parity} '
                  f'trie={bt:.2f}ms gaddag={gt:.2f}ms',flush=True)
        except Exception as exc:errors.append({'key':key,'error':f'{type(exc).__name__}: {exc}'})
    bt=[r['trie_median_ms'] for r in rows];gt=[r['gaddag_median_ms'] for r in rows]
    speed=[r['paired_speedup_fraction'] for r in rows if r['paired_speedup_fraction'] is not None]
    complete=len(selected)==20 and len(rows)==20 and not errors
    parity=complete and all(r['exact_action_parity'] for r in rows)
    result={'schema_version':1,'experiment_id':'M-334','purpose':'wide-GADDAG root movegen exact parity/latency diagnostic; no strength claim',
      'trace_path':str(args.turn_jsonl),'selected_positions':len(selected),'completed_positions':len(rows),'errors':errors,
      'trie_build_seconds':trie_seconds,'gaddag_build_seconds':gaddag_seconds,'process_memory_after_index_build':memory_after_build,
      'trie_p50_ms':statistics.median(bt) if bt else None,'trie_p90_ms':_p90(bt),'trie_max_ms':max(bt) if bt else None,
      'gaddag_p50_ms':statistics.median(gt) if gt else None,'gaddag_p90_ms':_p90(gt),'gaddag_max_ms':max(gt) if gt else None,
      'paired_median_speedup_fraction':statistics.median(speed) if speed else None,
      'exact_action_parity_all_20':parity,
      'screen_passed':bool(complete and parity and statistics.median(speed)>=.20 and _p90(gt)<=_p90(bt)),
      'states':rows}
    args.output_json.parent.mkdir(parents=True,exist_ok=True);args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='states'},indent=2))
    return 0 if result['screen_passed'] else 1
if __name__=='__main__':raise SystemExit(main())
