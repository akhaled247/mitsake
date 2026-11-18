"""One-shot M680 end-to-end label-blind exact composition feasibility run."""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-680_runtime_freeze_v2.json"
OUT = EXP / "M-680_corrected_local_runtime.json"
SEEDS = tuple(range(6800101, 6800141))

from scrabble_engine.agents import RandomAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m680_composition_belief import exact_composition_from_public_transition


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_LOCAL_RUNTIME":
        raise SystemExit("M680 implementation is not frozen")
    for row in frozen["sources"]:
        path = ROOT / row["path"]
        if path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
            raise SystemExit(f"M680 source changed after freeze: {row['path']}")
    extension = Path(frozen["native_extension"])
    if digest(extension) != frozen["native_extension_sha256"]:
        raise SystemExit("M680 native extension changed after freeze")
    return frozen


class ProbeAgent:
    def __init__(self, game, seat, seed, records, selected_games):
        self.game = game
        self.delegate = RandomAgent(seed=seed)
        self.records = records
        self.selected_games = selected_games
        self.previous_view = None
        self.previous_move = None

    def choose(self, view):
        seed = self.game.seed
        if (self.game.seed not in self.selected_games
                and self.previous_view is not None
                and view.bag_count in (1, 2, 3)
                and self.game.history
                and not self.game.history[-1]["notation"].startswith(("EXCH", "PASS"))):
            row = {"seed": seed, "turn_index": len(self.game.history),
                   "bag_count": int(view.bag_count), "error": None}
            # Claim the one-per-game slot before running: a failed state is not
            # silently replaced by a later, easier transition in the same game.
            self.selected_games.add(seed)
            try:
                result = exact_composition_from_public_transition(
                    self.previous_view, self.previous_move, view, temperature=6.0
                )
                row.update({
                    "elapsed_ms": result.elapsed_seconds * 1000.0,
                    "candidate_racks": result.candidate_racks,
                    "supported_racks": result.supported_racks,
                    "remaining_pool_size": result.remaining_pool_size,
                    "refill_count": result.refill_count,
                    "composition_sum": sum(result.composition),
                    "composition_length": len(result.composition),
                })
            except Exception as exc:
                row["error"] = f"{type(exc).__name__}: {exc}"
            self.records.append(row)
        move = self.delegate.choose(view)
        self.previous_view, self.previous_move = view, move
        return move


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite M680 local output: {OUT}")
    frozen = verify_freeze()
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    records: list[dict] = []
    selected_games: set[int] = set()
    failed_games: list[int] = []
    started = time.monotonic()
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        agents = [ProbeAgent(game, seat, seed * 2 + seat, records, selected_games)
                  for seat in range(2)]
        while not game.over and len(game.history) < 120:
            game.apply(agents[game.turn].choose(game.public_view()))
        if not game.over:
            failed_games.append(seed)
    valid = [row for row in records if row.get("error") is None]
    elapsed = [row["elapsed_ms"] for row in valid]
    payload = {
        "experiment_id": "M-680",
        "status": "COMPLETE_LABEL_BLIND_LOCAL_FEASIBILITY",
        "seeds": [SEEDS[0], SEEDS[-1]],
        "corrected_prior_implementation": True,
        "games_completed": len(SEEDS) - len(failed_games),
        "eligible_states": len(records),
        "valid_states": len(valid),
        "failed_games": failed_games,
        "wall_seconds": time.monotonic() - started,
        "latency_median_ms": statistics.median(elapsed) if elapsed else None,
        "latency_p95_ms": sorted(elapsed)[max(0, int(0.95 * len(elapsed)) - 1)] if elapsed else None,
        "latency_max_ms": max(elapsed) if elapsed else None,
        "within_1200ms": sum(value <= 1200.0 for value in elapsed),
        "within_2000ms": sum(value <= 2000.0 for value in elapsed),
        "hidden_labels_read": False,
        "rack_contents_or_composition_persisted": False,
        "lexicon_sha256": digest(lexicon_path),
        "source_freeze_sha256": digest(FREEZE),
        "native_extension_sha256": frozen["native_extension_sha256"],
        "rows": records,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
