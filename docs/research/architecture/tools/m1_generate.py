"""M1 self-play generation + counterfactual labeling (Track A, NWL23 local).

Implements NEURAL_RESET_M1_PREREG_2026-12-31.md as revised after Critic
review: randomized classical seat per game, deterministic snapshot order
(sorted by game_seed, ply, actor before subsampling/labeling), logged
opponent type + epsilon propensities, dedicated defensive-blocker
archetype, complete manifest (seeds, config hashes, pool/quota counts),
T1-T4 leakage/schema checks, int8 split codes (no object arrays).

Modes:
  --smoke   20 games + labels for 30 positions + T1-T4 -> M1_SMOKE.json
            (includes data_sha256 over canonical snapshots+labels for
            rerun-determinism verification, excluding elapsed time)
  --full    full generation + labels + manifest (after Critic PASS)
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent  # noqa: E402
from scrabble_engine.board import PREMIUMS  # noqa: E402
from scrabble_engine.evaluate import equity, leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.moves import Move, generate_plays  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.tiles import LETTER_VALUES  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

ARCH = ROOT / "docs" / "research" / "architecture"
GAME_SEED0 = 1878000001
N_GAMES = 20000
SNAP_P = 0.15
LABEL_WORLD_BASE = 1879000001
WORLDS = 8
K_TARGET = 16
LABEL_POSITIONS = 12000
EPSILON = 0.10

ROOT_FEATURES = [
    "margin/50", "sqrt_unseen/10", "margin_x_sqrt_unseen", "bag/100",
    "phase_opening", "phase_mid", "phase_preend_8_20", "phase_late_1_7", "phase_bag0",
    "board_tiles/225", "center_occupied", "unseen_blanks", "unseen_s_count",
    "unseen_vowels/7", "own_dup_excess/7", "leave_value/20", "hooks/20",
    "score_sum/100", "consecutive_zeros/6", "opponent_rack_size/7",
]
ACTION_FEATURES = [
    "is_play", "is_pass", "is_exchange", "equity/50", "score/50",
    "tiles_placed/7", "bingo_flag", "exchange_size/7", "leave_after/20",
    "dup_excess_after/7", "hooks_created/20", "premium_used/7", "face_sum_played/50",
]
EXCLUDED_DUP = {"S", "E", "?"}

COURT_CONFIG = {
    "candidates": 6, "trials": 4, "rollout_depth": 1, "rollout_depth_ms_cap": 2500.0,
    "exact_endgame": True, "exact_endgame_tile_threshold": 6,
    "candidate_pool": "equity", "reply_eval": "max_score",
    "rollout_utility": "legacy", "reject_score_sacrifice_override": True,
    "total_decision_deadline_ms": 1000.0,
    "search_decision_deadline_reserve_ms": 100.0,
    "search_cooperative_movegen_deadline": True,
}
ARCHETYPE_CONFIGS = {
    "classical": {"agent": "SearchAgent", **COURT_CONFIG, "epsilon": EPSILON},
    "greedy": {"agent": "GreedyAgent"},
    "defensive": {"agent": "DefensiveBlocker", "score": "leave_value(remaining) - 2.0*premium_exposure", "pool": "static_top6"},
    "bingo": {"agent": "BingoHunter", "key": "(tiles_placed, score) over generate_plays"},
    "exchange": {"agent": "ExchangeHeavy", "rule": "bag>=7 and best_score<25 and rng<0.7 -> exchange most-duplicated letter (<=3 tiles), else classical"},
    "noisy": {"agent": "RandomAgent", "mode": "plays"},
}


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _court(seed):
    return SearchAgent(seed=seed, **COURT_CONFIG)


def _dup_excess(tokens):
    counts = Counter(t for t in tokens if t not in EXCLUDED_DUP)
    return int(sum(max(0, c - 1) for c in counts.values()))


def _rack_tokens(rack):
    return ["?" if t.is_blank else str(t.letter).upper() for t in rack]


class _BingoHunter:
    def choose(self, view):
        plays = [m for m in generate_plays(view.board, view.rack, view.lexicon) if m.kind == "play"]
        if not plays:
            return Move(kind="pass")
        return max(plays, key=lambda m: (len(m.placements), int(m.score)))


class _DefensiveBlocker:
    """Argmax over static top-6 of leave_value(remaining) - 2.0 * premium exposure."""

    def choose(self, view):
        support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
        if not support:
            return Move(kind="pass")
        occupied = {(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None}

        def score(m):
            rem = remaining_letters(view.rack, m.placements)
            cells = {(int(p.row), int(p.col)) for p in m.placements}
            exposure = 0
            for (r, c) in cells:
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 15 and 0 <= nc < 15 and (nr, nc) not in occupied and (nr, nc) not in cells:
                        if PREMIUMS[nr][nc] in ("DL", "TL", "DW", "TW"):
                            exposure += 1
            return float(leave_value(rem, lexicon_name=view.lexicon.name)) - 2.0 * exposure

        return max(support, key=lambda m: (score(m), -int(m.score)))


def _exchange_heavy(view, rng, court):
    if int(view.bag_count) >= 7:
        best = native_best_play(view.board, view.rack, view.lexicon).best
        best_score = int(best.score) if best is not None and best.kind == "play" else 0
        toks = [t for t in _rack_tokens(view.rack) if t != "?"]
        if toks and best_score < 25 and rng.random() < 0.7:
            counts = Counter(toks)
            letter = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            take = min(3, counts[letter])
            return Move(kind="exchange", exchange=tuple([letter] * take))
    return court.choose(view)


def _play_game(args):
    seed, game_type = args
    lex = _lexicon()
    rng = random.Random(seed ^ 0x4D31)
    classical_seat = rng.randrange(2) if game_type != "classical" else -1  # -1 = both seats classical
    courts = {0: _court(seed * 10 + 1), 1: _court(seed * 10 + 2)}
    greedy = GreedyAgent()
    defensive = _DefensiveBlocker()
    bingo = _BingoHunter()
    noisy = RandomAgent(seed=seed * 10 + 3, mode="plays")

    def is_classical(seat):
        return game_type == "classical" or seat == classical_seat

    def classical_choose(seat, view):
        if game_type == "classical" and rng.random() < EPSILON:
            support = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            plays = [m for m in support if m.kind == "play"]
            if len(plays) >= 2:
                floor = int(plays[0].score)
                elig = [m for m in plays if int(m.score) >= floor]
                if len(elig) >= 2:
                    return rng.choice(elig), True, 1.0 / len(elig)
        return courts[seat].choose(view), False, None

    def choose_for(seat, view):
        if is_classical(seat):
            move, eps, prop = classical_choose(seat, view)
            return move, eps, prop
        if game_type == "greedy":
            return greedy.choose(view), False, None
        if game_type == "defensive":
            return defensive.choose(view), False, None
        if game_type == "bingo":
            return bingo.choose(view), False, None
        if game_type == "exchange":
            return _exchange_heavy(view, rng, courts[seat]), False, None
        return noisy.choose(view), False, None

    game = Game.new(lex, seed=seed)
    snapshots = []
    ply = 0
    while not game.over:
        view = game.public_view()
        seat = int(view.player)
        move, eps, prop = choose_for(seat, view)
        if is_classical(seat) and int(view.opponent_rack_size) >= 1 and rng.random() < SNAP_P:
            hist = list(game.history)[-2:]
            snapshots.append({
                "game_seed": int(seed), "ply": int(ply), "actor": seat,
                "bag": int(view.bag_count), "view": serialize_view(view),
                "history_tail": [{"player": int(h.get("player", -1)), "score": int(h.get("score", 0))} for h in hist],
                "opp_type": game_type, "classical_seat": int(classical_seat),
                "epsilon": bool(eps), "propensity": prop,
            })
        game.apply(move)
        ply += 1
        if ply > 300:
            raise RuntimeError("game too long")
    return {"seed": int(seed), "type": game_type, "classical_seat": int(classical_seat), "snapshots": snapshots}


def _game_type(rng: random.Random) -> str:
    x = rng.random()
    if x < 0.60:
        return "classical"
    if x < 0.70:
        return "greedy"
    if x < 0.80:
        return "defensive"
    if x < 0.90:
        return "bingo"
    if x < 0.95:
        return "exchange"
    return "noisy"


def _root_features(view) -> list[float]:
    actor = int(view.player)
    margin = float(int(view.scores[actor]) - int(view.scores[1 - actor]))
    unseen_total = int(sum(view.unseen.values()))
    sqrt_u = float(np.sqrt(max(1, unseen_total)))
    bag = int(view.bag_count)
    board_tiles = sum(1 for row in view.board.grid for c in row if c is not None)
    occupied = {(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None}
    hooks = 0
    for r in range(15):
        for c in range(15):
            if (r, c) in occupied:
                continue
            if any((r + dr, c + dc) in occupied for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                hooks += 1
    toks = _rack_tokens(view.rack)
    return [
        margin / 50.0, sqrt_u / 10.0, (margin / 50.0) * (sqrt_u / 10.0), bag / 100.0,
        1.0 if bag > 70 else 0.0, 1.0 if 21 <= bag <= 70 else 0.0,
        1.0 if 8 <= bag <= 20 else 0.0, 1.0 if 1 <= bag <= 7 else 0.0, 1.0 if bag == 0 else 0.0,
        board_tiles / 225.0, 1.0 if view.board.grid[7][7] is not None else 0.0,
        float(view.unseen.get("?", 0)), float(view.unseen.get("S", 0)),
        float(sum(view.unseen.get(v, 0) for v in "AEIOU")) / 7.0,
        float(_dup_excess(toks)) / 7.0,
        float(leave_value(toks, lexicon_name=view.lexicon.name)) / 20.0,
        hooks / 20.0, float(sum(view.scores)) / 100.0,
        float(view.consecutive_zeros) / 6.0, int(view.opponent_rack_size) / 7.0,
    ]


def _action_features(view, move) -> list[float]:
    is_pass = 1.0 if move.kind == "pass" else 0.0
    is_exch = 1.0 if move.kind == "exchange" else 0.0
    is_play = 1.0 if move.kind == "play" else 0.0
    if move.kind == "play":
        eq = float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)) / 50.0
        rem = remaining_letters(view.rack, move.placements)
        placed = list(move.placements)
        hooks = 0
        occupied = {(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None}
        cells = {(int(p.row), int(p.col)) for p in placed}
        occupied |= cells
        for (r, c) in cells:
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 15 and 0 <= nc < 15 and (nr, nc) not in occupied:
                    hooks += 1
        premium = sum(1 for p in placed if PREMIUMS[int(p.row)][int(p.col)] in ("DL", "TL", "DW", "TW"))
        face = sum(int(LETTER_VALUES.get(str(p.letter).upper(), 0)) for p in placed if not bool(p.is_blank))
        return [is_play, is_pass, is_exch, eq, float(move.score) / 50.0,
                len(placed) / 7.0, 1.0 if len(placed) == 7 else 0.0, 0.0,
                float(leave_value(rem, lexicon_name=view.lexicon.name)) / 20.0,
                float(_dup_excess(rem)) / 7.0, hooks / 20.0, premium / 7.0, face / 50.0]
    if move.kind == "exchange":
        toks = _rack_tokens(view.rack)
        rem = list(toks)
        for t in move.exchange:
            if t in rem:
                rem.remove(t)
        return [is_play, is_pass, is_exch, 0.0, 0.0, 0.0, 0.0, len(move.exchange) / 7.0,
                float(leave_value(rem, lexicon_name=view.lexicon.name)) / 20.0,
                float(_dup_excess(rem)) / 7.0, 0.0, 0.0, 0.0]
    return [is_play, is_pass, is_exch, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]


def _move_key(m):
    return (
        m.kind,
        tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)),
        tuple(sorted(m.exchange)),
    )


def _best_exchange(view):
    if int(view.bag_count) < 7:
        return None
    toks = [t for t in _rack_tokens(view.rack) if t != "?"]
    if not toks:
        return None
    best = None
    letters = sorted(set(toks))
    for size in (1, 2, 3):
        for combo in itertools.combinations_with_replacement(letters, size):
            counts = Counter(toks)
            if any(counts[c] < combo.count(c) for c in set(combo)):
                continue
            rem = list(toks)
            for t in combo:
                rem.remove(t)
            score = float(leave_value(rem, lexicon_name=view.lexicon.name))
            key = (score, -size)
            if best is None or key > best[0]:
                best = (key, combo)
    if best is None:
        return None
    return Move(kind="exchange", exchange=tuple(best[1]))


def _candidates(view, seed, ply, actor):
    ranked = [m for m in native_rank_search_candidates(view, candidates=50, candidate_pool="equity") if m.kind == "play"]
    seen = set()
    out = []
    def add(m):
        k = _move_key(m)
        if k not in seen:
            seen.add(k)
            out.append(m)
    for m in ranked[:10]:
        add(m)
    for m in ranked[10:12]:
        add(m)
    expl_pool = ranked[12:50]
    if expl_pool:
        rng = random.Random(int.from_bytes(hashlib.sha256(f"{seed}:{ply}:{actor}".encode()).digest()[:8], "little"))
        for m in rng.sample(expl_pool, min(2, len(expl_pool))):
            add(m)
    exch = _best_exchange(view)
    if exch is not None:
        add(exch)
    add(Move(kind="pass"))
    for m in ranked[12:]:
        if len(out) >= K_TARGET:
            break
        add(m)
    return out[:K_TARGET]


def _label_task(args):
    pos_index, snap = args
    lex = _lexicon()
    view = deserialize_view(snap["view"], lex)
    actor = int(view.player)
    cands = _candidates(view, int(snap["game_seed"]), int(snap["ply"]), actor)
    worlds = [LABEL_WORLD_BASE + pos_index * WORLDS + w for w in range(WORLDS)]
    root_feats = _root_features(view)
    rows = []
    for m in cands:
        spreads = []
        for ws in worlds:
            g = make_public_world(view, ws)
            g.apply(m)
            sc = finish_terminal_world(g)
            spreads.append(float(sc[actor] - sc[1 - actor]))
        rows.append({
            "cand_feats": _action_features(view, m),
            "kind": str(m.kind),
            "mean_margin": float(statistics.fmean(spreads)),
            "win_rate": float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in spreads])),
            "var_margin": float(statistics.pvariance(spreads)) if len(spreads) > 1 else 0.0,
        })
    return {"pos_index": pos_index, "game_seed": int(snap["game_seed"]), "ply": int(snap["ply"]),
            "actor": actor, "bag": int(snap["bag"]), "root_feats": root_feats, "candidates": rows}


def _stratum(bag):
    if bag > 70:
        return "opening"
    if bag >= 21:
        return "midgame"
    if bag >= 8:
        return "preendgame_8_20"
    return "late_lt8"


def _subsample(snaps, target):
    floors = {"opening": 1500, "midgame": 4500, "preendgame_8_20": 2500, "late_lt8": 1000}
    by = {}
    for s in snaps:
        by.setdefault(_stratum(int(s["bag"])), []).append(s)
    rng = random.Random(1878100001)
    for pool in by.values():
        rng.shuffle(pool)
    chosen, chosen_ids, quotas = [], set(), {}
    for st, pool in by.items():
        take = pool[: min(len(pool), floors.get(st, 0))]
        quotas[st] = {"pool": len(pool), "floor_take": len(take)}
        for s in take:
            chosen.append(s); chosen_ids.add(id(s))
    remaining_target = max(0, target - len(chosen))
    if remaining_target:
        # proportional allocation by pool remainder (largest-remainder)
        rem_by = {st: [s for s in pool if id(s) not in chosen_ids] for st, pool in by.items()}
        total_rem = sum(len(v) for v in rem_by.values()) or 1
        raw = {st: remaining_target * len(v) / total_rem for st, v in rem_by.items()}
        alloc = {st: int(raw[st]) for st in rem_by}
        leftover = remaining_target - sum(alloc.values())
        for st in sorted(rem_by, key=lambda k: raw[k] - alloc[k], reverse=True)[:leftover]:
            alloc[st] += 1
        for st, pool in rem_by.items():
            take = pool[: alloc[st]]
            quotas[st]["remainder_take"] = len(take)
            for s in take:
                chosen.append(s); chosen_ids.add(id(s))
    for st in by:
        quotas[st].setdefault("remainder_take", 0)
        quotas[st]["achieved"] = quotas[st]["floor_take"] + quotas[st]["remainder_take"]
    chosen.sort(key=lambda s: (int(s["game_seed"]), int(s["ply"]), int(s["actor"])))
    return chosen[:target], quotas


def _split_code(seed):
    h = int.from_bytes(hashlib.sha256(str(seed).encode()).digest()[:8], "little") % 10
    return 0 if h < 8 else (1 if h == 8 else 2)  # 0 train, 1 val, 2 test


def _checks(snaps, labeled, chosen):
    import copy as _copy
    from collections import Counter as _Counter
    allowed = {"board", "rack", "unseen", "opponent_rack_size", "bag_count", "scores", "player", "endgame_mode", "consecutive_zeros"}
    t1 = all(set(s["view"].keys()) == allowed for s in snaps)
    lex = _lexicon()
    t2 = True
    for snap in chosen[:500]:
        v = deserialize_view(snap["view"], lex)
        f1 = _root_features(v)
        v2 = _copy.copy(v)
        v2.unseen = _Counter({k: v.unseen[k] for k in reversed(list(v.unseen.keys()))})
        t2 = t2 and (_root_features(v2) == f1)
    idx = {n: i for i, n in enumerate(ACTION_FEATURES)}
    spatial_zero = ["tiles_placed/7", "bingo_flag", "hooks_created/20", "premium_used/7", "face_sum_played/50"]
    t3 = True
    for lab in labeled:
        for c in lab["candidates"]:
            f = c["cand_feats"]
            if c["kind"] == "pass":
                ok = f[idx["is_pass"]] == 1.0 and f[idx["is_exchange"]] == 0.0 and all(f[idx[k]] == 0.0 for k in spatial_zero + ["score/50", "exchange_size/7"])
            elif c["kind"] == "exchange":
                ok = f[idx["is_exchange"]] == 1.0 and f[idx["is_pass"]] == 0.0 and all(f[idx[k]] == 0.0 for k in spatial_zero + ["score/50"])
            else:
                ok = f[idx["is_play"]] == 1.0 and f[idx["is_pass"]] == 0.0 and f[idx["is_exchange"]] == 0.0
            t3 = t3 and ok
    splits = {}
    for lab in labeled:
        splits.setdefault(_split_code(lab["game_seed"]), set()).add(lab["game_seed"])
    names = sorted(splits)
    t4 = all(splits[a].isdisjoint(splits[b]) for i, a in enumerate(names) for b in names[i + 1:])
    return {"T1_snapshot_whitelist_all": bool(t1), "T1_snapshots_checked": len(snaps),
            "T2_public_invariance_unseen_order_sample500": bool(t2),
            "T2_note": "root/action features have no history inputs, so history-truncation invariance holds by construction (schema has no history fields)",
            "T3_pass_exchange_masks_full": bool(t3), "T4_split_disjoint_by_game_seed": bool(t4),
            "split_game_counts": {str(k): len(v) for k, v in splits.items()}}


def _data_sha(snaps, labeled):
    canon = json.dumps({"s": snaps, "l": labeled}, sort_keys=True).encode()
    return hashlib.sha256(canon).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    t0 = time.perf_counter()
    n_games = 20 if args.smoke else N_GAMES
    tasks = []
    for i in range(n_games):
        seed = GAME_SEED0 + i
        tasks.append((seed, _game_type(random.Random(seed ^ 0x51))))
    snaps, type_counts = [], Counter()
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_play_game, t) for t in tasks]):
            r = f.result()
            type_counts[r["type"]] += 1
            snaps.extend(r["snapshots"])
    snaps.sort(key=lambda s: (int(s["game_seed"]), int(s["ply"]), int(s["actor"])))
    eps_counts = {"epsilon_decisions_in_snapshots": int(sum(1 for s in snaps if s.get("epsilon")))}
    print(f"games={n_games} types={dict(type_counts)} snapshots={len(snaps)} elapsed={time.perf_counter()-t0:.1f}s", flush=True)
    if args.smoke:
        chosen, quotas = _subsample(snaps, 30)
        labeled = [_label_task((i, s)) for i, s in enumerate(chosen)]
        out = {"schema": "mitsake-m1-smoke/v1", "games": n_games, "types": dict(type_counts),
               "snapshots": len(snaps), "labeled_positions": len(labeled),
               "data_sha256": _data_sha(snaps, labeled),
               "checks": _checks(snaps, labeled, chosen), "elapsed_s": time.perf_counter() - t0}
        (ARCH / "M1_SMOKE.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2))
        return
    chosen, quotas = _subsample(snaps, LABEL_POSITIONS)
    labeled = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_label_task, (i, s)) for i, s in enumerate(chosen)]):
            labeled.append(f.result())
    labeled.sort(key=lambda r: r["pos_index"])
    checks = _checks(snaps, labeled, chosen)
    n_pos = len(labeled)
    root_dim, act_dim = len(ROOT_FEATURES), len(ACTION_FEATURES)
    Xroot = np.zeros((n_pos, root_dim), dtype=np.float32)
    Xact = np.zeros((n_pos, K_TARGET, act_dim), dtype=np.float32)
    Ymean = np.zeros((n_pos, K_TARGET), dtype=np.float32)
    Ywin = np.zeros((n_pos, K_TARGET), dtype=np.float32)
    Yvar = np.zeros((n_pos, K_TARGET), dtype=np.float32)
    Cmask = np.zeros((n_pos, K_TARGET), dtype=np.float32)
    split_code = np.zeros(n_pos, dtype=np.int8)
    game_seed_arr = np.zeros(n_pos, dtype=np.int64)
    ply_arr = np.zeros(n_pos, dtype=np.int64)
    bag_arr = np.zeros(n_pos, dtype=np.int64)
    for i, lab in enumerate(labeled):
        Xroot[i] = lab["root_feats"]
        split_code[i] = _split_code(lab["game_seed"])
        game_seed_arr[i] = lab["game_seed"]
        ply_arr[i] = lab["ply"]
        bag_arr[i] = lab["bag"]
        for j, c in enumerate(lab["candidates"][:K_TARGET]):
            Xact[i, j] = c["cand_feats"]
            Ymean[i, j] = c["mean_margin"]
            Ywin[i, j] = c["win_rate"]
            Yvar[i, j] = c["var_margin"]
            Cmask[i, j] = 1.0
    npz_path = ARCH / "m1_labels.npz"
    np.savez_compressed(npz_path, Xroot=Xroot, Xact=Xact, Ymean=Ymean, Ywin=Ywin, Yvar=Yvar,
                        Cmask=Cmask, split_code=split_code, game_seed=game_seed_arr,
                        ply=ply_arr, bag=bag_arr)
    pool_by_stratum = Counter(_stratum(int(s["bag"])) for s in snaps)
    manifest = {
        "schema": "mitsake-m1-manifest/v1", "track": "A", "games": n_games,
        "game_seeds": [GAME_SEED0 + i for i in range(n_games)],
        "game_types": dict(type_counts), **eps_counts,
        "archetype_config_sha256": {k: _sha(v) for k, v in ARCHETYPE_CONFIGS.items()},
        "snapshots": len(snaps), "snapshot_pool_by_stratum": dict(pool_by_stratum),
        "strata_quotas": quotas,
        "labeled_positions": n_pos, "K_target": K_TARGET, "W": WORLDS,
        "root_features": ROOT_FEATURES, "action_features": ACTION_FEATURES,
        "npz_sha256": hashlib.sha256(npz_path.read_bytes()).hexdigest(),
        "data_sha256": _data_sha(snaps, labeled),
        "checks": checks, "elapsed_s": time.perf_counter() - t0,
    }
    (ARCH / "M1_MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
