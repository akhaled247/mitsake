"""M1392: test outcome-blind stratification of paired terminal MP estimates."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1392_stratified_terminal_estimator_preregistration.md"
FREEZE = EXP / "M1392_source_freeze.json"
LOCK = EXP / "M1392_actions_locked.json"
PROGRESS = EXP / "M1392_terminal_progress.jsonl"
RESULT = EXP / "M1392_results.json"
ROOT_SEED_START, ROOT_SEEDS, NROOTS = 139200001, 40, 12
WORLD_SEED_START, NWORLDS = 139210000, 16
REPEAT_SEED_START, REPEATS, SAMPLE_N = 139220000, 8, 4
BOOTSTRAP_SEED = 139230001
PROOF_NOT_USED = None
LEX = None


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def move_hash(move) -> str:
    return sha_bytes(repr(move.placement_key()).encode())


def token_tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def static_pick(game: Game):
    view = game.public_view()
    ranked = native_topk_static_equity(view.board, view.rack, view.lexicon, k=1)
    if ranked:
        return ranked[0][1]
    exchanges = generate_exchanges(view.rack, view.bag_count)
    return exchanges[0] if exchanges else pass_move()


def finish(game: Game) -> list[int]:
    ply = len(game.history)
    while not game.over and ply < 180:
        game.apply(static_pick(game))
        ply += 1
    if not game.over:
        raise RuntimeError("M1392 terminal continuation exceeded 180 plies")
    return [int(x) for x in game.scores]


def make_world(view, seed: int) -> Game:
    pool = [tile for tile, count in view.unseen.items() for _ in range(int(count))]
    random.Random(seed).shuffle(pool)
    cut = int(view.opponent_rack_size)
    game = Game(view.lexicon, seed=seed, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.racks[view.player] = list(view.rack)
    game.racks[1 - view.player] = [token_tile(t) for t in pool[:cut]]
    game.bag = [token_tile(t) for t in pool[cut:]]
    game.scores = list(view.scores)
    game.turn = int(view.player)
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.assert_tile_invariant()
    return game


def proxy_margin(view, root_move, seed: int) -> int:
    game = make_world(view, seed)
    actor = int(view.player)
    game.apply(root_move)
    for _ in range(2):
        if game.over:
            break
        game.apply(static_pick(game))
    return int(game.scores[actor] - game.scores[1 - actor])


def static_margin(view, root_move, seed: int) -> tuple[int, float]:
    started = time.perf_counter()
    game = make_world(view, seed)
    actor = int(view.player)
    game.apply(root_move)
    scores = finish(game)
    return int(scores[actor] - scores[1 - actor]), time.perf_counter() - started


def first_root(seed: int):
    rng = random.Random(seed ^ 0x4D31313231)
    game = Game.new(LEX, seed=seed)
    style = (seed - ROOT_SEED_START) % 3
    while not game.over and len(game.history) < 180:
        view = game.public_view()
        if 1 <= view.bag_count <= 8:
            ranked = native_topk_static_equity(view.board, view.rack, LEX, k=1)
            static_move = ranked[0][1] if ranked else None
            agent = SearchAgent(seed=seed ^ 0x4D31333932, candidates=6, trials=4,
                                rollout_depth=1, rollout_depth_ms_cap=2000.0)
            started = time.perf_counter()
            search_move = agent.choose(view)
            decision_ms = (time.perf_counter() - started) * 1000.0
            if static_move is not None and move_hash(static_move) != move_hash(search_move):
                for move in (static_move, search_move):
                    check = Game.from_dict(game.to_dict(), LEX)
                    check.apply(move)
                return {"seed": seed, "style": style, "view": view,
                        "static_move": static_move, "search_move": search_move,
                        "decision_ms": decision_ms}
            # One outcome-blind root attempt per seed; an agreement excludes this seed.
            return None
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            k = (2, 4, 8)[style]
            pool = ranked[:min(k, len(ranked))]
            move = pool[0][1] if style == 0 else rng.choices(
                [m for _, m in pool],
                weights=[1.0 / (i + 1) ** (0.65 + 0.25 * style)
                         for i in range(len(pool))], k=1)[0]
        elif exchanges:
            move = exchanges[rng.randrange(len(exchanges))]
        else:
            move = pass_move()
        game.apply(move)
    return None


def root_identity(root: dict) -> str:
    view = root["view"]
    payload = {"seed": int(root["seed"]), "view": serialize_view(view),
               "static": move_hash(root["static_move"]), "search": move_hash(root["search_move"])}
    return sha_bytes(json.dumps(payload, sort_keys=True).encode())


def lock_roots():
    if FREEZE.exists() or LOCK.exists() or PROGRESS.exists() or RESULT.exists():
        raise FileExistsError("M1392 artifacts already exist")
    roots = []
    for seed in range(ROOT_SEED_START, ROOT_SEED_START + ROOT_SEEDS):
        root = first_root(seed)
        if root is not None:
            roots.append(root)
    roots.sort(key=lambda r: hashlib.sha256(f"M1392|root|{r['seed']}".encode()).hexdigest())
    roots = roots[:NROOTS]
    if len(roots) != NROOTS:
        raise RuntimeError(f"M1392 action disagreement quota failed: {len(roots)}/{NROOTS}")
    locked = []
    for i, root in enumerate(roots):
        locked.append({"index": i, "seed": root["seed"], "style": root["style"],
            "root_hash": root_identity(root), "static_action_hash": move_hash(root["static_move"]),
            "search_action_hash": move_hash(root["search_move"]),
            "search_decision_ms": root["decision_ms"]})
    LOCK.write_text(json.dumps({"experiment": "M1392", "stage": "actions_locked",
        "roots": locked, "world_seed_start": WORLD_SEED_START,
        "worlds_per_root": NWORLDS, "sample_n": SAMPLE_N, "repeats": REPEATS}, indent=2) + "\n", encoding="utf-8")
    import scrabble_native
    paths = [PREREG, Path(__file__), ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
        ROOT / "mitsake/scripts/m1378_depth1_marginal_terminal.py",
        ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
        ROOT / "mitsake/scrabble_engine/tiles.py",
        ROOT / "mitsake/scrabble_native/src/endgame.rs", ROOT / "mitsake/scrabble_native/src/lib.rs",
        default_lexicon_path(), Path(scrabble_native.__file__)]
    FREEZE.write_text(json.dumps({"experiment": "M1392", "files": {
        str(p.relative_to(ROOT)): sha_file(p) for p in paths}, "actions_sha256": sha_file(LOCK)}, indent=2)
        + "\n", encoding="utf-8")
    print(json.dumps({"stage": "actions_locked", "roots": len(locked),
                      "root_seeds": [r["seed"] for r in locked]}, indent=2))


def generate_roots(locked):
    by_seed = {int(r["seed"]): r for r in locked["roots"]}
    out = {}
    for seed, expected in by_seed.items():
        root = first_root(seed)
        if root is None or root_identity(root) != expected["root_hash"]:
            raise RuntimeError(f"M1392 locked root/action replay mismatch: {seed}")
        out[seed] = root
    return out


def sign(value: int) -> int:
    return 1 if value > 0 else (0 if value == 0 else -1)


def points(value: int) -> float:
    return 1.0 if value > 0 else (0.5 if value == 0 else 0.0)


def alloc_strata(indices: dict[str, list[int]]) -> dict[str, int]:
    active = [k for k in ("same_result", "potential_crossing") if indices[k]]
    allocation = {k: 0 for k in indices}
    if len(active) == 1:
        allocation[active[0]] = SAMPLE_N
        return allocation
    for k in active:
        allocation[k] = min(2, len(indices[k]))
    remaining = SAMPLE_N - sum(allocation.values())
    while remaining:
        options = [k for k in active if allocation[k] < len(indices[k])]
        if not options:
            break
        k = max(options, key=lambda x: (len(indices[x]) - allocation[x], x))
        allocation[k] += 1
        remaining -= 1
    return allocation


def estimate_uniform(values: np.ndarray, sample: np.ndarray) -> tuple[float, float]:
    n, N = len(sample), len(values)
    var = float(np.var(sample, ddof=1)) if n > 1 else 0.0
    return float(np.mean(sample)), max(0.0, (1.0 - n / N) * var / n)


def estimate_stratified(values: np.ndarray, labels: list[str], sample_rng: random.Random) -> tuple[float, float]:
    groups = {k: [i for i, label in enumerate(labels) if label == k]
              for k in ("same_result", "potential_crossing")}
    allocation = alloc_strata(groups)
    total_n = len(values)
    estimate, variance = 0.0, 0.0
    for k, pool in groups.items():
        if not pool:
            continue
        n_h = min(allocation[k], len(pool))
        selected = sample_rng.sample(pool, n_h)
        sample = values[selected]
        weight = len(pool) / total_n
        estimate += weight * float(np.mean(sample))
        s2 = float(np.var(sample, ddof=1)) if n_h > 1 else 0.0
        variance += weight * weight * (1.0 - n_h / len(pool)) * s2 / n_h
    return estimate, max(0.0, variance)


def evaluate_root(root: dict, root_index: int) -> dict:
    view, fixed = root["view"], (root["static_move"], root["search_move"])
    deltas, labels, proxy_ms, expensive_ms = [], [], 0.0, 0.0
    for wi in range(NWORLDS):
        world_seed = WORLD_SEED_START + root_index * NWORLDS + wi
        p0 = time.perf_counter()
        margins = [proxy_margin(view, move, world_seed) for move in fixed]
        proxy_ms += (time.perf_counter() - p0) * 1000.0
        crossing = sign(margins[0]) != sign(margins[1]) or min(abs(margins[0]), abs(margins[1])) <= 20
        labels.append("potential_crossing" if crossing else "same_result")
        p0 = time.perf_counter()
        full = [static_margin(view, move, world_seed)[0] for move in fixed]
        expensive_ms += (time.perf_counter() - p0) * 1000.0
        deltas.append(points(full[1]) - points(full[0]))
    values = np.asarray(deltas, dtype=np.float64)
    reference = float(np.mean(values))
    uniform_estimates, strat_estimates = [], []
    uniform_cover, strat_cover, uniform_sign, strat_sign = [], [], [], []
    for rep in range(REPEATS):
        base_seed = REPEAT_SEED_START + root_index * 100 + rep
        ur = random.Random(base_seed)
        us = np.asarray(ur.sample(list(values), SAMPLE_N), dtype=np.float64)
        uhat, uvar = estimate_uniform(values, us)
        shat, svar = estimate_stratified(values, labels, random.Random(base_seed ^ 0x5A17))
        uniform_estimates.append(uhat)
        strat_estimates.append(shat)
        uniform_cover.append(abs(uhat-reference) <= 1.96*np.sqrt(uvar))
        strat_cover.append(abs(shat-reference) <= 1.96*np.sqrt(svar))
        uniform_sign.append(sign(int(np.sign(uhat))) == sign(int(np.sign(reference))))
        strat_sign.append(sign(int(np.sign(shat))) == sign(int(np.sign(reference))))
    umse = float(np.mean((np.asarray(uniform_estimates)-reference)**2))
    smse = float(np.mean((np.asarray(strat_estimates)-reference)**2))
    return {"root_seed": root["seed"], "reference_mean_mp": reference,
        "uniform_mse": umse, "stratified_mse": smse,
        "uniform_sign_agreement": float(np.mean(uniform_sign)),
        "stratified_sign_agreement": float(np.mean(strat_sign)),
        "uniform_interval_coverage": float(np.mean(uniform_cover)),
        "stratified_interval_coverage": float(np.mean(strat_cover)),
        "proxy_total_ms": proxy_ms, "expensive_reference_total_ms": expensive_ms,
        "strata": {k: labels.count(k) for k in ("same_result", "potential_crossing")},
        "world_deltas": [float(x) for x in values]}


def run():
    if not FREEZE.exists() or not LOCK.exists() or RESULT.exists():
        raise RuntimeError("M1392 requires frozen sources/actions and a fresh result")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in frozen["files"].items():
        if sha_file(ROOT / rel) != expected:
            raise RuntimeError(f"M1392 frozen input changed: {rel}")
    if sha_file(LOCK) != frozen["actions_sha256"]:
        raise RuntimeError("M1392 locked action file changed")
    global LEX
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                  name="NWL23", path=default_lexicon_path())
    locked = json.loads(LOCK.read_text(encoding="utf-8-sig"))
    roots = generate_roots(locked)
    started_cpu, started_wall = time.process_time(), time.perf_counter()
    rows = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for i, lockrow in enumerate(locked["roots"]):
            row = evaluate_root(roots[int(lockrow["seed"])], i)
            # Do not persist world-level tile state or branch details.
            rows.append(row)
            progress.write(json.dumps({k: v for k, v in row.items() if k != "world_deltas"},
                                      allow_nan=False, separators=(",", ":")) + "\n")
            progress.flush()
            print(json.dumps({"roots_complete": i+1, "proxy_ms": round(row["proxy_total_ms"], 1),
                              "strata": row["strata"]}), flush=True)
    umse = np.asarray([r["uniform_mse"] for r in rows], dtype=np.float64)
    smse = np.asarray([r["stratified_mse"] for r in rows], dtype=np.float64)
    diff = smse - umse
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = rng.choice(diff, size=(20000, len(diff)), replace=True).mean(axis=1)
    ci = [float(x) for x in np.percentile(boot, [2.5, 97.5])]
    uniform_expensive_ms = float(np.mean([r["expensive_reference_total_ms"] / NWORLDS * SAMPLE_N for r in rows]))
    strat_total_ms = float(np.mean([r["proxy_total_ms"] + r["expensive_reference_total_ms"] / NWORLDS * SAMPLE_N for r in rows]))
    uniform_mse, strat_mse = float(umse.mean()), float(smse.mean())
    cost_gain = 1.0 - (strat_mse / max(1e-12, strat_total_ms)) / (uniform_mse / max(1e-12, uniform_expensive_ms))
    mse_ratio = strat_mse / max(1e-12, uniform_mse)
    result = {"experiment": "M1392", "stage": "stratified_estimator_screen_complete",
        "roots": len(rows), "worlds_per_root": NWORLDS, "repeats_per_estimator": REPEATS,
        "expensive_samples_per_estimator": SAMPLE_N, "uniform_mean_mse": uniform_mse,
        "stratified_mean_mse": strat_mse, "stratified_to_uniform_mse_ratio": mse_ratio,
        "stratified_minus_uniform_mse_ci95": ci,
        "uniform_sign_agreement": float(np.mean([r["uniform_sign_agreement"] for r in rows])),
        "stratified_sign_agreement": float(np.mean([r["stratified_sign_agreement"] for r in rows])),
        "uniform_interval_coverage": float(np.mean([r["uniform_interval_coverage"] for r in rows])),
        "stratified_interval_coverage": float(np.mean([r["stratified_interval_coverage"] for r in rows])),
        "uniform_estimated_ms_per_single_estimate": uniform_expensive_ms,
        "stratified_estimated_ms_per_single_estimate_including_proxy": strat_total_ms,
        "cost_adjusted_mse_gain": cost_gain,
        "mean_strata": {k: float(np.mean([r["strata"][k] for r in rows]))
                        for k in ("same_result", "potential_crossing")},
        "process_cpu_seconds": float(time.process_time()-started_cpu),
        "process_wall_seconds": float(time.perf_counter()-started_wall),
        "preregistration_sha256": sha_file(PREREG), "source_freeze_sha256": sha_file(FREEZE),
        "actions_sha256": sha_file(LOCK), "progress_sha256": sha_file(PROGRESS),
        "bootstrap_seed": BOOTSTRAP_SEED}
    result["advance"] = bool(mse_ratio <= 0.80 and ci[1] < 0.0 and cost_gain >= 0.10)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("freeze", "run"), required=True)
    args = parser.parse_args()
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                  name="NWL23", path=default_lexicon_path())
    if args.stage == "freeze":
        lock_roots()
    else:
        run()
