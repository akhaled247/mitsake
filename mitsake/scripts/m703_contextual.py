"""M703 fresh endgame cohort, exact labels, and contextual symbolic GP."""
from __future__ import annotations
import hashlib, json, math, random, statistics, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
DATA = EXP / "M-703_data"
DEV_SEEDS = list(range(7030201, 7030361))
HELDOUT_SEEDS = list(range(7031001, 7031161))
PROGRAMS = ("move_score", "score_diff_after_move", "leave_value", "leave_tile_points", "leave_count", "vowel_consonant_imbalance", "board_occupancy", "opened_triple_word_count", "opponent_rack_points", "equity", 1.0)
OPS = ("add", "sub", "mul", "div", "min", "max", "abs", "neg")
MAX_NODES, MAX_DEPTH, PROGRAM_BUDGET = 31, 6, 2048

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
def write_new(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists(): raise FileExistsError(f"refusing to overwrite {path}")
    path.write_text(json.dumps(payload, sort_keys=True, separators=(",", ":")), encoding="utf-8")
def verify_freeze() -> None:
    path = EXP / "M-703_implementation_freeze.json"
    freeze = json.loads(path.read_text(encoding="utf-8"))
    for relative, expected in freeze["source_sha256"].items():
        if digest((ROOT / relative).read_bytes()) != expected:
            raise RuntimeError(f"M703 frozen source changed: {relative}")
def context(rack_total: int) -> str:
    if rack_total in (2, 3, 4): return "small"
    if rack_total in (5, 6): return "large"
    raise ValueError(f"rack total outside M703 scope: {rack_total}")
def node_count(p) -> int:
    return 1 if not isinstance(p, list) else 1 + sum(node_count(x) for x in p[1:])
def tree_depth(p) -> int:
    return 1 if not isinstance(p, list) else 1 + max(tree_depth(x) for x in p[1:])
def bounded(p) -> bool: return node_count(p) <= MAX_NODES and tree_depth(p) <= MAX_DEPTH
def random_tree(rng: random.Random, depth: int = 0):
    if depth >= 3 or rng.random() < 0.36: return rng.choice(PROGRAMS)
    op = rng.choice(OPS); arity = 1 if op in ("abs", "neg") else 2
    return [op, *(random_tree(rng, depth + 1) for _ in range(arity))]
def evaluate(program, features: dict[str, float]) -> float:
    if isinstance(program, str): value = float(features[program])
    elif isinstance(program, (int, float)): value = float(program)
    elif program[0] in ("abs", "neg"):
        child = evaluate(program[1], features); value = abs(child) if program[0] == "abs" else -child
    else:
        a, b = evaluate(program[1], features), evaluate(program[2], features)
        op = program[0]
        if op == "add": value = a + b
        elif op == "sub": value = a - b
        elif op == "mul": value = a * b
        elif op == "div": value = a / b if abs(b) > 1e-9 else a
        elif op == "min": value = min(a, b)
        elif op == "max": value = max(a, b)
        else: raise ValueError(op)
    return max(-1e6, min(1e6, value)) if math.isfinite(value) else 0.0
def canonical(p) -> str: return json.dumps(p, separators=(",", ":"))
def rank_fraction(scores: list[float]) -> list[float]:
    """Map average tie ranks to [-1, 1], with larger scores ranked higher."""
    n=len(scores)
    if n<=1:return [0.0]*n
    order=sorted(range(n),key=lambda i:(scores[i],i)); ranks=[0.0]*n; start=0
    while start<n:
        end=start+1
        while end<n and scores[order[end]]==scores[order[start]]:end+=1
        mid=(start+1+end)/2.0
        for k in range(start,end):ranks[order[k]]=mid
        start=end
    return [2.0*(r-1.0)/(n-1.0)-1.0 for r in ranks]
def paths(p, prefix=()):
    out = [prefix]
    if isinstance(p, list):
        for i, child in enumerate(p[1:]): out.extend(paths(child, prefix + (i,)))
    return out
def get_at(p, path):
    for i in path: p = p[i + 1]
    return p
def replace_at(p, path, subtree):
    if not path: return subtree
    q = list(p); q[path[0] + 1] = replace_at(q[path[0] + 1], path[1:], subtree); return q
def mutate(p, rng):
    for _ in range(30):
        q = replace_at(p, rng.choice(paths(p)), random_tree(rng))
        if bounded(q): return q
    return random_tree(rng)
def crossover(a, b, rng):
    q = replace_at(a, rng.choice(paths(a)), get_at(b, rng.choice(paths(b))))
    return q if bounded(q) else mutate(a, rng)
def offspring(p, q, rng):
    u = rng.random()
    if u < .70: return mutate(p, rng)
    if u < .90: return crossover(p, q, rng)
    path = rng.choice(paths(p)); old = get_at(p, path)
    replacement = rng.choice(PROGRAMS) if isinstance(old, list) else random_tree(rng, 1)
    out = replace_at(p, path, replacement)
    return out if bounded(out) else mutate(p, rng)
def _regret(program, rows) -> float:
    return statistics.mean(
        row["best_value"] - max(row["actions"], key=lambda a: (evaluate(program, a["features"]), -a["id"]))["exact_value"]
        for row in rows
    )
def _features(game, move) -> dict[str, float]:
    from scrabble_engine.board import ORTHOGONAL, PREMIUMS, in_bounds
    from scrabble_engine.evaluate import equity, leave_value, remaining_letters
    from scrabble_engine.tiles import Tile
    player, opponent = game.turn, 1 - game.turn
    leave = remaining_letters(game.racks[player], move.placements) if move.kind == "play" else ["?" if t.is_blank else t.letter for t in game.racks[player]]
    lv = leave_value(leave, lexicon_name=game.lexicon.name)
    pts = sum(0 if x == "?" else Tile(x).value for x in leave)
    vowels = sum(x in "AEIOU" for x in leave if x != "?"); consonants = sum(x not in "AEIOU?" for x in leave)
    board = game.board.copy()
    if move.kind == "play":
        for p in move.placements: board.place(p.row, p.col, Tile(p.letter, p.is_blank))
    occupied = {(p.row,p.col) for p in move.placements} if move.kind == "play" else set()
    open_tw = {(p.row+dr,p.col+dc) for p in move.placements if move.kind == "play" for dr,dc in ORTHOGONAL
               if in_bounds(p.row+dr,p.col+dc) and (p.row+dr,p.col+dc) not in occupied
               and game.board.grid[p.row+dr][p.col+dc] is None and PREMIUMS[p.row+dr][p.col+dc] == "TW"}
    score = float(move.score) if move.kind == "play" else 0.0
    eq = equity(game.board, game.racks[player], move, lexicon_name=game.lexicon.name) if move.kind == "play" else 0.0
    diff = game.scores[player]-game.scores[opponent]+score
    return {"move_score":score/50.0,"score_diff_after_move":diff/100.0,"leave_value":lv/30.0,
            "leave_tile_points":pts/50.0,"leave_count":len(leave)/7.0,"vowel_consonant_imbalance":(vowels-consonants)/7.0,
            "board_occupancy":board.tile_count()/225.0,"opened_triple_word_count":len(open_tw)/4.0,
            "opponent_rack_points":sum(t.value for t in game.racks[opponent])/50.0,"equity":eq/100.0}

def collect() -> None:
    verify_freeze()
    from scrabble_engine.agents import _fallback_exchange
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
    from scrabble_engine.moves import generate_plays_best
    class Greedy:
        def choose(self, view):
            result=generate_plays_best(view.board,view.rack,view.lexicon)
            return result.best if result.best is not None else _fallback_exchange(view)
    if (DATA/"collection_manifest.json").exists(): raise FileExistsError("M703 collection already exists")
    lex=load_wordlist(default_lexicon_path()); started=time.monotonic(); records={"development":[],"heldout":[]}
    for split,seeds in (("development",DEV_SEEDS),("heldout",HELDOUT_SEEDS)):
        for seed in seeds:
            game=Game.new(lex,seed=seed); agents=(Greedy(),Greedy()); state=None
            while not game.over:
                if state is None and not game.bag and 2<=len(game.racks[0])+len(game.racks[1])<=6:
                    state=game.to_dict(); state["history"]=[]
                    state["rack_total"]=len(game.racks[0])+len(game.racks[1])
                    state["context"]=context(state["rack_total"])
                move=agents[game.turn].choose(game.public_view()); game.apply(move)
            if state is not None: records[split].append({"seed":seed,"state":state})
        if time.monotonic()-started>1200: raise TimeoutError("M703 collection exceeded 1,200 seconds")
    counts={s:{c:sum(r["state"]["context"]==c for r in rows) for c in ("small","large")} for s,rows in records.items()}
    for split in records:
        if len(records[split])<50 or any(counts[split][c] < 20 for c in counts[split]):
            raise RuntimeError(f"M703 cohort floor failed before write: {split}, total={len(records[split])}, contexts={counts[split]}")
    for split,rows in records.items(): write_new(DATA/f"{split}_positions.json",rows)
    manifest={"experiment":"M703","seeds":{"development":[DEV_SEEDS[0],DEV_SEEDS[-1]],"heldout":[HELDOUT_SEEDS[0],HELDOUT_SEEDS[-1]]},
      "positions":{s:len(v) for s,v in records.items()},"context_counts":counts,"lexicon_sha256":digest(Path(default_lexicon_path()).read_bytes()),
      "position_hashes":{s:digest((DATA/f"{s}_positions.json").read_bytes()) for s in records},"elapsed_seconds":time.monotonic()-started,
      "opponent_rack_reconstructible_because_bag_empty":True,"hidden_bag_order_serialized":False}
    write_new(DATA/"collection_manifest.json",manifest); print(json.dumps(manifest,indent=2))

def label(split: str) -> None:
    verify_freeze()
    from scrabble_engine.endgame import _clone_for_search, _legal_actions, _utility, solve_exact
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
    from scrabble_engine.moves import pass_move, notation
    from scrabble_engine.native_bridge import native_list_plays, native_solve_exact
    if split not in ("development","heldout"): raise ValueError(split)
    if split=="heldout":
        freeze_path=DATA/"program_freeze.json"
        if not freeze_path.exists(): raise RuntimeError("heldout labels sealed until model freeze")
        program_freeze=json.loads(freeze_path.read_text()); recorded=program_freeze.pop("program_freeze_sha256",None)
        if recorded != digest(json.dumps(program_freeze,sort_keys=True,separators=(",",":")).encode()):
            raise RuntimeError("M703 selected-program freeze hash mismatch")
    source=DATA/f"{split}_positions.json"; manifest=json.loads((DATA/"collection_manifest.json").read_text())
    if digest(source.read_bytes()) != manifest["position_hashes"][split]: raise RuntimeError("position hash mismatch")
    lex=load_wordlist(default_lexicon_path()); positions=json.loads(source.read_text()); out=[]; checks=[]; started=time.monotonic()
    for row in positions:
        game=Game.from_dict(row["state"],lex); game.assert_tile_invariant()
        if game.bag or len(game.racks[0])+len(game.racks[1])>6: raise ValueError("state outside exact-label scope")
        actions=native_list_plays(game.board,game.racks[game.turn],game.lexicon); actions.append(pass_move()); values=[]
        for move in actions:
            child=_clone_for_search(game); child.apply(move)
            if child.over: value=_utility(child,game.turn)
            else: value=native_solve_exact(child,root_player=game.turn,max_rack_tiles=6).score_diff
            values.append(value)
        best=max(values); out.append({"seed":row["seed"],"rack_total":row["state"]["rack_total"],"context":row["state"]["context"],
          "best_value":best,"actions":[{"id":i,"notation":notation(game.board,a),"features":_features(game,a),"exact_value":v} for i,(a,v) in enumerate(zip(actions,values))]})
        if split=="development" and len(checks)<10: checks.append((row["seed"],game,actions,values))
        if time.monotonic()-started>1800: raise TimeoutError("M703 exact labeling exceeded 1800 seconds")
    if split=="development":
        for seed,game,actions,values in checks:
            py_actions=_legal_actions(game); py_keys={(m.kind,m.placements) for m in py_actions}; native_keys={(m.kind,m.placements) for m in actions}
            if py_keys!=native_keys: raise AssertionError(f"native/Python action mismatch at {seed}")
            ref=solve_exact(game,root_player=game.turn,tile_threshold=6)
            if ref.score_diff!=max(values): raise AssertionError(f"independent oracle mismatch at {seed}")
    write_new(DATA/f"{split}_labels.json",out)
    print(json.dumps({"split":split,"positions":len(out),"sha256":digest((DATA/f"{split}_labels.json").read_bytes()),"independent_oracle_checks":len(checks),"elapsed_seconds":time.monotonic()-started},indent=2))

def evolve() -> None:
    verify_freeze()
    path=DATA/"development_labels.json"; rows=json.loads(path.read_text()); started=time.monotonic()
    if len(rows)<25: raise RuntimeError("development label minimum absent")
    groups={"global":rows,"small":[r for r in rows if r["context"]=="small"],"large":[r for r in rows if r["context"]=="large"]}
    if any(len(groups[c])<8 for c in ("small","large")): raise RuntimeError("development context floor absent")
    def train(train_rows,seed):
        rng=random.Random(seed); seen={}; best=None
        initial_rng=random.Random(7035000); population=[random_tree(initial_rng) for _ in range(64)]
        for p in population:
            k=canonical(p)
            if k not in seen: seen[k]=_regret(p,train_rows)
        while len(seen)<PROGRAM_BUDGET:
            ranked=sorted(seen,key=lambda k:(seen[k],node_count(json.loads(k)),k))
            parent=json.loads(rng.choice(ranked[:max(8,len(ranked)//4)]))
            second=json.loads(rng.choice(ranked[:max(8,len(ranked)//4)]))
            child=offspring(parent,second,rng); key=canonical(child)
            if key not in seen: seen[key]=_regret(child,train_rows)
            if time.monotonic()-started>2400: raise TimeoutError("M703 evolution exceeded 2400 seconds")
        best_key=min(seen,key=lambda k:(seen[k],node_count(json.loads(k)),k))
        return {"program":json.loads(best_key),"development_regret":seen[best_key],"unique_programs":len(seen),"program_sha256":digest(best_key.encode())}
    global_model=train(groups["global"],7035001); small=train(groups["small"],7035002); large=train(groups["large"],7035003)
    global_actions=PROGRAM_BUDGET*sum(len(r["actions"]) for r in rows)
    contextual_actions=sum(PROGRAM_BUDGET*sum(len(r["actions"]) for r in groups[c]) for c in ("small","large"))
    if global_actions != contextual_actions: raise AssertionError("contextual/global program-action budgets differ")
    payload={"experiment":"M703","global":global_model,"experts":{"small":small,"large":large},
      "development_labels_sha256":digest(path.read_bytes()),"context_rule":"combined remaining rack tiles 2-4 small, 5-6 large",
      "candidate_program_budget_per_model":PROGRAM_BUDGET,"global_action_evaluations":global_actions,
      "contextual_action_evaluations":contextual_actions,
      "feature_grammar":list(PROGRAMS),"elapsed_seconds":time.monotonic()-started}
    payload["program_freeze_sha256"]=digest(json.dumps(payload,sort_keys=True,separators=(",",":")).encode())
    write_new(DATA/"program_freeze.json",payload); print(json.dumps(payload,indent=2))

def score() -> None:
    verify_freeze()
    freeze=json.loads((DATA/"program_freeze.json").read_text()); labels=DATA/"heldout_labels.json"
    rows=json.loads(labels.read_text()); rng=random.Random(7035001); diffs=[]; hard_diffs=[]; global_regrets=[]; hard_regrets=[]; pooled_regrets=[]; ctx={"small":[],"large":[]}; static=[]
    for row in rows:
        g=freeze["global"]["program"]; expert=freeze["experts"][row["context"]]["program"]
        actions=row["actions"]
        gs=[evaluate(g,a["features"]) for a in actions]; es=[evaluate(expert,a["features"]) for a in actions]
        gr=rank_fraction(gs); er=rank_fraction(es)
        chosen_g=max(range(len(actions)),key=lambda i:(gs[i],-actions[i]["id"]))
        chosen_h=max(range(len(actions)),key=lambda i:(es[i],-actions[i]["id"]))
        chosen_p=max(range(len(actions)),key=lambda i:(gr[i]+0.25*er[i],-actions[i]["id"]))
        rg=row["best_value"]-actions[chosen_g]["exact_value"]
        rh=row["best_value"]-actions[chosen_h]["exact_value"]
        rp=row["best_value"]-actions[chosen_p]["exact_value"]
        global_regrets.append(rg); hard_regrets.append(rh); pooled_regrets.append(rp)
        diffs.append(rg-rp); hard_diffs.append(rg-rh); ctx[row["context"]].append(rg-rp)
        best_static=max(row["actions"],key=lambda a:(a["features"]["equity"],-a["id"]))
        static.append(row["best_value"]-best_static["exact_value"])
    boots=[]
    for _ in range(10000): boots.append(statistics.mean(diffs[rng.randrange(len(diffs))] for _ in diffs))
    boots.sort(); ci=[boots[249],boots[9749]]
    result={"experiment":"M703","heldout_labels_sha256":digest(labels.read_bytes()),"program_freeze_sha256":freeze["program_freeze_sha256"],
      "heldout_games":len(rows),"global_mean_regret":statistics.mean(global_regrets),
      "hard_context_mean_regret":statistics.mean(hard_regrets),"pooled_mean_regret":statistics.mean(pooled_regrets),
      "global_minus_pooled_regret_mean":statistics.mean(diffs),"pooled_bootstrap_ci95":ci,
      "global_minus_hard_context_regret_mean":statistics.mean(hard_diffs),
      "context_deltas_global_minus_pooled":{"small":statistics.mean(ctx["small"]),"large":statistics.mean(ctx["large"])},"static_equity_mean_regret":statistics.mean(static),
      "advancement_numeric_gate":statistics.mean(diffs)>=0.25 and ci[0]>0 and all(statistics.mean(ctx[c])>=-1.0 for c in ctx)}
    write_new(DATA/"heldout_results.json",result); print(json.dumps(result,indent=2))

def main():
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument("command",choices=("collect","label-development","evolve","label-heldout","score")); args=parser.parse_args()
    if args.command=="collect": collect()
    elif args.command.startswith("label-"): label(args.command.removeprefix("label-"))
    elif args.command=="evolve": evolve()
    else: score()
if __name__=="__main__":
    sys.path.insert(0,str(ENGINE)); main()
