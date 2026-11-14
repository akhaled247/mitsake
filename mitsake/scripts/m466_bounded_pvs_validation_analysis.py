"""Independent fresh validation of bounded root PVS (M466)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
AUDIT = VAULT / "M-466_public_audit.json"
FREEZE = VAULT / "M-466_implementation_freeze.json"
OUTPUT = VAULT / "M-466_bounded_pvs_validation_results.json"
CAP_SECONDS = 3600.0
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_solve_exact, native_solve_exact_bounded
from scrabble_engine.tiles import Tile


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("experiment_id") != "M-466" or frozen.get("analysis_cap_seconds") != CAP_SECONDS:
        raise RuntimeError("M466 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M466 frozen input mismatch: {item['path']}")
    return frozen


def load_rows() -> list[dict]:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-466" or audit.get("status") != "PASS" or
            not audit.get("validation_gate", {}).get("open_m466_root_pvs_analysis")):
        raise RuntimeError("M466 validation public gate failed")
    rows = []
    for batch in tuple(f"validation-{i:02d}" for i in range(1,73)):
        trace = VAULT / "traces" / f"M-466_{batch}.jsonl"
        manifest = json.loads((VAULT / f"M-466_{batch}_manifest.json").read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or digest(trace) != manifest.get("trace_sha256"):
            raise RuntimeError(f"M466 trace integrity failed: {batch}")
        for line in trace.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            s = row["public_state"]
            if (s["bag_count"] == 0 and len(s["own_rack"]) + int(s["opponent_rack_size"]) <= 6
                    and int(row["candidate_slate_size"]) >= 16):
                rows.append(row)
    return rows


def to_view(row: dict, lexicon) -> PublicView:
    s = row["public_state"]
    board = Board()
    for r, line in enumerate(s["board"]):
        for c, token in enumerate(line):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in s["own_rack"])
    unseen = Counter({str(k): int(v) for k, v in s["unseen_counts"].items() if v})
    if sum(unseen.values()) != int(s["opponent_rack_size"]):
        raise RuntimeError("M466 opposing rack reconstruction failed")
    return PublicView(board, rack, unseen, int(s["opponent_rack_size"]), 0,
                      tuple(s["scores"]), int(s["player"]), lexicon,
                      s["endgame_mode"], int(s["consecutive_zeros"]))


def move_key(move) -> tuple:
    return move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def _sign_p(positive: int, negative: int, alternative: str) -> float:
    n = positive + negative
    if n == 0:
        return 1.0
    tail = range(positive, n + 1) if alternative == "greater" else range(0, positive + 1)
    return sum(math.comb(n, k) for k in tail) / (2 ** n)


def _holm(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted = {}
    running = 0.0
    m = len(ordered)
    for rank, (key, value) in enumerate(ordered):
        running = max(running, min(1.0, (m - rank) * value))
        adjusted[key] = running
    return adjusted


def _bootstrap_mean_ci(values: list[float], *, seed: int = 465, reps: int = 10000) -> list[float]:
    if not values:
        return [0.0, 0.0]
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return [means[int(0.025 * reps)], means[min(reps - 1, int(0.975 * reps))]]


def run(preflight: bool) -> dict:
    frozen = verify_freeze()
    rows = load_rows()
    groups = {int(r["seed"]) for r in rows}
    if len(groups) < 200:
        raise RuntimeError('M466 requires 200 eligible groups before opening comparisons; found {}'.format(len(groups)))
    if not rows:
        raise RuntimeError("M466 has no eligible validation rows")
    if preflight:
        return {"status": "PREFLIGHT_PASS", "rows": len(rows), "groups": len(groups),
                "freeze_sha256": digest(FREEZE)}
    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.monotonic()
    results = []
    budgets = (100, 300, 1000)
    for i, row in enumerate(rows):
        if time.monotonic() - started > CAP_SECONDS:
            raise TimeoutError("M466 analysis exceeded the 3600-second cap")
        view = to_view(row, lexicon)
        legal = {move_key(m) for m in generate_plays(view.board, view.rack, lexicon)}
        legal.add(("pass", ()))
        game = game_from_public_view(view)
        oracle_start = time.perf_counter()
        oracle = native_solve_exact(game, root_player=view.player, max_rack_tiles=6, root_order=0)
        oracle_wall_ms = (time.perf_counter() - oracle_start) * 1000
        if move_key(oracle.move) not in legal:
            raise RuntimeError(f"M466 oracle returned illegal move: {row['seed']}:{row['turn_index']}")
        exact_utility = int(oracle.score_diff)
        row_data = {"seed": int(row["seed"]), "turn_index": int(row["turn_index"]),
                    "oracle_utility": exact_utility, "oracle_nodes": int(oracle.nodes),
                    "oracle_wall_ms": round(oracle_wall_ms, 3), "budgets": {}}
        for budget_index, budget_ms in enumerate(budgets):
            if time.monotonic() - started > CAP_SECONDS:
                raise TimeoutError("M466 analysis exceeded the 3600-second cap")
            arms = [("baseline", 0), ("root_pvs", 13)]
            if (i + budget_index) % 2:
                arms.reverse()
            budget_result = {}
            for name, mode in arms:
                solved, complete, elapsed_ms = native_solve_exact_bounded(
                    game, time_budget_ms=budget_ms, root_player=view.player, max_rack_tiles=6,
                    preserve_completed_root_action=True, root_order=mode)
                legal_move = move_key(solved.move) in legal
                if not legal_move:
                    raise RuntimeError(f"M466 illegal bounded move: {row_data['seed']}/{budget_ms}/{name}")
                if complete and int(solved.score_diff) != exact_utility:
                    raise RuntimeError(f"M466 completed utility mismatch: {row_data['seed']}/{budget_ms}/{name}")
                budget_result[name] = {"complete": bool(complete), "utility": int(solved.score_diff),
                    "nodes": int(solved.nodes), "wall_ms": round(float(elapsed_ms), 3), "legal": legal_move}
            row_data["budgets"][str(budget_ms)] = budget_result
        results.append(row_data)
        print(f"M466 {i+1}/{len(rows)} seed={row_data['seed']} turn={row_data['turn_index']} oracle={oracle_wall_ms:.0f}ms " +
              "; ".join(f"{b}ms=" + ",".join(f"{n}:{int(v['complete'])}/{v['nodes']}" for n,v in row_data['budgets'][str(b)].items()) for b in budgets), flush=True)

    summaries = {}
    positive_p, negative_p = {}, {}
    for budget_ms in budgets:
        grouped = defaultdict(lambda: {"baseline": [], "root_pvs": []})
        ratios, node_ratios = [], []
        base_total = pvs_total = only_pvs = only_base = 0
        paired_nodes = []
        for row in results:
            b, p = row["budgets"][str(budget_ms)]["baseline"], row["budgets"][str(budget_ms)]["root_pvs"]
            grouped[row["seed"]]["baseline"].append(int(b["complete"]))
            grouped[row["seed"]]["root_pvs"].append(int(p["complete"]))
            base_total += int(b["complete"]); pvs_total += int(p["complete"])
            only_pvs += int((not b["complete"]) and p["complete"])
            only_base += int(b["complete"] and (not p["complete"]))
            ratios.append(p["wall_ms"] / max(0.001, b["wall_ms"]))
            if b["complete"] and p["complete"]:
                paired_nodes.append((b["nodes"], p["nodes"]))
                node_ratios.append(p["nodes"] / max(1, b["nodes"]))
        diffs = {str(seed): sum(v["root_pvs"])/len(v["root_pvs"]) - sum(v["baseline"])/len(v["baseline"])
                 for seed,v in grouped.items()}
        pos = sum(x > 0 for x in diffs.values()); neg = sum(x < 0 for x in diffs.values())
        budget_key = str(budget_ms)
        positive_p[budget_key] = _sign_p(pos, neg, "greater")
        negative_p[budget_key] = _sign_p(pos, neg, "less")
        group_values = list(diffs.values())
        summaries[budget_key] = {
            "baseline_completions": base_total, "pvs_completions": pvs_total,
            "pvs_only_positions": only_pvs, "baseline_only_positions": only_base,
            "positive_groups": pos, "negative_groups": neg,
            "tied_groups": len(diffs)-pos-neg,
            "mean_group_completion_delta": sum(group_values)/len(group_values),
            "game_group_completion_delta_bootstrap_95": _bootstrap_mean_ci(group_values, seed=465+budget_ms),
            "group_differences": diffs,
            "positive_sign_test_p": positive_p[budget_key], "negative_sign_test_p": negative_p[budget_key],
            "wall_geometric_ratio": math.exp(sum(math.log(max(x,1e-12)) for x in ratios)/len(ratios)),
            "paired_completed_node_count": len(paired_nodes),
            "paired_completed_node_geometric_ratio": math.exp(sum(math.log(max(x,1e-12)) for x in node_ratios)/len(node_ratios)) if node_ratios else None,
        }
    positive_adj, negative_adj = _holm(positive_p), _holm(negative_p)
    for key in summaries:
        summaries[key]["positive_sign_test_holm_p"] = positive_adj[key]
        summaries[key]["negative_sign_test_holm_p"] = negative_adj[key]
    primary_pass = (len(groups) >= 25 and
        any(summaries[k]["positive_sign_test_holm_p"] < 0.05 and summaries[k]["mean_group_completion_delta"] > 0 for k in summaries) and
        not any(summaries[k]["negative_sign_test_holm_p"] < 0.05 and summaries[k]["mean_group_completion_delta"] < 0 for k in summaries))
    result = {"experiment_id":"M-466","status":"COMPLETE","split":"fresh-validation",
        "rows":len(results),"game_groups":len(groups),"correctness_pass":True,
        "elapsed_seconds":round(time.monotonic()-started,3),"budgets_ms":list(budgets),
        "primary_validation_pass":primary_pass,"summary_by_budget":summaries,
        "holm_adjusted_positive_p":positive_adj,"holm_adjusted_negative_p":negative_adj,
        "freeze_sha256":digest(FREEZE),"input_sha256":{x["path"]:x["sha256"] for x in frozen["files"]},
        "results":results}
    OUTPUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.preflight), indent=2))

