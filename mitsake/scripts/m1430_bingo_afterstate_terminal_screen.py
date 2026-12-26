"""M1430: fresh paired self-play terminal screen of bingo-afterstate selection."""
from __future__ import annotations

import copy
import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import equity, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, notation, pass_move, tie_key  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1430_preendgame_bingo_afterstate_preregistration.md"
LOCK = EXP / "M1430_actions_locked.json"
PROGRESS = EXP / "M1430_progress.jsonl"
RESULT = EXP / "M1430_results.json"
START, N, SMOKE_SEED = 143000001, 80, 143099999
DECISION_MS, POLICY_WORLDS = 2000.0, 64
M1379_RNG_XOR = 0x4D31333739
BOOTSTRAP_SEED = 143000002
STYLE_COUNTS = (2, 4, 8)


def action_id(board, move) -> str:
    return notation(board, move) if move.kind == "play" else json.dumps(
        {"kind": move.kind, "exchange": list(move.exchange)}, separators=(",", ":")
    )


def copy_game(game: Game, lex: Lexicon) -> Game:
    return copy.deepcopy(game, {id(lex): lex})


def anagram_bingo(tokens: list[str], signatures: set[str]) -> bool:
    if len(tokens) != 7:
        return False
    base = "".join(sorted(t for t in tokens if t != "?"))
    blanks = tokens.count("?")
    if blanks == 0:
        return base in signatures
    if blanks == 1:
        return any("".join(sorted(base + chr(65 + i))) in signatures for i in range(26))
    if blanks == 2:
        return any(
            "".join(sorted(base + chr(65 + i) + chr(65 + j))) in signatures
            for i in range(26) for j in range(i, 26)
        )
    return False


def choose_bingo_afterstate(view, baseline, seed: int, lex: Lexicon,
                            signatures: set[str]) -> tuple[object, dict]:
    if baseline.kind != "play" or not (1 <= view.bag_count <= 14):
        return baseline, {"eligible": False, "changed": False, "estimated_probability": None}
    legal = native_list_plays(view.board, view.rack, lex)
    if not legal:
        return baseline, {"eligible": False, "changed": False, "estimated_probability": None}
    baseline_eq = equity(view.board, view.rack, baseline, lexicon_name="NWL23")
    ranked = sorted(
        [(equity(view.board, view.rack, move, lexicon_name="NWL23"), move) for move in legal],
        key=lambda x: (x[0], x[1].score, tie_key(x[1])), reverse=True,
    )[:8]
    candidates = [(value, move) for value, move in ranked if value + 1e-9 >= baseline_eq]
    baseline_id = action_id(view.board, baseline)
    if all(action_id(view.board, move) != baseline_id for _, move in candidates):
        candidates.append((baseline_eq, baseline))
    candidates.sort(key=lambda x: (x[0], x[1].score, tie_key(x[1])), reverse=True)
    ids = [action_id(view.board, move) for _, move in candidates]
    if len(set(ids)) != len(ids):
        raise RuntimeError("duplicate M1430 candidate action")

    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    if len(unseen) != int(view.opponent_rack_size) + int(view.bag_count):
        raise RuntimeError("public unseen inventory mismatch")
    leaves, placements = {}, {}
    for _, move in candidates:
        mid = action_id(view.board, move)
        leaves[mid] = remaining_letters(view.rack, move.placements)
        placements[mid] = len(move.placements)
    counts = {mid: 0 for mid in ids}
    seed_material = f"{seed}:{view.player}:{view.bag_count}:{baseline_id}:{''.join(t.token() for t in view.rack)}"
    rng = random.Random(int.from_bytes(hashlib.sha256(seed_material.encode()).digest()[:8], "little"))
    for _ in range(POLICY_WORLDS):
        world = unseen.copy()
        rng.shuffle(world)
        bag = world[int(view.opponent_rack_size):]
        for mid in ids:
            draw_n = min(placements[mid], len(bag))
            if anagram_bingo(leaves[mid] + bag[:draw_n], signatures):
                counts[mid] += 1
    base_rate = counts[baseline_id] / POLICY_WORLDS
    best_id = baseline_id
    best_count = counts[baseline_id]
    # Candidate list is equity-ranked, so retaining the first tie is deterministic.
    for _, move in candidates:
        mid = action_id(view.board, move)
        if counts[mid] > best_count:
            best_id, best_count = mid, counts[mid]
    chosen = next(move for _, move in candidates if action_id(view.board, move) == best_id)
    return chosen, {
        "eligible": True,
        "changed": best_id != baseline_id,
        "estimated_probability": best_count / POLICY_WORLDS,
        "baseline_probability": base_rate,
        "static_equity_delta": next(v for v, m in candidates if action_id(view.board, m) == best_id) - baseline_eq,
        "candidate_count": len(candidates),
    }


def baseline_pick(ranked: list[tuple[float, object]], style: int, rng: random.Random):
    pool = [move for _, move in ranked[:min(STYLE_COUNTS[style], len(ranked))]]
    if style == 0 or len(pool) == 1:
        return pool[0]
    weights = [1.0 / (i + 1) ** (0.65 + 0.25 * style) for i in range(len(pool))]
    return rng.choices(pool, weights=weights, k=1)[0]


def continuation_move(game: Game, lex: Lexicon, style: int, rng: random.Random):
    view = game.public_view()
    ranked = native_topk_static_equity(view.board, view.rack, lex, k=8)
    if ranked:
        return baseline_pick(ranked, style, rng)
    exchanges = generate_exchanges(view.rack, view.bag_count)
    return exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()


def root_hash(game: Game) -> str:
    view = game.public_view()
    payload = {
        "board": [[None if t is None else t.token() for t in row] for row in view.board.grid],
        "rack": sorted(t.token() for t in view.rack),
        "unseen": sorted((str(k), int(v)) for k, v in view.unseen.items()),
        "scores": list(view.scores), "player": int(view.player),
        "bag": int(view.bag_count), "opponent_rack_size": int(view.opponent_rack_size),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def make_root(seed: int, lex: Lexicon, signatures: set[str]) -> dict:
    style = (seed - START) % 3
    prefix_rng = random.Random(seed ^ M1379_RNG_XOR)
    game = Game.new(lex, seed=seed)
    for ply in range(180):
        view = game.public_view()
        if ply >= 12 and 1 <= view.bag_count <= 14:
            agent = SearchAgent(
                seed=seed ^ 0x4D31343330, candidates=6, trials=4, rollout_depth=1,
                exact_endgame=True, exact_endgame_tile_threshold=6,
                total_decision_deadline_ms=DECISION_MS,
                search_decision_deadline_reserve_ms=20.0,
                candidate_pool="equity", reject_score_sacrifice_override=False,
            )
            started = time.perf_counter()
            baseline = agent.choose(view)
            baseline_ms = (time.perf_counter() - started) * 1000.0
            if baseline is None or baseline_ms > DECISION_MS + 50.0:
                raise RuntimeError(f"SearchAgent invalid/over-cap at seed {seed}: {baseline_ms:.2f}ms")
            selected, policy_meta = choose_bingo_afterstate(view, baseline, seed ^ ply, lex, signatures)
            return {
                "seed": seed, "ply": ply, "style": style, "actor": int(view.player),
                "root_hash": root_hash(game), "bag": int(view.bag_count),
                "baseline": baseline, "candidate": selected, "policy_meta": policy_meta,
                "baseline_ms": baseline_ms, "game": game,
                "continuation_rng_state": prefix_rng.getstate(),
            }
        ranked = native_topk_static_equity(view.board, view.rack, lex, k=8)
        if ranked:
            game.apply(baseline_pick(ranked, style, prefix_rng))
        else:
            exchanges = generate_exchanges(view.rack, view.bag_count)
            game.apply(exchanges[prefix_rng.randrange(len(exchanges))] if exchanges else pass_move())
        if game.over:
            break
    raise RuntimeError(f"no eligible bag-1..14 root for seed {seed}")


def finish(game: Game, root_ply: int, style: int, rng_state, lex: Lexicon) -> list[int]:
    rng = random.Random()
    rng.setstate(rng_state)
    for _ply in range(root_ply + 1, 181):
        if game.over:
            break
        game.apply(continuation_move(game, lex, style, rng))
    if not game.over:
        raise RuntimeError("continuation exceeded 180 plies")
    return [int(x) for x in game.scores]


def match_points(margin: int) -> float:
    return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-only", action="store_true")
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file():
        raise FileNotFoundError(PREREG)
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    signatures = {"".join(sorted(word)) for word in lex.words if len(word) == 7}
    smoke = make_root(SMOKE_SEED, lex, signatures)
    smoke_game = copy_game(smoke["game"], lex)
    smoke_game.apply(smoke["baseline"])
    finish(smoke_game, smoke["ply"], smoke["style"], smoke["continuation_rng_state"], lex)
    if smoke["policy_meta"]["changed"]:
        smoke_candidate_game = copy_game(smoke["game"], lex)
        smoke_candidate_game.apply(smoke["candidate"])
        finish(smoke_candidate_game, smoke["ply"], smoke["style"], smoke["continuation_rng_state"], lex)
        candidate_terminal = bool(smoke_candidate_game.over)
    else:
        candidate_terminal = bool(smoke_game.over)
    smoke_out = {"experiment": "M1430", "stage": "smoke_complete", "seed": SMOKE_SEED,
                 "root_hash": smoke["root_hash"], "policy_meta": smoke["policy_meta"],
                 "baseline_terminal": bool(smoke_game.over), "candidate_terminal": candidate_terminal,
                 "score_outcomes_opened": False}
    (EXP / "M1430_smoke.json").write_text(json.dumps(smoke_out, indent=2) + "\n", encoding="utf-8")
    if args.smoke_only:
        print(json.dumps(smoke_out, indent=2))
        return
    if args.preflight_only:
        pilots = [make_root(143099800 + i, lex, signatures) for i in range(12)]
        preflight = {
            "experiment": "M1430", "stage": "activation_preflight_only",
            "seeds": [143099800, 143099811], "roots": len(pilots),
            "changed": sum(r["policy_meta"]["changed"] for r in pilots),
            "eligible_candidate_counts": [r["policy_meta"]["candidate_count"] for r in pilots],
            "outcomes_opened": False,
        }
        (EXP / "M1430_preflight.json").write_text(json.dumps(preflight, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(preflight, indent=2))
        return

    roots = [make_root(START + i, lex, signatures) for i in range(N)]
    locks = []
    for r in roots:
        board = r["game"].public_view().board
        locks.append({
            "seed": r["seed"], "ply": r["ply"], "style": r["style"], "actor": r["actor"],
            "root_hash": r["root_hash"], "bag": r["bag"],
            "baseline_action": action_id(board, r["baseline"]),
            "candidate_action": action_id(board, r["candidate"]),
            "changed": r["policy_meta"]["changed"], "policy_meta": r["policy_meta"],
            "baseline_decision_ms": r["baseline_ms"],
        })
    lock_payload = {"experiment": "M1430", "stage": "all_actions_locked_before_terminal_outcomes",
                    "preregistration": "M1430_preendgame_bingo_afterstate_preregistration.md", "roots": locks}
    LOCK.write_text(json.dumps(lock_payload, indent=2) + "\n", encoding="utf-8")

    rows = []
    with PROGRESS.open("w", encoding="utf-8", newline="\n") as progress:
        for r in roots:
            base_game = copy_game(r["game"], lex)
            cand_game = copy_game(r["game"], lex)
            base_game.apply(r["baseline"])
            if r["baseline"] == r["candidate"]:
                base_scores = finish(base_game, r["ply"], r["style"], r["continuation_rng_state"], lex)
                cand_scores = base_scores
            else:
                cand_game.apply(r["candidate"])
                base_scores = finish(base_game, r["ply"], r["style"], r["continuation_rng_state"], lex)
                cand_scores = finish(cand_game, r["ply"], r["style"], r["continuation_rng_state"], lex)
            base_margin = base_scores[r["actor"]] - base_scores[1-r["actor"]]
            cand_margin = cand_scores[r["actor"]] - cand_scores[1-r["actor"]]
            row = {
                "seed": r["seed"], "baseline_margin": base_margin, "candidate_margin": cand_margin,
                "baseline_mp": match_points(base_margin), "candidate_mp": match_points(cand_margin),
                "mp_delta": match_points(cand_margin) - match_points(base_margin),
                "spread_delta": cand_margin - base_margin,
                "changed": r["policy_meta"]["changed"],
            }
            rows.append(row)
            progress.write(json.dumps(row, allow_nan=False) + "\n")
            progress.flush()

    deltas = [r["mp_delta"] for r in rows]
    rng = random.Random(BOOTSTRAP_SEED)
    boots = sorted(sum(rng.choice(deltas) for _ in deltas) / len(deltas) for _ in range(20000))
    ci = [boots[int(0.025 * (len(boots) - 1))], boots[int(0.975 * (len(boots) - 1))]]
    baseline_wdl = [sum(r["baseline_margin"] > 0 for r in rows), sum(r["baseline_margin"] == 0 for r in rows), sum(r["baseline_margin"] < 0 for r in rows)]
    candidate_wdl = [sum(r["candidate_margin"] > 0 for r in rows), sum(r["candidate_margin"] == 0 for r in rows), sum(r["candidate_margin"] < 0 for r in rows)]
    result = {
        "experiment": "M1430", "stage": "paired_terminal_complete",
        "preregistration": "M1430_preendgame_bingo_afterstate_preregistration.md",
        "smoke": smoke_out, "roots": len(rows), "changed": sum(r["changed"] for r in rows),
        "baseline_wdl": baseline_wdl, "candidate_wdl": candidate_wdl,
        "mean_mp_delta": sum(deltas) / len(deltas), "cluster_bootstrap_ci95": ci,
        "mean_spread_delta": statistics.mean(r["spread_delta"] for r in rows),
        "registered_gate": {
            "changed_at_least_8": sum(r["changed"] for r in rows) >= 8,
            "mean_mp_at_least_0_05": sum(deltas) / len(deltas) >= 0.05,
            "ci_lower_above_zero": ci[0] > 0,
            "mean_spread_nonnegative": statistics.mean(r["spread_delta"] for r in rows) >= 0,
        },
        "strength_inference_permitted": False,
        "rows": rows,
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
