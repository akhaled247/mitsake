"""M554 exact-position checks and 2x2 signaling equilibrium reproduction."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

# Published GCG turn sequence from Ballard & Chow's NWL2023 position.
TRANSCRIPT=[
 ('H4','CABER',24),('4F','bA.TERIA',68),('K2','AM.IT',14),('6K','.E',2),
 ('L6','.PIGEOUS',74),('3K','.O',6),('M8','TO',9),('6G','A.',4),
 ('7A','OVERFIN.',69),('8K','D..',4),('D6','B.ONcHIA',76),('J6','AX',16),
 ('11A','RIC.WEED',84),('C11','.ON',16),('3K','..D',18),('M8','..R',5),
 ('10I','INT..',7),('3F','AT',7),('F7','.VY',9),('H11','.IT',5),
 ('5H','.E',4),('J9','I.',2),('3K','...E',7),('C11','...E',6),
 ('G2','E..',3),('A1','GROGSH.P',203),('1D','UNUSUAL',78),
]

def apply_to_board(board, play, lex):
    for p in play.placements:
        board.place(p.row,p.col,Tile(p.letter,p.is_blank))

def solve_zero_sum_2x2(a):
    a00,a01=a[0];a10,a11=a[1]
    d=a00-a10-a01+a11
    if abs(d)<1e-15: raise ValueError('degenerate matrix')
    row0=(a11-a10)/d
    col0=(a11-a01)/d
    if not (0.0<=row0<=1.0 and 0.0<=col0<=1.0):
        raise ValueError('matrix has no fully mixed interior equilibrium')
    value=row0*a00+(1-row0)*a10
    row_payoffs=[row0*a00+(1-row0)*a10,row0*a01+(1-row0)*a11]
    col_payoffs=[col0*a00+(1-col0)*a01,col0*a10+(1-col0)*a11]
    row_floor=min(row_payoffs)
    col_ceiling=max(col_payoffs)
    pure_row=max(min(row) for row in a)
    return {'row0_probability':row0,'column0_probability':col0,'value':value,
            'row_guarantee':row_floor,'column_cap':col_ceiling,
            'equilibrium_gap':col_ceiling-row_floor,'pure_row_maximin':pure_row,
            'pure_row_exploitability':value-pure_row}

def main():
    lex=get_cached_lexicon(str(default_lexicon_path())); board=Board(); scores=[]
    for pos,word,expected in TRANSCRIPT:
        move=parse_macondo_play_line(board,f'{pos} {word}',lex)
        if move.score!=expected: raise AssertionError((pos,word,move.score,expected))
        scores.append(move.score); apply_to_board(board,move,lex)
    if board.tile_count()!=84: raise AssertionError(('board_tile_count',board.tile_count()))
    move_checks=[]
    for rootpos,zsquare in [('8K','N8'),('H11','H14')]:
        root=parse_macondo_play_line(board,f'{rootpos} .ITZ',lex)
        if root.score!=14: raise AssertionError((rootpos,'score',root.score))
        if len(root.placements)!=1: raise AssertionError((rootpos,'placed',len(root.placements)))
        rp=root.placements[0]
        if (rp.row,rp.col)!=(int(zsquare[1:])-1,ord(zsquare[0])-ord('A')):
            raise AssertionError((rootpos,'Z_square',(rp.row,rp.col),zsquare))
        after_root=board.copy();apply_to_board(after_root,root,lex)
        replies=generate_plays(after_root,[Tile(c) for c in 'FJLLLQW'],lex)
        reply_checks=[]
        for response,expected_score in [('N2',32),('14B',35)]:
            reply=parse_macondo_play_line(after_root,f'{response} JELL',lex)
            if reply.score!=expected_score: raise AssertionError((rootpos,response,reply.score,expected_score))
            if not any(reply.placement_key()==m.placement_key() for m in replies):
                raise AssertionError((rootpos,response,'not in legal generator'))
            after_reply=after_root.copy();apply_to_board(after_reply,reply,lex)
            continuations=[]
            for pos,word in [('15C','DONKEYS'),('O3','MONKEYS')]:
                try:
                    follow=parse_macondo_play_line(after_reply,f'{pos} {word}',lex)
                    continuations.append({'move':f'{pos} {word}','score':follow.score,'legal_geometry':True})
                except Exception as exc:
                    continuations.append({'move':f'{pos} {word}','score':None,'legal_geometry':False,'reason':str(exc)})
            reply_checks.append({'response':response,'score':reply.score,'continuations':continuations})
        move_checks.append({'root':rootpos,'score':root.score,'z_square':zsquare,'responses':reply_checks})
    matrix=[[0.0,-1.0],[-1.0,1.0]]
    eq=solve_zero_sum_2x2(matrix)
    if abs(eq['row0_probability']-2/3)>1e-12 or abs(eq['column0_probability']-2/3)>1e-12:
        raise AssertionError(eq)
    if abs(eq['value']+1/3)>1e-12 or eq['equilibrium_gap']>1e-9 or abs(eq['pure_row_maximin']+1)>1e-12:
        raise AssertionError(eq)
    result={'experiment_id':'M-554','status':'PASS_SOURCE_POSITION_AND_EQUILIBRIUM_REPRODUCTION',
            'lexicon':'NWL23','transcript_plays':len(TRANSCRIPT),'board_tiles':board.tile_count(),
            'transcript_score_checks':len(scores),'ditz_checks':move_checks,
            'payoff_matrix':matrix,'equilibrium':eq,
            'scope':'published constructed position; spread ignored; no strength evidence'}
    out='..\\ai-vault-scrabble\\AI_Vault\\experiments\\M-554_signaling_mix_reproduction.json'
    path=Path(__file__).resolve().parents[2]/'ai-vault-scrabble'/'AI_Vault'/'experiments'/'M-554_signaling_mix_reproduction.json'
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
