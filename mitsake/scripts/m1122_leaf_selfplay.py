"""Generate fresh M1122 post-refill rack value rows with native top-k play."""
from __future__ import annotations
import argparse, hashlib, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_topk_static_equity

LEX = None
def init_worker(path):
    global LEX
    LEX = Lexicon(Path(path).read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)

def run_game(arg):
    seed, split, style = arg
    rng = random.Random(seed ^ 0x4D31313231)
    game = Game.new(LEX, seed=seed)
    rows = []
    ply = 0
    while not game.over and ply < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            k = (2, 4, 8)[style]
            pool = ranked[:min(k, len(ranked))]
            # Each game has a fixed policy family; stochastic rank choice adds
            # within-family diversity while keeping generation reproducible.
            if style == 0:
                move = pool[0][1]
            else:
                move = rng.choices([m for _, m in pool],
                                   weights=[1.0 / (i + 1) ** (0.65 + .25 * style)
                                            for i in range(len(pool))], k=1)[0]
        elif exchanges:
            move = exchanges[rng.randrange(len(exchanges))]
        else:
            move = pass_move()
        actor = view.player
        leave = [t.token() for t in view.rack]
        if move.kind == "play":
            for p in move.placements:
                token = "?" if p.is_blank else p.letter.upper()
                for i, tile in enumerate(leave):
                    if tile.upper() == token:
                        leave.pop(i); break
        elif move.kind == "exchange":
            for letter in move.exchange:
                for i, tile in enumerate(leave):
                    if tile.upper() == letter:
                        leave.pop(i); break
        game.apply(move)
        board = "".join("." if t is None else t.token() for row in game.board.grid for t in row)
        if not game.over:
            rack_after = [t.token() for t in game.racks[actor]]
            rows.append({"game_seed": seed, "ply": ply, "actor": actor,
                         "board": board, "leave": leave, "rack": rack_after,
                         "scores": list(game.scores), "bag": len(game.bag),
                         "kind": move.kind, "move_score": int(getattr(move, "score", 0)),
                         "split": split})
        ply += 1
    if not game.over:
        raise RuntimeError(f"game {seed} exceeded ply cap")
    for r in rows:
        margin_now = r["scores"][r["actor"]] - r["scores"][1-r["actor"]]
        terminal = game.scores[r["actor"]] - game.scores[1-r["actor"]]
        r["residual"] = terminal - margin_now
        r["wdl"] = 1 if terminal > 0 else (0 if terminal == 0 else -1)
    return {"seed": seed, "split": split, "style": style, "scores": game.scores,
            "plies": ply, "rows": rows}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--start-seed", type=int, required=True)
    p.add_argument("--games", type=int, required=True)
    p.add_argument("--split", choices=("train", "validation", "heldout"), required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--lexicon", type=Path, default=default_lexicon_path())
    a=p.parse_args()
    if a.games < 1: raise SystemExit("games must be positive")
    lex_sha=hashlib.sha256(a.lexicon.read_bytes()).hexdigest()
    args=[(s,a.split,(s-a.start_seed)%3) for s in range(a.start_seed,a.start_seed+a.games)]
    with a.output.open("x",encoding="utf-8",newline="\n") as out, ProcessPoolExecutor(
        max_workers=a.workers,initializer=init_worker,initargs=(str(a.lexicon),)) as pool:
        out.write(json.dumps({"header":{"experiment":"M1122","seed_start":a.start_seed,
            "games":a.games,"split":a.split,"lexicon_sha256":lex_sha,
            "policies":"native top-2 greedy; stochastic native top-4; stochastic native top-8",
            "features":"post-action actor rack after refill; terminal afterstates excluded",
            "target":"actor-relative terminal margin residual and terminal W/D/L"}})+"\n")
        out.flush(); os.fsync(out.fileno())
        for i,g in enumerate(pool.map(run_game,args,chunksize=1),1):
            out.write(json.dumps(g,separators=(",",":"))+"\n"); out.flush(); os.fsync(out.fileno())
            if i%50==0: print(f"M1121 {a.split} {i}/{a.games}",flush=True)
if __name__=="__main__": main()
