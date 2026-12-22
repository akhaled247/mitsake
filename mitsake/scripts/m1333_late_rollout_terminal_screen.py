"""M1333: paired fresh-world terminal screen for the late 6x16 trial policy."""
from __future__ import annotations

import hashlib
import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
ACTIVATION = EXP / "M1333_late_rollout_budget_activation.json"
PREREG = EXP / "M1333_late_rollout_terminal_preregistration.md"
PROGRESS = EXP / "M1333_late_rollout_terminal_progress.jsonl"
SUMMARY = EXP / "M1333_late_rollout_terminal_summary.json"
MACONDO = REPO / ".tools/macondo-v1.0.8/unpacked/macondo-zig.exe"
MACONDO_DATA = REPO / ".tools/macondo-v1.0.8/unpacked/data"
MACONDO_MODEL = MACONDO_DATA / "strategy/default/models/macondo-tf/1/model.onnx"
SEEDS = tuple(range(13330001, 13330033))
WORLDS = 12
DECISION_MS = 2000
BOOTSTRAPS = 20_000
BOOTSTRAP_SEED = 13330101
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402
from scripts import m1328_disagreement_macondo_terminal_pilot as terminal  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def root_id(seed: int) -> str:
    return hashlib.sha256(f"M1333-root:{seed}".encode("ascii")).hexdigest()[:24]


def activation_id(seed: int) -> str:
    return hashlib.sha256(f"M1333:{seed}".encode("ascii")).hexdigest()[:24]


def collect_late_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(160):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 0 <= view.bag_count <= 19 and view.board.tile_count() >= 10:
            return view
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def choose(view, seed: int, trials: int):
    agent = SearchAgent(
        seed=seed, candidates=6, trials=trials, rollout_depth=1,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        exact_endgame=False, reject_score_sacrifice_override=True,
        total_decision_deadline_ms=DECISION_MS,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )
    move = agent.choose(view)
    stats = agent.last_stats
    complete = stats is not None and stats.simulations == 6 * trials
    return move, complete, float(stats.native_search_call_ms) if stats else 0.0


def make_freeze() -> dict:
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG, ACTIVATION,
        ROOT / "scripts/m1333_late_rollout_budget_activation.py",
        ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/game.py",
        ROOT / "scrabble_engine/macondo_cgp.py", ROOT / "scrabble_engine/macondo_move.py",
        ROOT / "scrabble_engine/macondo_siu.py", ROOT / "scrabble_engine/m683_rollout.py",
        ROOT / "scripts/m1328_disagreement_macondo_terminal_pilot.py",
        ROOT / "scrabble_native/src/lib.rs", ROOT / "scrabble_native/src/search.rs",
        default_lexicon_path(), Path(scrabble_native.__file__).resolve(), MACONDO, MACONDO_MODEL,
    )
    if any(not p.is_file() for p in paths):
        raise RuntimeError("M1333 frozen local input is missing")
    return {
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    check=True, capture_output=True, text=True).stdout.strip(),
        "files_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in paths},
        "macondo_version": "v1.0.8+NWL23",
        "roots": len(SEEDS), "worlds_per_changed_root": WORLDS,
        "decision_ms": DECISION_MS, "workers": 4,
    }


def ci(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    ordered = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                     for _ in range(BOOTSTRAPS))
    return [ordered[499], ordered[19499]]


def smoke_adapter(root: dict, lexicon, client) -> None:
    smoke_seed = int.from_bytes(hashlib.sha256(b"M1333-adapter-smoke-v1").digest()[:8], "big")
    hidden, bag = terminal.physical_assignment(root["view"].unseen,
                                               root["view"].opponent_rack_size, smoke_seed)
    game = terminal.make_root_game(root["view"], hidden, bag, smoke_seed)
    game.apply(root["control"])
    cgp = terminal.game_to_cgp(game, on_turn=1, lexicon="NWL23")
    probe = client.search(cgp, mode="auto", movetime_ms=DECISION_MS, seed=smoke_seed,
                          timeout=15.0, hard_deadline_at=time.perf_counter() + 2.0,
                          stop_reserve_ms=20.0, stop_grace_ms=250.0)
    terminal.parse_macondo_play_line(game.board, probe.bestmove, lexicon)
    game.assert_tile_invariant()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-only", action="store_true")
    args = parser.parse_args()
    if not ACTIVATION.is_file() or not PREREG.is_file():
        raise RuntimeError("M1333 activation or terminal preregistration is missing")
    if PROGRESS.exists() or SUMMARY.exists():
        raise SystemExit("M1333 terminal output exists; world IDs may not be replayed")
    activation = json.loads(ACTIVATION.read_text(encoding="utf-8-sig"))
    if activation.get("activation_passed") is not True or activation.get("complete_pairs") != 32:
        raise RuntimeError("M1333 activation gate did not pass")
    freeze = make_freeze()
    lexicon = get_cached_lexicon(default_lexicon_path())
    roots = []
    activation_changes = {r["root_id"]: bool(r["changed"]) for r in activation["root_records"]}
    for seed in SEEDS:
        view = collect_late_root(seed, lexicon)
        if view is None:
            raise RuntimeError("cannot reconstruct a frozen late root")
        control, ok4, _ = choose(view, seed * 19 + 4, 4)
        candidate, ok16, _ = choose(view, seed * 19 + 16, 16)
        if not (ok4 and ok16):
            raise RuntimeError("reconstructed root decision was incomplete")
        changed = (control.kind, control.placement_key(), tuple(control.exchange)) != (
            candidate.kind, candidate.placement_key(), tuple(candidate.exchange)
        )
        if activation_changes.get(activation_id(seed)) != changed:
            raise RuntimeError("reconstructed per-root action change differs from activation artifact")
        roots.append({"seed": seed, "id": root_id(seed), "view": view,
                      "control": control, "candidate": candidate, "changed": changed})
    changed = [r for r in roots if r["changed"]]
    expected = sum(bool(r.get("changed")) for r in activation["root_records"])
    if len(roots) != 32 or len(changed) != expected or len(changed) < 8:
        raise RuntimeError("reconstructed root/action screen differs from activation artifact")

    if args.smoke_only:
        with terminal.MacondoSiuClient(
            MACONDO, data_path=MACONDO_DATA, lexicon="NWL23", letter_distribution="english",
            threads=4, model="macondo-tf", onnx_threads=4, startup_timeout=60.0,
        ) as client:
            smoke_adapter(changed[0], lexicon, client)
        print(json.dumps({"preflight": "pass", "roots": 32, "changed": len(changed),
                          "worlds_generated": 0, "outcome_inference": False}))
        return 0

    started = time.perf_counter()
    rows = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress, terminal.MacondoSiuClient(
        MACONDO, data_path=MACONDO_DATA, lexicon="NWL23", letter_distribution="english",
        threads=4, model="macondo-tf", onnx_threads=4, startup_timeout=60.0,
    ) as client:
        smoke_adapter(changed[0], lexicon, client)

        for root in roots:
            if not root["changed"]:
                continue
            for index in range(WORLDS):
                world_id = f"M1333-world:v1:{root['id']}:{index}"
                assignment_seed = int.from_bytes(hashlib.sha256(world_id.encode()).digest()[:8], "big")
                hidden, bag = terminal.physical_assignment(root["view"].unseen,
                                                           root["view"].opponent_rack_size,
                                                           assignment_seed)
                outcomes = {}
                arms = ["control", "candidate"]
                if hashlib.sha256((world_id + ":order").encode()).digest()[0] & 1:
                    arms.reverse()
                for arm in arms:
                    arm_world_id = world_id + ":" + arm
                    replay_seed = int.from_bytes(hashlib.sha256(
                        f"M1328:game:{arm_world_id}".encode()).digest()[:8], "big")
                    game_started = time.perf_counter()
                    result = terminal.play_terminal(root["view"], hidden, bag,
                                                    root[arm], arm_world_id, client)
                    elapsed = time.perf_counter() - game_started
                    terminal.replay_check(root["view"], hidden, bag, replay_seed,
                                          root[arm], result)
                    outcomes[arm] = {**result, "elapsed_seconds": elapsed}
                row = {
                    "root_id": root["id"], "seed_cluster": root["seed"],
                    "world_index": index,
                    "control_outcome": outcomes["control"]["outcome"],
                    "candidate_outcome": outcomes["candidate"]["outcome"],
                    "control_spread": outcomes["control"]["spread"],
                    "candidate_spread": outcomes["candidate"]["spread"],
                    "control_seconds": outcomes["control"]["elapsed_seconds"],
                    "candidate_seconds": outcomes["candidate"]["elapsed_seconds"],
                    "replay_pass": True,
                }
                progress.write(json.dumps(row, allow_nan=False) + "\n")
                progress.flush()
                rows.append(row)

    byroot = {}
    for row in rows:
        byroot.setdefault(row["root_id"], []).append(row)
    differences = []
    spread_deltas = []
    transitions = [0, 0, 0]
    for root in roots:
        group = byroot.get(root["id"], [])
        if not root["changed"]:
            differences.append(0.0)
            spread_deltas.append(0.0)
            continue
        if len(group) != WORLDS:
            raise RuntimeError("changed root lacks its full held-out world block")
        mp = []
        for row in group:
            c = 1.0 if row["candidate_outcome"] == "W" else 0.5 if row["candidate_outcome"] == "D" else 0.0
            b = 1.0 if row["control_outcome"] == "W" else 0.5 if row["control_outcome"] == "D" else 0.0
            mp.append(c - b)
            transitions[0 if c > b else 2 if c < b else 1] += 1
        differences.append(statistics.fmean(mp))
        spread_deltas.append(statistics.fmean(r["candidate_spread"] - r["control_spread"] for r in group))
    mean = statistics.fmean(differences)
    interval = ci(differences)
    result = {
        "experiment": "M1333", "status": "CLOSED", "source_freeze": freeze,
        "roots": 32, "changed_roots": len(changed), "paired_worlds": len(rows),
        "terminal_games": 2 * len(rows), "replay_passes": sum(r["replay_pass"] for r in rows),
        "candidate_minus_control_mean_mp": mean, "cluster_bootstrap_95": interval,
        "transitions_candidate_only_win_tie_control_only_win": transitions,
        "mean_root_spread_delta": statistics.fmean(spread_deltas),
        "local_value_gate_passed": mean > 0 and interval[0] > 0 and len(rows) == WORLDS * len(changed),
        "elapsed_seconds": time.perf_counter() - started,
        "hidden_assignments_or_move_traces_persisted": False,
        "strength_inference": False,
    }
    with SUMMARY.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
