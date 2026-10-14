"""Reproducible full-game strength evaluation with per-game records."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from .agents import make_agent
from .benchmark import empty_summary, summarize
from .game import TURN_GUARD, Game, play_match
from .lexicon import default_lexicon_path, get_cached_lexicon, load_wordlist


def _git_revision() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=Path(__file__).resolve().parents[1],
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except OSError:
        return None
    return None


def play_series_recorded(
    lexicon_path: str,
    agent_a: str,
    agent_b: str,
    games: int,
    seed: int,
    *,
    endgame_mode: str = "wespa_double",
    candidates: int = 6,
    trials: int = 4,
    search_exact_endgame: bool = True,
    search_reply_eval: str = "max_score",
    search_rollout_utility: str = "legacy",
    search_pair_trial_samples: bool = False,
    search_isolated_trial_sampling: bool = False,
    include_history: bool = False,
    max_turns: int = TURN_GUARD,
) -> dict:
    lexicon = get_cached_lexicon(lexicon_path)
    outcomes: list[float] = []
    spreads: list[int] = []
    records: list[dict] = []
    completed_outcomes: list[float] = []
    completed_spreads: list[int] = []
    for index in range(games):
        game_seed = seed + index
        first_is_a = index % 2 == 0
        started = time.perf_counter()
        game = Game.new(lexicon, seed=game_seed, endgame_mode=endgame_mode)
        left = _make_side(
            agent_a if first_is_a else agent_b,
            game_seed,
            candidates,
            trials,
            search_exact_endgame,
            search_reply_eval,
            search_rollout_utility,
            search_pair_trial_samples,
            search_isolated_trial_sampling,
        )
        right = _make_side(
            agent_b if first_is_a else agent_a,
            game_seed + 10000,
            candidates,
            trials,
            search_exact_endgame,
            search_reply_eval,
            search_rollout_utility,
            search_pair_trial_samples,
            search_isolated_trial_sampling,
        )
        play_match(
            game,
            lambda player, left=left, right=right: left if player == 0 else right,
            max_turns=max_turns,
        )
        elapsed = time.perf_counter() - started
        score_a = game.scores[0] if first_is_a else game.scores[1]
        score_b = game.scores[1] if first_is_a else game.scores[0]
        if score_a > score_b:
            outcomes.append(1.0)
        elif score_a == score_b:
            outcomes.append(0.5)
        else:
            outcomes.append(0.0)
        spreads.append(score_a - score_b)
        truncated = game.end_reason == "turn_limit"
        if not truncated:
            completed_outcomes.append(outcomes[-1])
            completed_spreads.append(spreads[-1])
        passes = sum(1 for event in game.history if event["notation"] == "PASS")
        exchanges = sum(1 for event in game.history if event["notation"].startswith("EXCH"))
        records.append(
            {
                "index": index,
                "seed": game_seed,
                "pairing_key": game_seed,
                "agent_a_starts": first_is_a,
                "scores": list(game.scores),
                "score_a": score_a,
                "score_b": score_b,
                "spread_a": score_a - score_b,
                "outcome_a": outcomes[-1],
                "end_reason": game.end_reason,
                "truncated": truncated,
                "turns": len(game.history),
                "passes": passes,
                "exchanges": exchanges,
                "root_playout_trials": _root_playout_trials(left) + _root_playout_trials(right),
                "wall_seconds": elapsed,
                **({"history": game.history} if include_history else {}),
            }
        )
    report = summarize(completed_outcomes, completed_spreads) if completed_outcomes else empty_summary()
    report.update(
        {
            "agent_a": agent_a,
            "agent_b": agent_b,
            "seed": seed,
            "endgame_mode": endgame_mode,
            "lexicon_path": lexicon_path,
            "lexicon": lexicon.name,
            "lexicon_size": len(lexicon),
            "starting_player": "alternate; A starts on even game index",
            "candidates": candidates,
            "trials": trials,
            "search_exact_endgame": search_exact_endgame,
            "search_reply_eval": search_reply_eval,
            "search_rollout_utility": search_rollout_utility,
            "search_pair_trial_samples": search_pair_trial_samples,
            "search_isolated_trial_sampling": search_isolated_trial_sampling,
            "max_turns": max_turns,
            "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
            "scheduled_games": games,
            "truncated_games": games - len(completed_outcomes),
            "git_revision": _git_revision(),
            "games_detail": records,
            "total_wall_seconds": sum(item["wall_seconds"] for item in records),
        }
    )
    return report


def _root_playout_trials(agent: object) -> int:
    return int(getattr(agent, "root_playout_trials", 0))


def _make_side(
    name: str,
    seed: int,
    candidates: int,
    trials: int,
    exact_endgame: bool,
    reply_eval: str,
    rollout_utility: str,
    pair_trial_samples: bool,
    isolated_trial_sampling: bool,
):
    if name == "search":
        from .agents import SearchAgent

        return SearchAgent(
            seed=seed,
            candidates=candidates,
            trials=trials,
            exact_endgame=exact_endgame,
            reply_eval=reply_eval,
            rollout_utility=rollout_utility,
            pair_trial_samples=pair_trial_samples,
            isolated_trial_sampling=isolated_trial_sampling,
        )
    return make_agent(name, seed=seed, candidates=candidates, trials=trials)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run recorded agent match series")
    parser.add_argument("--agent-a", required=True)
    parser.add_argument("--agent-b", required=True)
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--seed", type=int, default=20261010)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--endgame", default="wespa_double")
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--no-exact-endgame", action="store_true", help="disable SearchAgent exact endgame")
    parser.add_argument(
        "--search-reply-eval",
        choices=("max_score", "max_equity"),
        default="max_score",
        help="SearchAgent opponent reply model when search is in the match",
    )
    parser.add_argument(
        "--search-rollout-utility",
        choices=("legacy", "equity_minus_reply_score", "root_playout_spread"),
        default="legacy",
        help="SearchAgent trial value on max_score reply path",
    )
    parser.add_argument(
        "--search-pair-trial-samples",
        action="store_true",
        help="reuse the same opponent-rack samples across root candidates (EX-015)",
    )
    parser.add_argument(
        "--search-isolated-trial-sampling",
        action="store_true",
        help="decision-local opponent-rack RNG; required for isolated CRN (EX-016)",
    )
    parser.add_argument("--max-turns", type=int, default=TURN_GUARD)
    parser.add_argument("--json-out", default="")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace an existing --json-out file; default is to refuse",
    )
    args = parser.parse_args(argv)
    destination = Path(args.json_out) if args.json_out else None
    if destination is not None and destination.exists() and not args.overwrite:
        print(f"refusing to overwrite {destination}; pass --overwrite", file=sys.stderr)
        return 2
    if not Path(args.lexicon).is_file():
        load_wordlist(args.lexicon)
    report = play_series_recorded(
        args.lexicon,
        args.agent_a,
        args.agent_b,
        args.games,
        args.seed,
        endgame_mode=args.endgame,
        candidates=args.candidates,
        trials=args.trials,
        search_exact_endgame=not args.no_exact_endgame,
        search_reply_eval=args.search_reply_eval,
        search_rollout_utility=args.search_rollout_utility,
        search_pair_trial_samples=args.search_pair_trial_samples,
        search_isolated_trial_sampling=args.search_isolated_trial_sampling,
        max_turns=args.max_turns,
    )
    summary = {key: report[key] for key in report if key != "games_detail"}
    print(json.dumps(summary, indent=2))
    if destination is not None:
        _write_report(destination, report)
    return 0


def _write_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".partial")
    temporary.write_text(json.dumps(report, indent=2), encoding="utf-8")
    os.replace(temporary, path)


if __name__ == "__main__":
    raise SystemExit(main())
