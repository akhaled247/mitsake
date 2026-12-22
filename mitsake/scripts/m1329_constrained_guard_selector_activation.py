"""Outcome-blind activation screen for a constrained score-guard selector."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1329_constrained_guard_selector_preregistration.md"
OUTPUT = EXP / "M1329_constrained_guard_selector_activation.json"
SEEDS = tuple(range(13290001, 13290041))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, _constrained_rollout_choice_index  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def collect_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return seed, ply, view
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    if not PREREG.is_file():
        raise RuntimeError("M1329 preregistration missing")
    for name in ("agents.py", "native_bridge.py"):
        if not (ROOT / "scrabble_engine" / name).is_file():
            raise RuntimeError(f"required source missing: {name}")
    import scrabble_native

    source_files = (
        Path(__file__).resolve(), PREREG,
        ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/native_bridge.py",
        REPO / "mitsake/scrabble_native/src/lib.rs",
        REPO / "mitsake/scrabble_native/src/search.rs",
    )
    freeze = {
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
            capture_output=True, text=True,
        ).stdout.strip(),
        "source_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in source_files},
        "native_extension_sha256": digest(Path(scrabble_native.__file__).resolve()),
    }
    lexicon = get_cached_lexicon(default_lexicon_path())
    roots = []
    started = time.perf_counter()
    os.environ["SCRABBLE_ENGINE"] = "rust"
    for seed in SEEDS:
        root = collect_root(seed, lexicon)
        if root is None:
            raise RuntimeError("fresh public-root collection failed")
        root_seed, ply, view = root
        agent = SearchAgent(
            seed=root_seed * 101 + ply,
            candidates=6,
            trials=4,
            rollout_depth=1,
            candidate_pool="equity",
            reply_eval="max_score",
            rollout_utility="legacy",
            exact_endgame=False,
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_cooperative_movegen_deadline=True,
            search_decision_deadline_reserve_ms=20.0,
        )
        chosen = agent.choose(view)
        estimates = agent.last_native_rollout_candidate_estimates
        selected = agent.last_native_rollout_selected_index
        stats = agent.last_stats
        complete = len(estimates) == 6 and stats is not None and stats.simulations == 24
        row = {
            "seed": root_seed,
            "complete": complete,
            "completed_trials": int(stats.simulations) if stats is not None else 0,
            "native_ms": float(stats.native_search_call_ms) if stats is not None else 0.0,
        }
        if complete:
            scores = [int(score) for score, _ in estimates]
            means = [float(mean) for _, mean in estimates]
            if selected is None or not 0 <= selected < len(scores):
                raise RuntimeError("complete native decision omitted selected root index")
            raw = max(range(len(means)), key=lambda index: (means[index], -index))
            control = raw
            floor = agent.equity_lead_floor
            if floor is not None and means[raw] - means[0] < floor:
                control = 0
            if agent.reject_score_sacrifice_override and scores[control] < scores[0]:
                control = 0
            if control != selected:
                raise RuntimeError("recorded native means do not reconstruct current control")
            python_index = _constrained_rollout_choice_index(scores, means, floor)
            native_index = scrabble_native.constrained_score_guard_index(scores, means, floor)
            if python_index != native_index:
                raise RuntimeError("Python/native constrained selector parity failure")
            row.update(
                score_feasible_roots=sum(score >= scores[0] for score in scores),
                raw_winner_score_vetoed=scores[raw] < scores[0],
                constrained_nonstatic=python_index != 0,
                constrained_changes_control=python_index != control,
            )
        roots.append(row)

    complete_rows = [row for row in roots if row["complete"]]
    changed = sum(bool(row.get("constrained_changes_control")) for row in complete_rows)
    result = {
        "experiment": "M1329",
        "source_freeze": freeze,
        "development_roots": len(roots),
        "complete_roots": len(complete_rows),
        "incomplete_roots": len(roots) - len(complete_rows),
        "raw_vetoes": sum(bool(row.get("raw_winner_score_vetoed")) for row in complete_rows),
        "roots_with_nonstatic_feasible_estimate_winner": sum(
            bool(row.get("constrained_nonstatic")) for row in complete_rows
        ),
        "constrained_selector_changes": changed,
        "feasible_root_count_histogram": {
            str(count): sum(row.get("score_feasible_roots") == count for row in complete_rows)
            for count in range(1, 7)
        },
        "mean_native_search_ms_complete_roots": (
            sum(row["native_ms"] for row in complete_rows) / len(complete_rows)
            if complete_rows else None
        ),
        "activation_gate_passed": len(complete_rows) >= 30 and changed >= 4,
        "root_numeric_records": roots,
        "elapsed_seconds": time.perf_counter() - started,
        "outcome_or_strength_inference": False,
        "move_identities_or_hidden_information_written": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "root_numeric_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
