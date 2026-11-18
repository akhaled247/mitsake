"""One-shot M677 local parity and latency cohort; no hidden labels persisted."""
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

from scrabble_engine.agents import RandomAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m677_streaming_likelihood import compare_public_transition

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-677_runtime_implementation_freeze_v3.json"
OUT = EXP / "M-677_local_runtime_parity.json"
SEEDS = tuple(range(6770001, 6770021))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("experiment_id") != "M-677" or frozen.get("status") != "FROZEN_PRE_LOCAL_RUN":
        raise SystemExit("M677 implementation/runtime is not frozen")
    for item in frozen["sources"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or sha256(path) != item["sha256"]:
            raise SystemExit(f"frozen M677 source changed: {item['path']}")
    native = Path(frozen["native_extension"])
    if sha256(native) != frozen["native_extension_sha256"]:
        raise SystemExit("frozen native extension changed")
    return frozen


class ProbeAgent:
    def __init__(self, game: Game, seat: int, seed: int, rows: list[dict]):
        self.game = game
        self.seat = seat
        self.delegate = RandomAgent(seed=seed)
        self.rows = rows
        self.previous_view = None
        self.previous_move = None
        self.checked = False

    def choose(self, view):
        if (not self.checked and self.previous_view is not None
                and view.bag_count in (1, 2, 3) and self.game.history
                and not self.game.history[-1]["notation"].startswith(("EXCH", "PASS"))):
            row = {
                "seed": self.game.seed,
                "turn_index": len(self.game.history),
                "bag_count": view.bag_count,
            }
            try:
                comparison = compare_public_transition(
                    self.previous_view, self.previous_move, view, temperature=6.0
                )
                row.update({
                    "materializing_ms": comparison.materializing_seconds * 1000,
                    "streaming_likelihood_ms": comparison.streaming_seconds * 1000,
                    "streaming_exact_total_ms": comparison.streaming_total_seconds * 1000,
                    "candidate_racks": comparison.candidate_racks,
                    "posterior_worlds": comparison.posterior_worlds,
                    "maximum_probability_delta": comparison.maximum_probability_delta,
                    "legal_count_mismatches": comparison.legal_count_mismatches,
                    "posterior_total_variation": comparison.posterior_total_variation,
                    "error": None,
                })
            except Exception as exc:
                row.update({
                    "error": f"{type(exc).__name__}: {exc}",
                    "streaming_exact_total_ms": None,
                    "maximum_probability_delta": None,
                    "legal_count_mismatches": None,
                    "posterior_total_variation": None,
                })
            self.rows.append(row)
            self.checked = True

        move = self.delegate.choose(view)
        self.previous_view = view
        self.previous_move = move
        return move


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite M677 local artifact: {OUT}")
    frozen = verify_freeze()
    lexicon = get_cached_lexicon(str(Path(default_lexicon_path()).resolve()))
    started = time.monotonic()
    rows: list[dict] = []
    eligible_games: set[int] = set()
    failures: list[dict] = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        agents = [
            ProbeAgent(game, seat, seed * 2 + seat, rows) for seat in range(2)
        ]
        while not game.over and len(game.history) < 120:
            game.apply(agents[game.turn].choose(game.public_view()))
        if not game.over:
            failures.append({"seed": seed, "error": "source game reached turn cap"})
        if any(int(row["seed"]) == seed for row in rows):
            eligible_games.add(seed)

    valid_times = [
        float(row["streaming_exact_total_ms"])
        for row in rows if row.get("streaming_exact_total_ms") is not None
    ]
    payload = {
        "experiment_id": "M-677",
        "status": "COMPLETE_LABEL_BLIND_LOCAL_DIAGNOSTIC",
        "seed_range": [SEEDS[0], SEEDS[-1]],
        "seed_count": len(SEEDS),
        "eligible_game_count": len(eligible_games),
        "state_count": len(rows),
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "streaming_within_1200ms": sum(ms <= 1200 for ms in valid_times),
        "streaming_within_2000ms": sum(ms <= 2000 for ms in valid_times),
        "streaming_median_ms": statistics.median(valid_times) if valid_times else None,
        "streaming_max_ms": max(valid_times) if valid_times else None,
        "parity_failures": sum(
            row.get("error") is not None
            or row.get("maximum_probability_delta", float("inf")) > 1e-12
            or row.get("legal_count_mismatches") != 0
            or row.get("posterior_total_variation", float("inf")) > 1e-12
            for row in rows
        ),
        "game_failures": failures,
        "hidden_labels_read": False,
        "rack_contents_or_action_scores_persisted": False,
        "source_freeze_sha256": sha256(FREEZE),
        "lexicon_sha256": sha256(Path(lexicon.path)),
        "rows": rows,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
