"""M1390: test whether Macondo action likelihood improves retained-rack belief."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1386_replay_verified_reply_model as replay  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_softmax_action_probability, native_topk_static_equity  # noqa: E402
from scrabble_engine.opponent_belief import (  # noqa: E402
    _conditional_hypergeom_draw, _counter_rack, _counter_tiles, _difference,
    _placement_counter, _sample_tokens, _subtract,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1390_retained_rack_posterior_preregistration.md"
FREEZE = EXP / "M1390_source_freeze.json"
COHORT = EXP / "M1390_frozen_cohort.json"
RESULT = EXP / "M1390_posterior_screen_results.json"
BOOTSTRAP_SEED = 1390001
PARTICLES = 128
EPSILON = 0.02
LEXICON = None


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def move_id(move) -> str:
    return json.dumps({"kind": move.kind,
        "placements": sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements),
        "exchange": sorted(move.exchange)}, separators=(",", ":"))


def collect():
    groups = defaultdict(lambda: defaultdict(list))
    allowed = ("event_type", "agent_id", "seed", "game_index", "turn_index", "player",
               "search_seat", "move_kind", "move_notation", "public_view_before")
    with SOURCE.open(encoding="utf-8") as f:
        for line in f:
            raw = json.loads(line)
            if raw.get("event_type") != "completed_decision":
                continue
            row = {k: raw[k] for k in allowed if k in raw}
            if not {"seed", "game_index", "turn_index", "move_kind", "move_notation"} <= row.keys():
                raise RuntimeError("M1390 source row lacks replay identifiers")
            row["move_before"] = raw.get("move_before")
            seed, gi = int(row["seed"]), int(row["game_index"])
            groups[seed][(seed, gi)].append(row)
    return groups


def replay_seed(games, seed: int, selected_clusters: set[tuple[int, int]], collect_only=False):
    found = []
    integrity = Counter()
    for (game_seed, game_index), turns in sorted(games.items()):
        if game_seed != seed or (seed, game_index) not in selected_clusters:
            continue
        turns.sort(key=lambda r: int(r["turn_index"]))
        game = Game.new(LEXICON, seed=seed)
        if game_index % 2:
            game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
            game.assert_tile_invariant()
        search_seat = int(turns[0].get("search_seat", 0 if game_index % 2 == 0 else 1))
        if search_seat != (0 if game_index % 2 == 0 else 1):
            raise RuntimeError("seat-swap mapping differs from M1386")
        prior_view, prior_move = None, None
        for row in turns:
            player = int(row["player"])
            if game.turn != player:
                raise RuntimeError("turn mismatch in M1390 replay")
            before = game.public_view(player)
            if player == search_seat and isinstance(row.get("public_view_before"), dict):
                if serialize_view(before) != row["public_view_before"]:
                    raise RuntimeError("M1390 public snapshot mismatch")
                integrity["search_views_matched"] += 1
            kind = row["move_kind"]
            legal = (generate_plays(game.board, game.racks[player], LEXICON) if kind == "play"
                     else generate_exchanges(game.racks[player], len(game.bag)) if kind == "exchange"
                     else [pass_move()] if kind == "pass" else [])
            moves = [m for m in legal if notation(game.board, m) == row["move_notation"]]
            if len(moves) != 1:
                raise RuntimeError("logged move failed unique legal resolution")
            move = moves[0]
            integrity["moves_resolved"] += 1
            if player != search_seat and kind == "play" and prior_view is not None and prior_move is not None:
                oldrack = _counter_rack(game.racks[player])
                played = _placement_counter(move.placements)
                rem = _subtract(oldrack, played)
                own_rem = _subtract(_counter_rack(prior_view.rack), _placement_counter(prior_move.placements))
                own_draw = _difference(_counter_rack(game.racks[search_seat]), own_rem) if own_rem is not None else None
                if rem is not None and own_draw is not None:
                    oppdraw = min(sum(played.values()), max(0, prior_view.bag_count - sum(own_draw.values())))
                    if (sum(rem.values()) >= 2 and oppdraw >= 1 and len(game.bag) >= 10
                            and sum(own_draw.values()) >= 0):
                        target = {"seed": seed, "game_index": game_index,
                                  "turn_index": int(row["turn_index"])}
                        if not collect_only:
                            game.apply(move)
                            current = game.public_view(search_seat)
                            target.update(previous_view=prior_view, previous_move=prior_move,
                                          current_view=current,
                                          actual_rack=tuple(sorted(_counter_rack(game.racks[player]).elements())))
                            found.append(target)
                            prior_view, prior_move = None, None
                            continue
                        found.append(target)
            game.apply(move)
            if player == search_seat:
                prior_view, prior_move = before, move
        integrity["games_replayed"] += 1
    return found, dict(integrity)


def choose_cohort(groups):
    # Reuse M1386's exact heldout split, excluding its smoke and all 48 scored clusters.
    _, used = replay.choose_clusters(groups, "M1372", replay.VALID_CLUSTERS)
    excluded = set(used)
    excluded.add(replay.choose_clusters(groups, "M1372", 0)[0])
    candidates = [s for s in groups if s not in excluded]
    candidates.sort(key=lambda s: hashlib.sha256(f"M1390|cluster|M1372|{s}".encode()).hexdigest())
    return candidates


def frozen_targets(groups):
    if COHORT.exists():
        return json.loads(COHORT.read_text(encoding="utf-8-sig"))
    candidates = choose_cohort(groups)[:20]
    eligible = []
    preflight_integrity = Counter()
    for seed in candidates:
        game_ids = sorted(groups[seed], key=lambda key: hashlib.sha256(
            f"M1390|game|{seed}|{key[1]}".encode()).hexdigest())
        if not game_ids:
            continue
        selected_game = game_ids[0]
        rows, audit = replay_seed(groups[seed], seed, {selected_game}, collect_only=True)
        preflight_integrity.update(audit)
        if rows:
            eligible.append((seed, rows))
    chosen = []
    for seed, rows in eligible:
        rows.sort(key=lambda x: hashlib.sha256(
            f"M1390|action|{seed}|{x['game_index']}|{x['turn_index']}".encode()).hexdigest())
        chosen.extend(rows[:8])
    if len(chosen) < 80:
        raise RuntimeError(f"M1390 eligible action quota failed: {len(chosen)}")
    out = {"experiment": "M1390", "stage": "outcome_blind_cohort_frozen",
           "clusters": [s for s, _ in eligible],
           "actions": [{k: r[k] for k in ("seed", "game_index", "turn_index")} for r in chosen],
           "selection_method": "one hash-selected replay transcript per hash-ordered cluster; no outcomes",
           "preflight_integrity": dict(preflight_integrity),
           "source_sha256": sha(SOURCE),
           "preregistration_sha256": sha(PREREG), "runner_sha256": sha(Path(__file__))}
    COHORT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def action_likelihoods(board, rack, observed, lexicon):
    cpu0, wall0 = time.process_time(), time.perf_counter()
    t3, _ = native_softmax_action_probability(board, rack, observed, lexicon, 3.0)
    t3_cpu, t3_wall = time.process_time() - cpu0, time.perf_counter() - wall0
    cpu0, wall0 = time.process_time(), time.perf_counter()
    legal = native_list_plays(board, rack, lexicon)
    if not legal:
        return t3, EPSILON, t3_cpu, t3_wall, time.process_time() - cpu0, time.perf_counter() - wall0
    ranked = native_topk_static_equity(board, rack, lexicon, k=3)
    ids = [move_id(m) for _, m in ranked]
    actual = move_id(observed)
    weights = [0.5, 0.3, 0.2][:len(ids)]
    scale = sum(weights)
    p = (1.0 - EPSILON) * (weights[ids.index(actual)] / scale if actual in ids else 0.0)
    return t3, p + EPSILON / len(legal), t3_cpu, t3_wall, time.process_time() - cpu0, time.perf_counter() - wall0


def infer_one(row):
    prev, move, current = row["previous_view"], row["previous_move"], row["current_view"]
    board = prev.board.copy()
    for p in move.placements:
        board.place(p.row, p.col, __import__("scrabble_engine.board", fromlist=["Tile"]).Tile(p.letter, p.is_blank))
    from scrabble_engine.opponent_belief import _placements_from_board_delta
    oppplacements = _placements_from_board_delta(board, current.board)
    if not oppplacements:
        raise RuntimeError("M1390 replay did not recover observed play")
    played = _placement_counter(oppplacements)
    own_rem = _subtract(_counter_rack(prev.rack), _placement_counter(move.placements))
    own_draw = _difference(_counter_rack(current.rack), own_rem) if own_rem is not None else None
    if own_draw is None:
        raise RuntimeError("M1390 own refill transition invalid")
    observed_score = __import__("scrabble_engine.moves", fromlist=["score_placements"]).score_placements(
        board, oppplacements, current.lexicon)
    from scrabble_engine.moves import Move
    observed = Move(kind="play", placements=oppplacements, score=observed_score.score,
                    words=observed_score.words, main_word=observed_score.main_word,
                    direction=observed_score.direction, row=observed_score.row, col=observed_score.col)
    unseen = Counter(prev.unseen)
    budget = min(PARTICLES, 128)
    rng = random.Random(int(hashlib.sha256(
        f"M1390|proposal|{row['seed']}|{row['game_index']}|{row['turn_index']}".encode()).hexdigest()[:16], 16))
    oldrack_size = prev.opponent_rack_size
    oppdraw = min(sum(played.values()), max(0, prev.bag_count - sum(own_draw.values())))
    samples = []
    model_cost = {"T3": [0.0, 0.0], "LEVEL5": [0.0, 0.0]}
    started_cpu, started_wall = time.process_time(), time.perf_counter()
    for _ in range(budget):
        rack, _ = _conditional_hypergeom_draw(unseen, played, oldrack_size, rng, followup_draw=own_draw)
        if rack is None:
            continue
        t3, level5, t3_cpu, t3_wall, l5_cpu, l5_wall = action_likelihoods(
            board, _counter_tiles(rack), observed, current.lexicon)
        model_cost["T3"][0] += t3_cpu
        model_cost["T3"][1] += t3_wall
        model_cost["LEVEL5"][0] += l5_cpu
        model_cost["LEVEL5"][1] += l5_wall
        residual = _subtract(unseen, rack)
        residual = _subtract(residual, own_draw) if residual is not None else None
        refill = _sample_tokens(residual, oppdraw, rng) if residual is not None else None
        newrack = _subtract(rack, played) if refill is not None else None
        if newrack is None or refill is None:
            continue
        newrack.update(refill)
        if len(newrack) != current.opponent_rack_size:
            continue
        samples.append((tuple(sorted(newrack.elements())), t3, level5))
    elapsed_cpu, elapsed_wall = time.process_time() - started_cpu, time.perf_counter() - started_wall
    if not samples:
        return None
    actual = tuple(sorted(row["actual_rack"]))
    out = {}
    for name, col in (("uniform", None), ("T3", 1), ("LEVEL5", 2)):
        weights = [1.0 if col is None else s[col] for s in samples]
        total = sum(weights)
        if total <= 0:
            continue
        dist = defaultdict(float)
        for (rack, _, _), w in zip(samples, weights):
            dist[rack] += w / total
        ess = total * total / sum(w * w for w in weights)
        counts = np.zeros((27, 8), dtype=np.float64)
        target = Counter(actual)
        for rack, prob in dist.items():
            c = Counter(rack)
            for i, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
                counts[i, min(7, c[letter])] += prob
        brier = np.mean([np.sum((counts[i] - np.eye(8)[min(7, target[letter])]) ** 2)
                         for i, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")])
        expected = np.array([sum(p * Counter(r)[letter] for r, p in dist.items())
                             for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"])
        actual_vec = np.array([target[ch] for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"])
        out[name] = {"brier": float(brier), "mae": float(np.mean(np.abs(expected - actual_vec))),
                     "exact_rack_probability": float(dist.get(actual, 0.0)), "ess": ess,
                     "unique_support": len(dist)}
    common_cpu = max(0.0, elapsed_cpu - model_cost["T3"][0] - model_cost["LEVEL5"][0])
    common_wall = max(0.0, elapsed_wall - model_cost["T3"][1] - model_cost["LEVEL5"][1])
    return {"seed": row["seed"], **out, "cpu_seconds": elapsed_cpu, "wall_seconds": elapsed_wall,
            "model_cost": model_cost,
            "full_inference_cpu": {m: common_cpu + model_cost[m][0] for m in ("T3", "LEVEL5")},
            "full_inference_wall": {m: common_wall + model_cost[m][1] for m in ("T3", "LEVEL5")},
            "sample_count": len(samples)}


def run(stage: str):
    global LEXICON
    LEXICON = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                      name="NWL23", path=default_lexicon_path())
    replay.LEXICON = LEXICON
    groups = replay.collect(SOURCE, "M1372")[0]
    if stage == "freeze":
        if FREEZE.exists() or COHORT.exists() or RESULT.exists():
            raise FileExistsError("M1390 freeze artifact already exists")
        cohort = frozen_targets(groups)
        freeze = {"experiment": "M1390", "source_sha256": sha(SOURCE),
                  "preregistration_sha256": sha(PREREG), "runner_sha256": sha(Path(__file__)),
                  "cohort_sha256": sha(COHORT)}
        FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"stage": cohort["stage"], "clusters": len(cohort["clusters"]),
                          "actions": len(cohort["actions"]), "selection_method": cohort["selection_method"]}, indent=2))
        return
    if stage != "score":
        raise ValueError(stage)
    run_cpu_started, run_wall_started = time.process_time(), time.perf_counter()
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    if (freeze["source_sha256"] != sha(SOURCE) or freeze["preregistration_sha256"] != sha(PREREG)
            or freeze["runner_sha256"] != sha(Path(__file__)) or freeze["cohort_sha256"] != sha(COHORT)):
        raise RuntimeError("M1390 frozen input changed")
    if RESULT.exists():
        raise FileExistsError("M1390 result already exists")
    cohort = json.loads(COHORT.read_text(encoding="utf-8-sig"))
    if cohort["source_sha256"] != sha(SOURCE) or cohort["preregistration_sha256"] != sha(PREREG):
        raise RuntimeError("M1390 frozen cohort hash mismatch")
    actions_by_seed = defaultdict(set)
    for r in cohort["actions"]:
        actions_by_seed[int(r["seed"])].add((int(r["seed"]), int(r["game_index"])))
    rows = []
    integrity = Counter()
    wanted = {(int(r["seed"]), int(r["game_index"]), int(r["turn_index"])) for r in cohort["actions"]}
    for seed, games in groups.items():
        if seed not in actions_by_seed:
            continue
        found, audit = replay_seed(games, seed, actions_by_seed[seed])
        integrity.update(audit)
        for r in found:
            key = (r["seed"], r["game_index"], r["turn_index"])
            if key in wanted:
                scored = infer_one(r)
                if scored is not None:
                    rows.append(scored)
    if len(rows) < 80:
        raise RuntimeError(f"M1390 scoring quota failed: {len(rows)}")
    models = ("uniform", "T3", "LEVEL5")
    by_seed = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for m in models:
            by_seed[r["seed"]][m].append(r[m])
    means = {m: {"brier": float(np.mean([x["brier"] for s in by_seed.values() for x in s[m]])),
                 "mae": float(np.mean([x["mae"] for s in by_seed.values() for x in s[m]])),
                 "exact_rack_probability": float(np.mean([x["exact_rack_probability"] for s in by_seed.values() for x in s[m]])),
                 "median_ess": float(np.median([x["ess"] for s in by_seed.values() for x in s[m]])),
                 "median_unique_support": float(np.median([x["unique_support"] for s in by_seed.values() for x in s[m]]))}
           for m in models}
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    deltas = {}
    for baseline in ("uniform", "T3"):
        per = np.array([np.mean([x["brier"] for x in by_seed[s][baseline]]) -
                        np.mean([x["brier"] for x in by_seed[s]["LEVEL5"]]) for s in by_seed])
        boot = rng.choice(per, size=(20000, len(per)), replace=True).mean(axis=1)
        deltas[baseline] = {"mean_brier_improvement": float(per.mean()),
                            "relative_improvement": float(per.mean() / np.mean([np.mean([x["brier"] for x in by_seed[s][baseline]]) for s in by_seed])),
                            "cluster_bootstrap_ci95": [float(x) for x in np.percentile(boot, [2.5, 97.5])]}
    t3_times = [x["full_inference_wall"]["T3"] for x in rows]
    l5_times = [x["full_inference_wall"]["LEVEL5"] for x in rows]
    result = {"experiment": "M1390", "stage": "posterior_quality_screen_complete",
        "clusters": len(by_seed), "actions": len(rows), "metrics": means, "LEVEL5_minus_baselines": deltas,
        "total_shared_proposal_cpu_seconds": float(sum(r["cpu_seconds"] for r in rows)),
        "total_shared_proposal_wall_seconds": float(sum(r["wall_seconds"] for r in rows)),
        "t3_total_cpu_seconds": float(sum(r["model_cost"]["T3"][0] for r in rows)),
        "level5_total_cpu_seconds": float(sum(r["model_cost"]["LEVEL5"][0] for r in rows)),
        "t3_total_full_inference_wall_seconds": float(sum(r["full_inference_wall"]["T3"] for r in rows)),
        "level5_total_full_inference_wall_seconds": float(sum(r["full_inference_wall"]["LEVEL5"] for r in rows)),
        "t3_p95_full_inference_wall_seconds": float(np.percentile(t3_times, 95)),
        "level5_p95_full_inference_wall_seconds": float(np.percentile(l5_times, 95)),
        "process_cpu_seconds": float(time.process_time() - run_cpu_started),
        "process_wall_seconds": float(time.perf_counter() - run_wall_started),
        "replay_integrity": dict(integrity), "cohort_sha256": sha(COHORT),
        "source_sha256": sha(SOURCE), "preregistration_sha256": sha(PREREG),
        "bootstrap_seed": BOOTSTRAP_SEED}
    brier_pass = all(deltas[b]["relative_improvement"] >= 0.03 and deltas[b]["cluster_bootstrap_ci95"][0] > 0 for b in ("uniform", "T3"))
    cost_pass = (float(np.percentile(l5_times, 95)) <= 2.0 * max(1e-9, float(np.percentile(t3_times, 95))))
    result["advance"] = bool(brier_pass and means["LEVEL5"]["median_ess"] >= 16 and cost_pass)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("freeze", "score"))
    run(parser.parse_args().stage)
