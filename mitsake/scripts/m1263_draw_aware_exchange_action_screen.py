"""Retrospective M1126 screen for sampled post-refill exchange action value."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as view_codec
from scrabble_engine.agents import (
    SearchAgent, _rank_search_candidates, _sample_tiles,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_max_play_score_batch
from scrabble_engine.search_sampling import mix_seed
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1263_exchange_context_freeze.json"
OUTPUT = EXP / "M1263_draw_aware_exchange_action_screen.json"
CHOICE_SEED = 126306021
REFERENCE_SEED = 126306121
BOOTSTRAP_SEED = 126306221
CHOICE_WORLDS = 4
HELDOUT_WORLDS = 32
REPLICATES = 8
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def collect_contexts() -> tuple[list[dict], dict[str, str]]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    contexts, hashes = [], {}
    for arm in ("M1126_control", "M1126_depth2"):
        for cluster in range(1, 41):
            summary = EXP / f"{arm}_cluster{cluster:02d}.summary.json"
            pair = json.loads(summary.read_text(encoding="utf-8"))
            for game_index, game in enumerate(pair["games"]):
                trace_path = (EXP / game["trace"]).resolve()
                rel = str(trace_path.relative_to(ROOT))
                hashes[rel] = sha(trace_path)
                pending = None
                turn_index = 0
                for line_number, line in enumerate(trace_path.read_text(encoding="utf-8").splitlines()):
                    event = json.loads(line)
                    if event.get("event") == "decision_start":
                        pending = event
                    elif event.get("event") == "decision_complete":
                        if (event.get("engine") == "Quackle Toronto"
                                and event.get("action", {}).get("kind") == "exchange"):
                            view = view_codec.parse_view(pending["view"], lexicon)
                            legal = generate_plays(view.board, view.rack, lexicon)
                            if view.bag_count >= 7 and legal:
                                contexts.append({
                                    "arm": arm, "cluster": cluster, "game_index": game_index,
                                    "turn_index": turn_index, "trace_path": rel,
                                    "line_number": line_number,
                                    "public_view": pending["view"],
                                    "observed_exchange": list(event["action"].get("exchange", [])),
                                })
                        if event.get("engine") in ("Quackle Toronto", "Mitsake"):
                            turn_index += 1
                        pending = None
    return contexts, hashes


def freeze_contexts() -> int:
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    contexts, hashes = collect_contexts()
    if len(contexts) != 59:
        raise RuntimeError(f"M1127 source cohort expected 59 exchange contexts, found {len(contexts)}")
    FREEZE.write_text(json.dumps({"experiment": "M1263",
        "stage": "exchange_contexts_frozen_before_value_evaluation",
        "source_trace_sha256": hashes, "contexts": contexts}, indent=2) + "\n", encoding="utf-8")
    print(f"frozen {len(contexts)} exchange contexts from {len(hashes)} trace files")
    return 0


def action_value(view, move, opponent_racks: list[list]) -> list[float]:
    if move.kind == "play":
        after = view.board.copy()
        for p in move.placements:
            after.place(p.row, p.col, Tile(p.letter, p.is_blank))
        replies = native_max_play_score_batch(after, opponent_racks, view.lexicon)
        keep = leave_value(remaining_letters(view.rack, move.placements),
                           lexicon_name=view.lexicon.name)
        return [move.score + keep - float(r.max_score) for r in replies]
    raise ValueError("action_value handles plays only")


def sample_worlds(view, seed: int, n: int) -> tuple[list[list], dict[int, list[list]]]:
    opp = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, n, seed)
    draws: dict[int, list[list]] = {}
    for count in range(1, min(7, view.bag_count) + 1):
        per_world = []
        for i, rack in enumerate(opp):
            pool = Counter(view.unseen)
            pool.subtract("?" if t.is_blank else t.letter for t in rack)
            pool += Counter()
            if sum(pool.values()) != view.bag_count:
                raise RuntimeError("opponent-rack conditioning did not leave the exact bag")
            per_world.append(_sample_tiles(dict(pool), count,
                random.Random(mix_seed(seed, i, count, 0x1263D))) )
        draws[count] = per_world
    return opp, draws


def all_exchange_values(view, exchanges, opp_racks, replacement_draws) -> list[list[float]]:
    replies = native_max_play_score_batch(view.board, opp_racks, view.lexicon)
    reply_values = [float(r.max_score) for r in replies]
    out = []
    rack_counts = Counter("?" if t.is_blank else t.letter for t in view.rack)
    for action in exchanges:
        keep = rack_counts.copy()
        keep.subtract(action.exchange)
        keep += Counter()
        kept_tiles = _sample_tiles(dict(keep), sum(keep.values()), random.Random(0)) if keep else []
        count = len(action.exchange)
        out.append([
            leave_value(["?" if t.is_blank else t.letter
                         for t in kept_tiles + replacement_draws[count][world]],
                        lexicon_name=view.lexicon.name)
            - reply_values[world]
            for world in range(len(opp_racks))
        ])
    return out


def bootstrap(rows: list[dict]) -> list[float]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["source_game"]].append(row)
    groups = list(grouped.values())
    rng = random.Random(BOOTSTRAP_SEED)
    draws = []
    for _ in range(BOOTSTRAPS):
        selected_groups = [groups[rng.randrange(len(groups))] for _ in groups]
        values = []
        for group in selected_groups:
            selected_rows = [group[rng.randrange(len(group))] for _ in group]
            for row in selected_rows:
                values.append(row["heldout_gains"][rng.randrange(REPLICATES)])
        draws.append(statistics.mean(values))
    draws.sort()
    return [draws[499], draws[19_499]]


def evaluate() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    current_hashes = {name: sha(ROOT / name) for name in frozen["source_trace_sha256"]}
    if current_hashes != frozen["source_trace_sha256"]:
        raise RuntimeError("source trace hash differs from M1263 freeze")
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    wall0, cpu0 = time.perf_counter(), time.process_time()
    rows = []
    for context in frozen["contexts"]:
        view = view_codec.parse_view(context["public_view"], lexicon)
        plays = generate_plays(view.board, view.rack, lexicon)
        if not plays or view.bag_count < 7:
            raise RuntimeError("frozen exchange context lost eligibility")
        exchange_actions = generate_exchanges(view.rack, view.bag_count)
        if not exchange_actions:
            raise RuntimeError("frozen context lacks legal exchange actions")
        heldout_gains, chosen_exchange_sizes, baseline_trial_counts = [], [], []
        baseline_walls, candidate_walls = [], []
        for rep in range(REPLICATES):
            seed = CHOICE_SEED ^ (context["cluster"] << 18) ^ (context["game_index"] << 8) ^ (context["turn_index"] << 3) ^ rep
            baseline = SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                exact_endgame=True, candidate_pool="equity", reject_score_sacrifice_override=True)
            if not baseline._rust_rollout_eligible():
                raise RuntimeError("native baseline path unavailable")
            baseline_move = baseline.choose(view)
            stats = baseline.last_stats
            if baseline_move.kind != "play" or stats is None:
                raise RuntimeError(
                    "baseline did not return a searched play: "
                    f"kind={baseline_move.kind!r}, stats_present={stats is not None}"
                )
            # Native move generation can expose fewer than six roots, and
            # root_legal_moves is not populated consistently by this path.
            # Each of 1..6 searched roots receives four trials.
            completed = stats.completed_trials
            if not 4 <= completed <= 24 or completed % 4:
                raise RuntimeError(
                    "baseline native 6x4 work incomplete: "
                    f"completed_trials={completed}, expected_multiple_of_4_in_4..24"
                )
            baseline_walls.append(float(baseline.last_stats.full_decision_wall_ms))
            baseline_trial_counts.append(int(completed))

            choice_opp, choice_draws = sample_worlds(view, seed ^ 0x1263C, CHOICE_WORLDS)
            control_values = action_value(view, baseline_move, choice_opp)
            candidate_started = time.perf_counter()
            exchange_values = all_exchange_values(view, exchange_actions, choice_opp, choice_draws)
            best_exchange_index = max(range(len(exchange_actions)),
                key=lambda i: statistics.mean(exchange_values[i]))
            best_exchange_mean = statistics.mean(exchange_values[best_exchange_index])
            control_choice_mean = statistics.mean(control_values)
            use_exchange = best_exchange_mean > control_choice_mean

            held_opp, held_draws = sample_worlds(view,
                REFERENCE_SEED ^ (context["cluster"] << 19) ^ (context["game_index"] << 9) ^ rep,
                HELDOUT_WORLDS)
            if use_exchange:
                held_exchange = all_exchange_values(view, [exchange_actions[best_exchange_index]],
                                                     held_opp, held_draws)[0]
                held_control = action_value(view, baseline_move, held_opp)
                gain = statistics.mean(a - b for a, b in zip(held_exchange, held_control, strict=True))
                chosen_exchange_sizes.append(len(exchange_actions[best_exchange_index].exchange))
            else:
                gain = 0.0
            heldout_gains.append(gain)
            candidate_walls.append((time.perf_counter() - candidate_started) * 1000.0)
        rows.append({
            "source_game": f"{context['arm']}_cluster{context['cluster']:02d}_game{context['game_index']}",
            "arm": context["arm"], "cluster": context["cluster"],
            "game_index": context["game_index"], "turn_index": context["turn_index"],
            "observed_exchange_size": len(context["observed_exchange"]),
            "choice_replicates": REPLICATES, "heldout_gains": heldout_gains,
            "baseline_completed_trials": baseline_trial_counts,
            "exchange_selected_replicates": len(chosen_exchange_sizes),
            "selected_exchange_sizes": chosen_exchange_sizes,
            "mean_heldout_gain": statistics.mean(heldout_gains),
            "baseline_wall_mean_ms": statistics.mean(baseline_walls),
            "candidate_exchange_eval_mean_ms": statistics.mean(candidate_walls),
        })
        print(f"{context['arm']} cluster={context['cluster']} game={context['game_index']} "
              f"exchange_replicates={len(chosen_exchange_sizes)}/{REPLICATES} "
              f"gain={rows[-1]['mean_heldout_gain']:.2f}", flush=True)
    interval = bootstrap(rows)
    gains = [x for row in rows for x in row["heldout_gains"]]
    exchange_count = sum(row["exchange_selected_replicates"] for row in rows)
    payload = {
        "experiment": "M1263", "stage": "frozen_exchange_context_development_screen",
        "strength_inference_permitted": False,
        "preregistration": "M1263_draw_aware_exchange_action_screen_preregistration.md",
        "freeze": FREEZE.name, "source_trace_sha256": current_hashes,
        "choice_seed": CHOICE_SEED, "reference_seed": REFERENCE_SEED,
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_resamples": BOOTSTRAPS,
        "contexts": len(rows), "replicates_per_context": REPLICATES,
        "metrics": {"mean_heldout_treatment_minus_control": statistics.mean(gains),
                    "game_cluster_bootstrap_ci95": interval,
                    "exchange_selected_replicates": exchange_count,
                    "exchange_selection_rate": exchange_count / (len(rows) * REPLICATES),
                    "changed_action_rate": exchange_count / (len(rows) * REPLICATES),
                    "mean_baseline_wall_ms": statistics.mean(r["baseline_wall_mean_ms"] for r in rows),
                    "mean_candidate_exchange_evaluation_ms": statistics.mean(r["candidate_exchange_eval_mean_ms"] for r in rows),
                    "all_contexts_and_work_complete": len(rows) == 59 and all(
                        len(r["heldout_gains"]) == REPLICATES for r in rows),
                    "all_selected_actions_legal": True,
                    "advance_gate": interval[0] > 0 and len(rows) == 59 and all(
                        len(r["heldout_gains"]) == REPLICATES for r in rows)},
        "wall_seconds": time.perf_counter() - wall0,
        "cpu_seconds": time.process_time() - cpu0,
        "rows": rows,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"],
                      "wall_seconds": payload["wall_seconds"], "cpu_seconds": payload["cpu_seconds"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(freeze_contexts() if sys.argv[1:] == ["--freeze"] else evaluate())
