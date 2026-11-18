"""M629 action-conditioned posterior over an opponent's one-tile leave."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"

import sys

sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import DISTRIBUTION, Tile, rack_token

TEMPERATURE = 4.0
DEV_SEEDS = list(range(20270733, 20270753))
CONFIRM_SEEDS = list(range(20270753, 20270773))
MIN_COMPLETE_GAMES = 15
MIN_ELIGIBLE_PLAYS = 50
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 629


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def placement_identity(move: Move) -> tuple:
    return tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))


def _logsumexp(values: list[float]) -> float:
    maximum = max(values)
    return maximum + math.log(sum(math.exp(value - maximum) for value in values))


def action_conditioned_leave_posterior(public_view, observed_move: Move, lexicon) -> dict:
    """Compute a leave posterior from public information and the observed play only."""
    if observed_move.kind != "play":
        raise ValueError("M629 posterior requires a play")
    unseen = collections.Counter(public_view.unseen)
    played_tokens = ["?" if p.is_blank else p.letter for p in observed_move.placements]
    for token in played_tokens:
        unseen[token] -= 1
        if unseen[token] < 0:
            raise ValueError("observed play contains a tile absent from public unseen multiset")
    pool_size = sum(unseen.values())
    support = sorted(token for token, count in unseen.items() if count > 0)
    if not support or pool_size <= 0:
        raise ValueError("empty one-tile leave support")

    prior = {token: unseen[token] / pool_size for token in support}
    played_rack = [Tile("?", True) if p.is_blank else Tile(p.letter) for p in observed_move.placements]
    log_likelihoods: dict[str, float] = {}
    candidate_counts: dict[str, int] = {}
    observed_id = placement_identity(observed_move)
    for token in support:
        candidate_rack = tuple(played_rack + [Tile("?", True) if token == "?" else Tile(token)])
        legal = generate_plays(public_view.board, candidate_rack, lexicon)
        matches = [move for move in legal if placement_identity(move) == observed_id]
        if len(matches) != 1:
            raise AssertionError(
                f"candidate leave {token!r} produced {len(matches)} copies of the observed legal play"
            )
        equities = [equity(public_view.board, candidate_rack, move, lexicon_name=lexicon.name) for move in legal]
        observed_equity = equity(
            public_view.board, candidate_rack, matches[0], lexicon_name=lexicon.name
        )
        logits = [value / TEMPERATURE for value in equities]
        log_likelihoods[token] = observed_equity / TEMPERATURE - _logsumexp(logits)
        candidate_counts[token] = len(legal)

    log_unnormalized = {
        token: math.log(prior[token]) + log_likelihoods[token] for token in support
    }
    log_normalizer = _logsumexp(list(log_unnormalized.values()))
    posterior = {token: math.exp(log_unnormalized[token] - log_normalizer) for token in support}
    return {
        "prior": prior,
        "posterior": posterior,
        "observed_log_likelihoods": log_likelihoods,
        "candidate_legal_play_counts": candidate_counts,
        "candidate_pool_size": pool_size,
        "candidate_support_size": len(support),
        "observed_play_identity": observed_id,
    }


def _board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("telemetry board must contain 15 rows of 15 cells")
    board = Board()
    for r, row in enumerate(rows):
        for c, char in enumerate(row):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def _event_move(game: Game, event: dict) -> tuple[Move, Move]:
    kind = event["move_kind"]
    if kind == "play":
        after = _board_from_rows(event["board_after"])
        placements = tuple(
            Placement(r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
            for r in range(15)
            for c in range(15)
            if game.board.grid[r][c] is None and after.grid[r][c] is not None
        )
        public_move = Move(kind="play", placements=placements)
        added = placement_identity(public_move)
        matches = [move for move in generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon)
                   if placement_identity(move) == added]
        if len(matches) != 1:
            raise AssertionError(f"observed move matched {len(matches)} legal plays")
        return matches[0], public_move
    if kind == "exchange":
        notation = event["move_notation"]
        if not notation.startswith("EXCH "):
            raise AssertionError(f"unexpected exchange notation: {notation}")
        letters = tuple(notation[5:])
        move = Move(kind="exchange", exchange=letters)
        return move, move
    if kind == "pass":
        move = Move(kind="pass")
        return move, move
    raise AssertionError(f"unknown move kind: {kind}")


def _audit_event(game: Game, event: dict, game_id: int) -> tuple[Move, dict | None]:
    if game.turn != int(event["player"]):
        raise AssertionError("turn player differs from replay")
    if game.scores != [int(x) for x in event["scores_before"]]:
        raise AssertionError("score differs before replayed turn")
    if len(game.bag) != int(event["bag_count_before"]):
        raise AssertionError("bag count differs before replayed turn")
    if [len(rack) for rack in game.racks] != [int(x) for x in event["rack_sizes_before"]]:
        raise AssertionError("rack sizes differ before replayed turn")
    if ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                for tile in row) for row in game.board.grid] != event["board_before"]:
        raise AssertionError("board differs before replayed turn")

    if event["agent_id"] == "macondo-simming":
        if "acting_rack_before" not in event:
            raise AssertionError("missing Macondo-only rack label")
        actual_rack = "".join(sorted(rack_token(game.racks[game.turn])))
        if "".join(sorted(event["acting_rack_before"])) != actual_rack:
            raise AssertionError("Macondo rack label differs from seed-based replay")

    move, public_move = _event_move(game, event)
    posterior_record = None
    if event["agent_id"] == "macondo-simming" and move.kind == "play":
        played_tokens = ["?" if p.is_blank else p.letter for p in move.placements]
        if len(game.racks[game.turn]) == 7 and len(move.placements) == 6:
            observer = 1 - game.turn
            public_view = game.public_view(observer)
            prediction = action_conditioned_leave_posterior(public_view, public_move, game.lexicon)
            actual_rack_tokens = list(rack_token(game.racks[game.turn]))
            for token in played_tokens:
                actual_rack_tokens.remove(token)
            if len(actual_rack_tokens) != 1:
                raise AssertionError("six-tile move did not leave exactly one physical rack tile")
            posterior_record = {
                "game_id": game_id,
                "seed": int(event["seed"]),
                "turn_index": int(event["turn_index"]),
                "actual_leave": actual_rack_tokens[0],
                "move_score": int(event["move_score"]),
                "posterior": prediction,
            }
    game.apply(move)
    if game.scores != [int(x) for x in event["scores_after"]]:
        raise AssertionError("score differs after replayed turn")
    if len(game.bag) != int(event["bag_count_after"]):
        raise AssertionError("bag count differs after replayed turn")
    if [len(rack) for rack in game.racks] != [int(x) for x in event["rack_sizes_after"]]:
        raise AssertionError("rack sizes differ after replayed turn")
    if game.over != bool(event["game_over"]):
        if not (event["game_over"] and game.over and event.get("end_reason") == "playout"):
            raise AssertionError("terminal state differs after replayed turn")
    game.assert_tile_invariant()
    return move, posterior_record


def _game_score_records(turns_path: Path, expected_seeds: list[int], lexicon) -> tuple[dict, dict]:
    by_game: dict[int, list[dict]] = collections.defaultdict(list)
    for line in turns_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(len(expected_seeds))):
        raise AssertionError("turn stream does not contain exactly the expected game groups")

    game_scores: dict[int, list[float]] = collections.defaultdict(list)
    game_diagnostics: dict[int, list[dict]] = collections.defaultdict(list)
    row_summaries = []
    eligible_count = 0
    for game_id, seed in enumerate(expected_seeds):
        events = by_game[game_id]
        if not events or any(int(event["seed"]) != seed for event in events):
            raise AssertionError("seed mismatch in turn stream")
        game = Game.new(lexicon, seed=seed)
        count = 0
        for event in events:
            _, record = _audit_event(game, event, game_id)
            if record is None:
                continue
            posterior = record["posterior"]
            actual = record["actual_leave"]
            prior_p = posterior["prior"].get(actual, 0.0)
            posterior_p = posterior["posterior"].get(actual, 0.0)
            if prior_p <= 0.0 or posterior_p <= 0.0:
                raise AssertionError("actual leave has zero probability in full candidate support")
            game_scores[game_id].append(math.log(posterior_p) - math.log(prior_p))
            game_diagnostics[game_id].append(
                {
                    "prior_actual_leave_probability": prior_p,
                    "posterior_actual_leave_probability": posterior_p,
                    "prior_entropy_nats": -sum(p * math.log(p) for p in posterior["prior"].values() if p),
                    "posterior_entropy_nats": -sum(
                        p * math.log(p) for p in posterior["posterior"].values() if p
                    ),
                    "candidate_support_size": posterior["candidate_support_size"],
                }
            )
            count += 1
        if not game.over or events[-1].get("game_over") is not True:
            raise AssertionError("game group did not terminate")
        eligible_count += count
        diagnostics = game_diagnostics[game_id]
        row_summaries.append(
            {
                "game_id": game_id,
                "seed": seed,
                "eligible_plays": count,
                "mean_log_score_gain_nats_per_play": (
                    sum(game_scores[game_id]) / count if count else None
                ),
                "mean_prior_actual_leave_probability": (
                    sum(row["prior_actual_leave_probability"] for row in diagnostics) / count if count else None
                ),
                "mean_posterior_actual_leave_probability": (
                    sum(row["posterior_actual_leave_probability"] for row in diagnostics) / count if count else None
                ),
                "mean_prior_entropy_nats": (
                    sum(row["prior_entropy_nats"] for row in diagnostics) / count if count else None
                ),
                "mean_posterior_entropy_nats": (
                    sum(row["posterior_entropy_nats"] for row in diagnostics) / count if count else None
                ),
                "mean_candidate_support_size": (
                    sum(row["candidate_support_size"] for row in diagnostics) / count if count else None
                ),
            }
        )
    return game_scores, {
        "game_count": len(by_game),
        "eligible_play_count": eligible_count,
        "per_game": row_summaries,
    }


def _bootstrap(game_means: list[float]) -> list[float]:
    import random

    rng = random.Random(BOOTSTRAP_SEED)
    samples = sorted(
        sum(game_means[rng.randrange(len(game_means))] for _ in range(len(game_means))) / len(game_means)
        for _ in range(BOOTSTRAP_REPLICATES)
    )
    return [samples[int((len(samples) - 1) * q)] for q in (0.025, 0.975)]


def analyze_stage(stage: str) -> dict:
    if stage not in ("development", "confirmation"):
        raise ValueError(stage)
    seeds = DEV_SEEDS if stage == "development" else CONFIRM_SEEDS
    prefix = f"M-629_action_conditioned_{stage}_{seeds[0]}_{seeds[-1]}"
    turns_path = EXPERIMENTS / "bench-external" / f"{prefix}_turns.jsonl"
    panel_path = EXPERIMENTS / "bench-external" / f"{prefix}.json"
    output_path = EXPERIMENTS / f"{prefix}_analysis.json"
    if output_path.exists():
        raise FileExistsError(output_path)
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    if panel.get("scheduled_games") != 20 or panel.get("truncated_games", 0) != 0:
        raise AssertionError("panel is incomplete or contains truncated games")
    lexicon = get_cached_lexicon(str((ROOT / "mitsake" / "lexicons" / "nwl23.txt").resolve()))
    started = time.perf_counter()
    game_scores, audit_summary = _game_score_records(turns_path, seeds, lexicon)
    elapsed = time.perf_counter() - started
    game_means = [sum(values) / len(values) for values in game_scores.values() if values]
    complete = audit_summary["game_count"]
    eligible = audit_summary["eligible_play_count"]
    feasible = complete >= MIN_COMPLETE_GAMES and eligible >= MIN_ELIGIBLE_PLAYS and len(game_means) >= MIN_COMPLETE_GAMES
    mean_gain = sum(game_means) / len(game_means) if game_means else None
    ci = _bootstrap(game_means) if game_means else None
    if stage == "development":
        status = "PASS_ADVANCE_TO_CONFIRMATION" if feasible and mean_gain >= 0.02 else "FAIL_DO_NOT_COLLECT_CONFIRMATION"
    else:
        status = (
            "CONFIRMED_PREDICTIVE_GAIN" if feasible and ci[0] > 0.02
            else "EVIDENCE_AGAINST_USEFUL_GAIN" if feasible and ci[1] <= 0.0
            else "INCONCLUSIVE_OR_INFEASIBLE"
        )
    result = {
        "experiment_id": "M-629",
        "stage": stage,
        "status": status,
        "interpretation": "offline one-tile hidden-leave prediction only; no strength inference",
        "turn_stream_sha256": sha256_file(turns_path),
        "panel_sha256": sha256_file(panel_path),
        "seed_list": seeds,
        "complete_game_groups": complete,
        "eligible_plays": eligible,
        "eligible_game_groups": len(game_means),
        "feasibility_pass": feasible,
        "mean_game_cluster_log_score_gain_nats_per_play": mean_gain,
        "game_cluster_bootstrap_95": ci,
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "replay_summary": audit_summary,
        "scorer_elapsed_seconds": elapsed,
    }
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("development", "confirmation"), required=True)
    args = parser.parse_args()
    print(json.dumps(analyze_stage(args.stage), sort_keys=True))
