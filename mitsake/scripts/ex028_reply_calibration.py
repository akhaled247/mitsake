"""EX-028: predicted reply reduction vs heuristic true-rack reply.

Mechanism study. Does not call SearchAgent.choose and does not play a match.
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import HeuristicAgent, SearchAgent
from scrabble_engine.game import ENDGAME_DOUBLE, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, notation

EX021 = AI_VAULT_ROOT / "experiments" / "EX-021_disagreement_audit_2026-10-13.json"
EX026 = AI_VAULT_ROOT / "experiments" / "EX-026_decision_component_replay_2026-10-13.json"
OUT = AI_VAULT_ROOT / "experiments" / "EX-028_reply_calibration_2026-10-14.json"
LEXICON = ROOT / "lexicons" / "enable1.txt"

EXPECTED_PRIMARY = 37
EXPECTED_BY_GAME = (11, 9, 8, 9)
MIN_INCLUDED = 30
BOOTSTRAP_SEED = 20261410
BOOTSTRAP_DRAWS = 10000
UNDEFINED_CAP = 0.20
WALL_CAP_SECONDS = 1200.0


def average_ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda index: values[index])
    ranks = [0.0] * len(values)
    cursor = 0
    while cursor < len(values):
        end = cursor
        while end + 1 < len(values) and values[order[end + 1]] == values[order[cursor]]:
            end += 1
        average = (cursor + 1 + end + 1) / 2.0
        for slot in range(cursor, end + 1):
            ranks[order[slot]] = average
        cursor = end + 1
    return ranks


def pearson(xs: list[float], ys: list[float]) -> float | None:
    count = len(xs)
    if count == 0 or count != len(ys):
        return None
    mean_x = sum(xs) / count
    mean_y = sum(ys) / count
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    scale_x = sum((x - mean_x) ** 2 for x in xs) ** 0.5
    scale_y = sum((y - mean_y) ** 2 for y in ys) ** 0.5
    if scale_x == 0.0 or scale_y == 0.0:
        return None
    return numerator / (scale_x * scale_y)


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    return pearson(average_ranks(xs), average_ranks(ys))


def interpolated_percentile(sorted_values: list[float], probability: float) -> float:
    if not sorted_values:
        raise ValueError("empty percentile input")
    if len(sorted_values) == 1:
        return sorted_values[0]
    position = (len(sorted_values) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = position - lower
    return sorted_values[lower] * (1.0 - weight) + sorted_values[upper] * weight


def cluster_bootstrap(
    rows: list[dict],
    x_key: str,
    y_key: str,
    *,
    seed: int = BOOTSTRAP_SEED,
    draws: int = BOOTSTRAP_DRAWS,
) -> dict:
    by_game: dict[int, list[dict]] = {}
    for row in rows:
        by_game.setdefault(int(row["game"]), []).append(row)
    games = sorted(by_game)
    rng = random.Random(seed)
    defined: list[float] = []
    undefined = 0
    for _ in range(draws):
        pooled: list[dict] = []
        for game in rng.choices(games, k=len(games)):
            pooled.extend(by_game[game])
        coefficient = spearman(
            [float(row[x_key]) for row in pooled],
            [float(row[y_key]) for row in pooled],
        )
        if coefficient is None:
            undefined += 1
        else:
            defined.append(coefficient)
    fraction = undefined / draws
    interval = None
    if defined and fraction <= UNDEFINED_CAP:
        ordered = sorted(defined)
        interval = [
            interpolated_percentile(ordered, 0.025),
            interpolated_percentile(ordered, 0.975),
        ]
    return {
        "draws": draws,
        "seed": seed,
        "defined": len(defined),
        "undefined": undefined,
        "undefined_fraction": fraction,
        "ci95": interval,
    }


def decide(coefficient: float | None, bootstrap: dict, included: int) -> str:
    if included < MIN_INCLUDED or coefficient is None:
        return "INCONCLUSIVE" if included >= MIN_INCLUDED else "INVALID"
    if bootstrap["undefined_fraction"] > UNDEFINED_CAP or bootstrap["ci95"] is None:
        return "INCONCLUSIVE"
    if coefficient <= 0:
        return "MECHANISM_FAILED"
    if bootstrap["ci95"][0] > 0:
        return "MECHANISM_SUPPORTED"
    return "INCONCLUSIVE"


def champion_defaults_ok() -> bool:
    agent = SearchAgent()
    return (
        agent.candidates == 6
        and agent.trials == 4
        and agent.exact_endgame is True
        and agent.reply_eval == "max_score"
        and agent.rollout_utility == "legacy"
        and agent.pair_trial_samples is False
        and agent.isolated_trial_sampling is False
        and agent.rollout_depth == 1
        and agent.equity_lead_floor is None
        and agent.equity_reply_flip is False
        and agent.decision_trace is False
    )


def unique_play(board, rack, lexicon, text: str) -> Move | None:
    matches = [move for move in generate_plays(board, rack, lexicon) if notation(board, move) == text]
    if len(matches) != 1:
        return None
    return matches[0]


def notation_score(text: str) -> int:
    return int(text.rsplit(" ", 1)[-1])


def reply_on_branch(game: Game, move: Move, heuristic: HeuristicAgent) -> tuple[int, int] | None:
    branch = Game.from_dict(game.to_dict(), game.lexicon)
    actor = branch.turn
    before = branch.scores[actor]
    branch.apply(move)
    our_score = branch.scores[actor] - before
    if our_score != move.score:
        raise RuntimeError("applied score differs from move.score")
    if branch.over:
        return None
    reply = heuristic.choose(branch.public_view())
    reply_score = reply.score if reply.kind == "play" else 0
    return our_score, reply_score


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run() -> dict:
    started = time.perf_counter()
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    if not champion_defaults_ok():
        raise SystemExit("champion defaults mismatch")
    lexicon = get_cached_lexicon(str(LEXICON))
    if len(lexicon.words) != 168551:
        raise SystemExit(f"lexicon size {len(lexicon.words)}")
    ex021 = json.loads(EX021.read_text(encoding="utf-8"))
    ex026 = json.loads(EX026.read_text(encoding="utf-8"))
    if ex026.get("reproduction") != "exact":
        raise SystemExit("EX-026 reproduction is not exact")
    decisions = {
        (row["game"], row["ply"]): row
        for row in ex026["decisions"]
    }
    heuristic = HeuristicAgent()
    primary: list[dict] = []
    included: list[dict] = []
    invalid_reason = None
    for game_index, recorded in enumerate(ex021["game_rows"]):
        game = Game.new(lexicon, seed=recorded["seed"], endgame_mode=ENDGAME_DOUBLE)
        for row in recorded["rows"]:
            if time.perf_counter() - started > WALL_CAP_SECONDS:
                invalid_reason = "wall_cap"
                break
            view = game.public_view()
            applied_text = row["search"] if row["search_to_move"] else row["heuristic"]
            applied = unique_play(view.board, view.rack, view.lexicon, applied_text)
            if applied is None:
                invalid_reason = f"applied_notation game={game_index} ply={row['ply']}"
                break
            decision = decisions.get((game_index, row["ply"]))
            if (
                decision is not None
                and decision.get("search_to_move") is True
                and decision.get("reply_reduction") is not None
            ):
                if row["search"] == row["equity1"]:
                    invalid_reason = f"override_notation_tie game={game_index} ply={row['ply']}"
                    break
                chosen = unique_play(view.board, view.rack, view.lexicon, row["search"])
                equity_move = unique_play(view.board, view.rack, view.lexicon, row["equity1"])
                if chosen is None or equity_move is None:
                    invalid_reason = f"branch_notation game={game_index} ply={row['ply']}"
                    break
                if chosen.score != notation_score(row["search"]) or equity_move.score != notation_score(row["equity1"]):
                    invalid_reason = f"notation_score game={game_index} ply={row['ply']}"
                    break
                chosen_branch = reply_on_branch(game, chosen, heuristic)
                equity_branch = reply_on_branch(game, equity_move, heuristic)
                record = {
                    "game": game_index,
                    "ply": row["ply"],
                    "predicted_reply_reduction": decision["reply_reduction"],
                    "predicted_mean_utility": decision["component_delta"]["mean_utility"],
                    "chosen": row["search"],
                    "equity": row["equity1"],
                }
                if chosen_branch is None or equity_branch is None:
                    record["status"] = "no_reply"
                else:
                    chosen_score, chosen_reply = chosen_branch
                    equity_score, equity_reply = equity_branch
                    record.update(
                        {
                            "status": "included",
                            "chosen_score": chosen_score,
                            "equity_score": equity_score,
                            "chosen_reply": chosen_reply,
                            "equity_reply": equity_reply,
                            "realized_reply_reduction": equity_reply - chosen_reply,
                            "realized_margin_delta": (chosen_score - chosen_reply) - (equity_score - equity_reply),
                        }
                    )
                    included.append(record)
                primary.append(record)
            game.apply(applied)
        if invalid_reason:
            break
        if game.end_reason != recorded["end_reason"]:
            invalid_reason = f"end_reason game={game_index}"
            break
    counts = [sum(1 for row in primary if row["game"] == index) for index in range(4)]
    if invalid_reason is None and (len(primary) != EXPECTED_PRIMARY or tuple(counts) != EXPECTED_BY_GAME):
        invalid_reason = f"primary_count {len(primary)} {counts}"
    wall = time.perf_counter() - started
    if invalid_reason is None and wall > WALL_CAP_SECONDS:
        invalid_reason = "wall_cap"
    coefficient = None
    utility_coefficient = None
    reply_bootstrap = None
    utility_bootstrap = None
    status = "INVALID"
    if invalid_reason is None:
        coefficient = spearman(
            [row["predicted_reply_reduction"] for row in included],
            [row["realized_reply_reduction"] for row in included],
        )
        utility_coefficient = spearman(
            [row["predicted_mean_utility"] for row in included],
            [row["realized_margin_delta"] for row in included],
        )
        reply_bootstrap = cluster_bootstrap(included, "predicted_reply_reduction", "realized_reply_reduction")
        utility_bootstrap = cluster_bootstrap(included, "predicted_mean_utility", "realized_margin_delta")
        status = decide(coefficient, reply_bootstrap, len(included))
    return {
        "research_artifact": True,
        "label": "EX-028 reply calibration",
        "status": status,
        "invalid_reason": invalid_reason,
        "strength_claim": False,
        "search_choose_calls": 0,
        "primary_rows": len(primary),
        "primary_by_game": counts,
        "included_rows": len(included),
        "no_reply_rows": sum(1 for row in primary if row.get("status") == "no_reply"),
        "spearman_reply": coefficient,
        "reply_bootstrap": reply_bootstrap,
        "spearman_utility_margin": utility_coefficient,
        "utility_bootstrap": utility_bootstrap,
        "wall_seconds": wall,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "lexicon_size": 168551,
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
        "inputs": {
            "ex021_sha256": sha256_file(EX021),
            "ex026_sha256": sha256_file(EX026),
        },
        "rows": primary,
    }


def main() -> None:
    report = run()
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    summary = {
        key: report[key]
        for key in (
            "status",
            "invalid_reason",
            "primary_rows",
            "included_rows",
            "no_reply_rows",
            "spearman_reply",
            "reply_bootstrap",
            "spearman_utility_margin",
            "wall_seconds",
        )
    }
    print(json.dumps(summary, indent=2))
    if report["status"] == "INVALID":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
