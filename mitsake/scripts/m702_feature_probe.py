"""Seed-free M702 feature schema and finite-value preflight."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; ENGINE=ROOT/"mitsake"; EXP=ROOT/"ai-vault-scrabble/AI_Vault/experiments"
OUT=EXP/"M-702_feature_probe.json"
def main():
 sys.path.insert(0,str(ENGINE)); from scrabble_engine.game import Game
 from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
 from scrabble_engine.moves import generate_plays
 sys.path.insert(0,str(Path(__file__).resolve().parent)); from m702_contextual import _features
 if OUT.exists(): raise FileExistsError("M702 feature probe already exists")
 lex=get_cached_lexicon(default_lexicon_path()); game=Game.new(lex,seed=7029001); plays=generate_plays(game.board,game.racks[game.turn],lex)
 rows=[_features(game,m) for m in plays[:20]]; keys=sorted(rows[0]) if rows else []
 ok=bool(rows) and len(keys)==10 and all(set(row)==set(keys) and all(math.isfinite(v) for v in row.values()) for row in rows)
 payload={"experiment":"M702","status":"PASS" if ok else "FAIL","fixture_seed":7029001,"legal_play_count":len(plays),"feature_rows_checked":len(rows),"feature_names":keys,"data_seed_used":False}
 payload["result_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 OUT.write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n",encoding="utf-8"); print(json.dumps(payload,indent=2))
 if not ok: raise SystemExit("feature probe failed")
if __name__=="__main__":main()
