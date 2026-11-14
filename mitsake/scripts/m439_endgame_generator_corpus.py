"""Generate public-only endgame phenotype summaries under three self-play policies."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent, HeuristicAgent, _rank_search_candidates
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game, PublicView, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key

POLICIES = ("greedy", "equity", "frontier")
SEEDS = tuple(range(20267500, 20267530))
COLLECTION_ID = "M-439"
BATCH_CAP_SECONDS = 900.0


class Deadline(RuntimeError):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _frontier(board) -> set[tuple[int, int]]:
    occupied = {(r, c) for r in range(15) for c in range(15) if board.get(r, c) is not None}
    result: set[tuple[int, int]] = set()
    for r, c in occupied:
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < 15 and 0 <= nc < 15 and (nr, nc) not in occupied:
                result.add((nr, nc))
    return result


def _frontier_delta(board, move: Move, before: set[tuple[int, int]]) -> int:
    placed = {(p.row, p.col) for p in move.placements}
    after = before.difference(placed)
    for r, c in placed:
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < 15 and 0 <= nc < 15 and (nr, nc) not in placed and board.get(nr, nc) is None:
                after.add((nr, nc))
    return len(after) - len(before)


class Policy:
    def __init__(self, policy_id: str):
        if policy_id not in POLICIES:
            raise ValueError(policy_id)
        self.policy_id = policy_id
        self.greedy = GreedyAgent()
        self.equity = HeuristicAgent()

    def choose(self, view: PublicView, plays: list[Move]) -> Move:
        if self.policy_id == "greedy":
            return self.greedy.choose(view)
        if self.policy_id == "equity":
            return self.equity.choose(view)
        if not plays:
            return self.greedy.choose(view)
        frontier = _frontier(view.board)
        return max(
            plays,
            key=lambda move: (
                _frontier_delta(view.board, move, frontier),
                move.score,
                equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
                tie_key(move),
            ),
        )


class CapturingPolicy:
    def __init__(self, policy: Policy, metrics: dict, deadline: float):
        self.policy = policy
        self.metrics = metrics
        self.deadline = deadline

    def choose(self, view: PublicView) -> Move:
        if time.perf_counter() >= self.deadline:
            raise Deadline("M439 batch wall cap reached")
        plays = generate_plays(view.board, view.rack, view.lexicon)
        slate = len(_rank_search_candidates(
            plays, view, candidates=12, candidate_pool="equity_score_union"
        ))
        self.metrics["decision_rows"] += 1
        if view.bag_count == 0 and len(view.rack) + view.opponent_rack_size <= 6:
            self.metrics["eligible_exact_rows"] += 1
            self.metrics["max_exact_slate"] = max(self.metrics["max_exact_slate"], slate)
            if slate >= 16:
                self.metrics["high_branch_rows"] += 1
        return self.policy.choose(view, plays)


def collect(policy_id: str, output_dir: Path) -> dict:
    if policy_id not in POLICIES:
        raise ValueError(policy_id)
    trace = output_dir / f"M-439_{policy_id}.jsonl"
    manifest_path = output_dir / f"M-439_{policy_id}_manifest.json"
    if trace.exists() or manifest_path.exists():
        raise FileExistsError(f"M439 output exists for {policy_id}")
    output_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    deadline = started + BATCH_CAP_SECONDS
    lexicon = get_cached_lexicon(default_lexicon_path())
    games = []
    with trace.open("w", encoding="utf-8", newline="\n") as stream:
        for seed in SEEDS:
            metrics = Counter(decision_rows=0, eligible_exact_rows=0, high_branch_rows=0, max_exact_slate=0)
            game = Game.new(lexicon, seed=seed)
            policy = Policy(policy_id)
            agents = [CapturingPolicy(policy, metrics, deadline), CapturingPolicy(policy, metrics, deadline)]
            status = "complete"
            try:
                play_match(game, lambda player: agents[player], max_turns=160)
                if not game.over or game.end_reason == "turn_limit":
                    status = "incomplete"
            except Deadline:
                status = "timeout"
            row = {"collection_id": COLLECTION_ID, "policy_id": policy_id, "seed": seed,
                   "status": status, "decision_rows": metrics["decision_rows"],
                   "eligible_exact_rows": metrics["eligible_exact_rows"],
                   "high_branch_rows": metrics["high_branch_rows"],
                   "max_exact_slate": metrics["max_exact_slate"]}
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
            stream.flush()
            games.append(row)
            if status != "complete":
                break
    manifest = {"collection_id": COLLECTION_ID, "policy_id": policy_id,
                "seeds": list(SEEDS), "games_completed": sum(g["status"] == "complete" for g in games),
                "status": "complete" if len(games) == len(SEEDS) and all(g["status"] == "complete" for g in games) else "incomplete",
                "elapsed_seconds": round(time.perf_counter() - started, 3),
                "batch_cap_seconds": BATCH_CAP_SECONDS,
                "runtime_policy": policy_id, "trace_path": str(trace.resolve()),
                "trace_sha256": sha256(trace), "collector_sha256": sha256(Path(__file__).resolve()),
                "games": games, "analysis_scope": "public slate/rack/bag counts only; no outcomes/actions/values"}
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", choices=POLICIES, required=True)
    parser.add_argument("--output-dir", type=Path, default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments")
    args = parser.parse_args(argv)
    os.environ["SCRABBLE_ENGINE"] = "rust"
    result = collect(args.policy, args.output_dir)
    print(json.dumps({key: result[key] for key in ("policy_id", "status", "games_completed", "elapsed_seconds")}, sort_keys=True))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
