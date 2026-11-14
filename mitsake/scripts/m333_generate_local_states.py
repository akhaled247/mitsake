"""Create model-matched local Scrabble transitions with captured public views for M-333."""
from __future__ import annotations
import json, math, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import GreedyAgent
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import make_bag

class SoftmaxAgent:
    def __init__(self,seed:int): self.rng=random.Random(seed)
    def choose(self,view):
        plays=generate_plays(view.board,view.rack,view.lexicon)
        if not plays: return GreedyAgent().choose(view)
        values=[equity(view.board,view.rack,m,lexicon_name=view.lexicon.name) for m in plays]
        maximum=max(values); weights=[math.exp((v-maximum)/3.0) for v in values]
        draw=self.rng.random()*sum(weights)
        for move,weight in zip(plays,weights):
            draw-=weight
            if draw<=0: return move
        return plays[-1]

def main():
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-jsonl',type=Path,required=True)
    ap.add_argument('--games',type=int,default=20)
    ap.add_argument('--first-seed',type=int,default=333000)
    args=ap.parse_args(); lex=get_cached_lexicon(default_lexicon_path())
    args.output_jsonl.parent.mkdir(parents=True,exist_ok=True)
    with args.output_jsonl.open('w',encoding='utf-8') as out:
        for i in range(args.games):
            seed=args.first_seed+i; game=Game.new(lex,seed=seed)
            agents={0:SoftmaxAgent(seed+1_000_000),1:SoftmaxAgent(seed+2_000_000)}
            def observe(row):
                row.update({'schema_version':1,'experiment_id':'M-333-local-softmax-worlds',
                            'seed':seed,'game_index':i,
                            'agent_id':'search' if row['player']==0 else 'macondo-simming'})
                out.write(json.dumps(row,separators=(',',':'))+'\n')
            play_match(game,lambda player:agents[player],max_turns=50,
                       turn_observer=observe,rack_capture_player=0)
            out.flush()
            print(f'generated game {i+1}/{args.games} seed={seed} plies={len(game.history)}',flush=True)
if __name__=='__main__': main()
