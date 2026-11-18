"""Label-blind exact-vs-particle latency probe on fresh local NWL23 games."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import RandomAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m676_action_belief import exact_belief_from_public_transition
from scrabble_engine.opponent_belief import update_rack_posterior

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-676_local_runtime_feasibility.json"
SEEDS = tuple(range(6760001, 6760021))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TimedRandomAgent:
    def __init__(self, *, game: Game, seat: int, seed: int, records: list[dict]):
        self.game = game
        self.seat = seat
        self.delegate = RandomAgent(seed=seed)
        self.records = records
        self.previous_view = None
        self.previous_move = None
        self.sampled = False

    def choose(self, view):
        if (not self.sampled and self.previous_view is not None
                and view.bag_count in (1, 2, 3) and self.game.history
                and not self.game.history[-1]["notation"].startswith(("EXCH", "PASS"))):
            started = time.perf_counter()
            exact_error = None
            exact_ms = None
            support = None
            try:
                result = exact_belief_from_public_transition(
                    self.previous_view, self.previous_move, view,
                    temperature=6.0, max_worlds=250_000,
                )
                exact_ms = result.elapsed_seconds * 1000.0
                support = {
                    "candidate_racks": result.candidate_racks,
                    "prior_rack_worlds": result.belief.prior_rack_worlds,
                    "current_rack_worlds": len(result.belief.probabilities),
                    "refill_branches": result.belief.refill_branches,
                }
            except Exception as exc:  # feasibility failure is retained, never hidden
                exact_ms = (time.perf_counter() - started) * 1000.0
                exact_error = f"{type(exc).__name__}: {exc}"

            control_started = time.perf_counter()
            control = update_rack_posterior(
                self.previous_view,
                self.previous_move,
                view,
                rng=random.Random(self.game.seed * 1009 + len(self.game.history)),
                particle_budget=64,
                temperature=6.0,
                leave_coefficient=1.0,
                normalized_softmax=True,
                batch_normalized_softmax=True,
                max_inference_seconds=0.500,
                inference_batch_size=64,
                deadline_aware_batch=True,
            )
            control_ms = (time.perf_counter() - control_started) * 1000.0
            self.records.append({
                "seed": self.game.seed,
                "turn_index": len(self.game.history),
                "bag_count": view.bag_count,
                "exact_ms": exact_ms,
                "exact_error": exact_error,
                "exact_over_1200ms": exact_ms is None or exact_ms > 1200.0,
                "exact_over_2000ms": exact_ms is None or exact_ms > 2000.0,
                "support": support,
                "particle_ms": control_ms,
                "particle_updated": bool(control.updated),
                "particle_fallback": control.fallback_reason,
                "particle_count": control.particle_count,
            })
            self.sampled = True

        move = self.delegate.choose(view)
        self.previous_view = view
        self.previous_move = move
        return move


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite M676 feasibility artifact: {OUT}")
    lexicon = get_cached_lexicon(str(Path(default_lexicon_path()).resolve()))
    records: list[dict] = []
    started = time.monotonic()
    eligible_games = 0
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        agents = [
            TimedRandomAgent(game=game, seat=seat, seed=seed * 2 + seat, records=records)
            for seat in range(2)
        ]
        while not game.over and len(game.history) < 120:
            game.apply(agents[game.turn].choose(game.public_view()))
        if not game.over:
            raise RuntimeError(f"local source game did not terminate: seed={seed}")
        if any(row["seed"] == seed for row in records):
            eligible_games += 1
        if len(records) and len(records) % 10 == 0:
            print(f"M676 local feasibility: calls={len(records)} elapsed={time.monotonic()-started:.1f}s", flush=True)

    exact_ms = [float(row["exact_ms"]) for row in records if row["exact_ms"] is not None]
    payload = {
        "experiment_id": "M-676",
        "status": "COMPLETE_LABEL_BLIND_RUNTIME_ONLY",
        "seeds": [SEEDS[0], SEEDS[-1]],
        "lexicon": lexicon.name,
        "lexicon_sha256": sha256(Path(lexicon.path)),
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "eligible_game_count": eligible_games,
        "call_count": len(records),
        "exact_within_1200ms": sum(ms <= 1200.0 for ms in exact_ms),
        "exact_within_2000ms": sum(ms <= 2000.0 for ms in exact_ms),
        "exact_median_ms": statistics.median(exact_ms) if exact_ms else None,
        "exact_p95_ms": sorted(exact_ms)[max(0, int(0.95 * len(exact_ms)) - 1)] if exact_ms else None,
        "all_calls": records,
        "hidden_labels_read": False,
        "rack_contents_or_action_scores_persisted": False,
    }
    payload["source_hashes"] = {
        str(path.relative_to(ROOT)): sha256(path)
        for path in (
            Path(__file__).resolve(),
            ROOT / "mitsake/scrabble_engine/exact_rack_belief.py",
            ROOT / "mitsake/scrabble_engine/m676_action_belief.py",
            ROOT / "mitsake/scrabble_engine/opponent_belief.py",
        )
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "all_calls"}, indent=2))


if __name__ == "__main__":
    main()
