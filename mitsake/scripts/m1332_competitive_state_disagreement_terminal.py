"""M1332: paired rollout/static root outcomes on audited Macondo public states."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1332_competitive_state_disagreement_terminal_preregistration.md"
SOURCE_TURNS = EXP / "M1331_main_control_turns.jsonl"
SOURCE_AUDIT = EXP / "M1331_main_control_audit.json"
SOURCE_FREEZE = EXP / "M1331_source_freeze.json"
STEMS = {
    "freeze": EXP / "M1332_source_freeze.json",
    "roots": EXP / "M1332_source_roots.json",
    "screen": EXP / "M1332_action_screen.json",
    "progress": EXP / "M1332_terminal_progress.jsonl",
    "summary": EXP / "M1332_summary.json",
}
MACONDO = REPO / ".tools/macondo-v1.0.8/unpacked/macondo-zig.exe"
MACONDO_DATA = REPO / ".tools/macondo-v1.0.8/unpacked/data"
MACONDO_MODEL = MACONDO_DATA / "strategy/default/models/macondo-tf/1/model.onnx"
SOURCE_CLUSTER_MIN = 20303010
SOURCE_CLUSTER_MAX = 20303049
PHASES = (("opening", 45, 86), ("middle", 20, 44), ("late", 0, 19))
MIN_SELECTED_ROOTS = 100
MIN_CHANGED_ROOTS = 12
WORLDS_PER_CHANGED_ROOT = 6
DECISION_MS = 2000
MACONDO_THREADS = 4
BOOTSTRAPS = 20_000
BOOTSTRAP_SEED = 13320101

sys.path.insert(0, str(ROOT))

from scrabble_engine.klv2_reader import configured_klv2_path  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402
from scripts import m1328_disagreement_macondo_terminal_pilot as terminal  # noqa: E402


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def write_json(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def actor_view_data(data: dict) -> dict:
    actor = int(data["player"])
    scores = [int(value) for value in data["scores"]]
    result = dict(data)
    result["scores"] = [scores[actor], scores[1 - actor]]
    result["player"] = 0
    return result


def source_roots(lexicon) -> tuple[list[dict], dict[str, int]]:
    audit = json.loads(SOURCE_AUDIT.read_text(encoding="utf-8-sig"))
    if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise RuntimeError("M1331 control audit does not authorize public-state development use")
    if audit.get("integrity_errors"):
        raise RuntimeError("M1331 control audit contains integrity errors")
    expected = audit.get("input_sha256", {}).get(SOURCE_TURNS.name)
    if expected != digest(SOURCE_TURNS):
        raise RuntimeError("M1331 public turn source hash differs from its passing audit")

    candidates: dict[tuple[int, str], list[tuple[str, dict, object]]] = {}
    counts: dict[str, int] = {phase: 0 for phase, _, _ in PHASES}
    with SOURCE_TURNS.open("r", encoding="utf-8-sig") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            seed = int(row.get("seed", -1))
            if not SOURCE_CLUSTER_MIN <= seed <= SOURCE_CLUSTER_MAX:
                continue
            if row.get("event_type") != "completed_decision" or row.get("agent_id") != "search":
                continue
            data = row.get("public_view_before")
            if not isinstance(data, dict):
                continue
            bag = int(data.get("bag_count", -1))
            phase = next((name for name, lo, hi in PHASES if lo <= bag <= hi), None)
            if phase is None:
                continue
            view = deserialize_view(actor_view_data(data), lexicon)
            if view.board.tile_count() < 10:
                continue
            game_index = int(row["game_index"])
            turn_index = int(row["turn_index"])
            key = hashlib.sha256(
                f"M1332-source:{seed}:{game_index}:{turn_index}:{phase}".encode()
            ).hexdigest()
            candidates.setdefault((seed, phase), []).append(
                (key, {"seed": seed, "phase": phase, "game_index": game_index,
                       "turn_index": turn_index, "bag_count": bag,
                       "view_data": actor_view_data(data)}, view)
            )
            counts[phase] += 1

    selected = []
    for seed in range(SOURCE_CLUSTER_MIN, SOURCE_CLUSTER_MAX + 1):
        for phase, _, _ in PHASES:
            rows = candidates.get((seed, phase), [])
            if rows:
                selected.append(min(rows, key=lambda item: item[0])[1:])
    if len(selected) < MIN_SELECTED_ROOTS:
        raise RuntimeError(f"selected {len(selected)} roots, below fixed 100-root minimum")
    selected_clusters = {root["seed"] for root, _ in selected}
    if selected_clusters != set(range(SOURCE_CLUSTER_MIN, SOURCE_CLUSTER_MAX + 1)):
        raise RuntimeError("one or more source clusters has no eligible public phase")
    phase_order = {name: index for index, (name, _, _) in enumerate(PHASES)}
    selected.sort(key=lambda item: (item[0]["seed"], phase_order[item[0]["phase"]]))
    return selected, counts


def root_action_key(move) -> tuple:
    if move.kind == "play":
        return ("play", tuple(sorted((int(p.row), int(p.col), str(p.letter), bool(p.is_blank))
                                      for p in move.placements)))
    if move.kind == "exchange":
        return ("exchange", tuple(sorted(str(token) for token in move.exchange)))
    return (str(move.kind),)


def bootstrap_ci(values: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    means = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(BOOTSTRAPS)
    )
    return [means[499], means[19499]]


def replay_check(view, hidden: tuple[str, ...], bag: tuple[str, ...], replay_seed: int,
                 root, result: dict) -> None:
    game = terminal.make_root_game(view, hidden, bag, replay_seed)
    for index, event in enumerate(result["trace"]):
        if int(event["player"]) != game.turn:
            raise RuntimeError("M1332 terminal trace player-to-move mismatch")
        player = game.turn
        move = root if index == 0 else terminal.parse_macondo_play_line(
            game.board, event["action"], view.lexicon
        )
        game.apply(move)
        if int(game.history[-1]["score"]) != int(event["score"]):
            raise RuntimeError("M1332 terminal trace score mismatch")
        game.assert_tile_invariant()
    if not game.over:
        raise RuntimeError("M1332 terminal replay did not reach a terminal state")
    if int(terminal._utility(game, 0)) != int(result["spread"]):
        raise RuntimeError("M1332 terminal replay spread mismatch")


def build_roots(selected: list[tuple[dict, object]], lexicon) -> list[dict]:
    roots = []
    for root_data, view in selected:
        root_id = hashlib.sha256(
            f"M1332-root:{root_data['seed']}:{root_data['phase']}:{root_data['game_index']}:{root_data['turn_index']}".encode()
        ).hexdigest()[:24]
        root_seed = int.from_bytes(hashlib.sha256(f"M1332-root-rng:{root_id}".encode()).digest()[:8], "big")
        current = terminal.search_agent(root_seed).choose(view)
        static = native_best_play(view.board, view.rack, lexicon).best
        if static is None:
            static = pass_move()
        roots.append({"id": root_id, **root_data, "view": view,
                      "current": current, "static": static,
                      "changed": root_action_key(current) != root_action_key(static)})
    return roots


def screen_payload(roots: list[dict]) -> dict:
    changed = [root for root in roots if root["changed"]]
    return {
        "experiment": "M1332", "stage": "ACTION_SCREEN_COMPLETE_BEFORE_HIDDEN_WORLDS",
        "selected_roots": len(roots), "changed_roots": len(changed),
        "activation_fraction": len(changed) / len(roots),
        "changed_by_phase": {phase: sum(root["changed"] and root["phase"] == phase for root in roots)
                             for phase, _, _ in PHASES},
        "root_changes": [{"root_id": root["id"], "seed_cluster": root["seed"],
                          "phase": root["phase"], "changed": root["changed"]}
                         for root in roots],
    }


def source_freeze() -> dict:
    import scrabble_native

    lexicon_path = default_lexicon_path()
    klv_path = Path(configured_klv2_path())
    paths = (
        Path(__file__).resolve(), PREREG, SOURCE_TURNS, SOURCE_AUDIT, SOURCE_FREEZE,
        Path(terminal.__file__).resolve(), ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/m692_public_data.py",
        ROOT / "scrabble_engine/macondo_cgp.py", ROOT / "scrabble_engine/macondo_move.py",
        ROOT / "scrabble_engine/macondo_siu.py", ROOT / "scrabble_engine/m683_rollout.py",
        ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_native/src/lib.rs",
        ROOT / "scrabble_native/src/search.rs", lexicon_path, klv_path,
        Path(scrabble_native.__file__).resolve(), MACONDO, MACONDO_MODEL,
    )
    if any(not path.is_file() for path in paths):
        missing = [str(path) for path in paths if not path.is_file()]
        raise RuntimeError(f"missing M1332 frozen inputs: {missing}")
    pip_freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                                check=True, capture_output=True, text=True).stdout
    return {
        "experiment": "M1332", "stage": "FROZEN_BEFORE_PUBLIC_ROOT_SCREEN",
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    check=True, capture_output=True, text=True).stdout.strip(),
        "python": sys.version, "platform": platform.platform(),
        "files_sha256": {path.relative_to(REPO).as_posix(): digest(path) for path in paths},
        "pip_freeze_sha256": hashlib.sha256(pip_freeze.encode()).hexdigest(),
        "source_seed_clusters": [SOURCE_CLUSTER_MIN, SOURCE_CLUSTER_MAX],
        "phases": [{"name": name, "bag_min": lo, "bag_max": hi}
                   for name, lo, hi in PHASES],
        "worlds_per_changed_root": WORLDS_PER_CHANGED_ROOT,
        "decision_ms": DECISION_MS,
        "bootstrap_resamples": BOOTSTRAPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
    }


def run(*, screen_only: bool) -> int:
    if screen_only:
        if any(path.exists() for path in STEMS.values()):
            raise SystemExit("M1332 output collision; one-shot development route")
    else:
        for name in ("freeze", "roots", "screen"):
            if not STEMS[name].is_file():
                raise SystemExit(f"M1332 terminal-only run requires frozen {name} artifact")
        if STEMS["progress"].exists() or STEMS["summary"].exists():
            raise SystemExit("M1332 terminal outputs already exist; no world replay")
    if not PREREG.is_file():
        raise SystemExit("M1332 preregistration missing")
    for path in (SOURCE_TURNS, SOURCE_AUDIT, SOURCE_FREEZE, MACONDO, MACONDO_MODEL):
        if not path.is_file():
            raise RuntimeError(f"missing frozen M1332 input: {path}")
    freeze = source_freeze()
    if screen_only:
        write_json(STEMS["freeze"], freeze)
    else:
        recorded_freeze = json.loads(STEMS["freeze"].read_text(encoding="utf-8-sig"))
        if recorded_freeze.get("files_sha256") != freeze.get("files_sha256"):
            raise RuntimeError("M1332 frozen source hashes changed after action screen")

    lexicon = get_cached_lexicon(default_lexicon_path())
    selected, screen_counts = source_roots(lexicon)
    root_payload = {
        "experiment": "M1332", "stage": "FROZEN_OUTCOME_BLIND_ROOT_SAMPLE",
        "source_turn_sha256": freeze["files_sha256"][SOURCE_TURNS.relative_to(REPO).as_posix()],
        "root_count": len(selected), "source_clusters": 40,
        "phase_candidate_counts": screen_counts,
        "roots": [{key: root[key] for key in ("seed", "phase", "game_index", "turn_index", "bag_count")}
                  for root, _ in selected],
    }
    if screen_only:
        write_json(STEMS["roots"], root_payload)
    else:
        recorded_roots = json.loads(STEMS["roots"].read_text(encoding="utf-8-sig"))
        if recorded_roots != root_payload:
            raise RuntimeError("M1332 selected public roots changed after action screen")
    roots = build_roots(selected, lexicon)
    changed = [root for root in roots if root["changed"]]
    actions = screen_payload(roots)
    if screen_only:
        write_json(STEMS["screen"], actions)
    else:
        recorded_screen = json.loads(STEMS["screen"].read_text(encoding="utf-8-sig"))
        if recorded_screen != actions:
            raise RuntimeError("M1332 root action screen changed after freeze")

    if len(changed) < MIN_CHANGED_ROOTS:
        summary = {"experiment": "M1332", "status": "CLOSED_LOW_ACTIVATION",
                   "selected_roots": len(roots), "changed_roots": len(changed),
                   "minimum_changed_roots": MIN_CHANGED_ROOTS, "terminal_games": 0,
                   "source_cluster_count": 40, "strength_inference": False,
                   "freeze_sha256": digest(STEMS["freeze"]),
                   "roots_sha256": digest(STEMS["roots"]),
                   "screen_sha256": digest(STEMS["screen"])}
        write_json(STEMS["summary"], summary)
        print(json.dumps(summary, indent=2))
        return 0

    if screen_only:
        print(json.dumps(actions, indent=2))
        return 0

    samples: list[dict] = []
    game_times: list[float] = []
    terminal_games = 0
    started = time.perf_counter()
    with terminal.MacondoSiuClient(
        MACONDO, data_path=MACONDO_DATA, lexicon="NWL23",
        letter_distribution="english", threads=MACONDO_THREADS,
        model="macondo-tf", onnx_threads=4, startup_timeout=60.0,
    ) as client:
        smoke_root = roots[0]
        smoke_seed = int.from_bytes(hashlib.sha256(
            f"M1332-adapter-smoke:{smoke_root['id']}".encode()).digest()[:8], "big")
        smoke_hidden, smoke_bag = terminal.physical_assignment(
            smoke_root["view"].unseen, smoke_root["view"].opponent_rack_size, smoke_seed
        )
        smoke_game = terminal.make_root_game(smoke_root["view"], smoke_hidden, smoke_bag, smoke_seed)
        smoke_game.apply(smoke_root["static"])
        smoke_game.assert_tile_invariant()
        smoke_cgp = terminal.game_to_cgp(smoke_game, on_turn=1, lexicon="NWL23")
        smoke_result = client.search(
            smoke_cgp, mode="auto", movetime_ms=DECISION_MS, seed=smoke_seed,
            timeout=15.0, hard_deadline_at=time.perf_counter() + DECISION_MS / 1000.0,
            stop_reserve_ms=20.0, stop_grace_ms=250.0,
        )
        smoke_move = terminal.parse_macondo_play_line(smoke_game.board, smoke_result.bestmove, lexicon)
        smoke_game.apply(smoke_move)
        if int(smoke_game.history[-1]["score"]) != int(smoke_move.score):
            raise RuntimeError("M1332 Macondo smoke score mismatch")
        smoke_game.assert_tile_invariant()

        with STEMS["progress"].open("x", encoding="utf-8", newline="\n") as progress:
            for root in changed:
                for world_index in range(WORLDS_PER_CHANGED_ROOT):
                    assignment_seed = int.from_bytes(hashlib.sha256(
                        f"M1332-world:v1:{root['id']}:{world_index}".encode()).digest()[:8], "big")
                    hidden, bag = terminal.physical_assignment(
                        root["view"].unseen, root["view"].opponent_rack_size, assignment_seed
                    )
                    world_id = f"M1332:{root['id']}:{world_index}"
                    arm_order = ["current", "static"]
                    random.Random(assignment_seed ^ 0x1332A11).shuffle(arm_order)
                    pair = {}
                    for action_name in arm_order:
                        game_started = time.perf_counter()
                        result = terminal.play_terminal(
                            root["view"], hidden, bag, root[action_name], world_id, client
                        )
                        replay_seed = int.from_bytes(hashlib.sha256(
                            f"M1328:game:{world_id}".encode()).digest()[:8], "big")
                        replay_check(root["view"], hidden, bag, replay_seed,
                                     root[action_name], result)
                        wall = time.perf_counter() - game_started
                        game_times.append(wall)
                        terminal_games += 1
                        pair[action_name] = {
                            "outcome": result["outcome"], "wdl": terminal.wdl(result["outcome"]),
                            "spread": int(result["spread"]), "wall_seconds": wall,
                            "turns": len(result["trace"]),
                        }
                        progress.write(json.dumps({
                            "root_id": root["id"], "seed_cluster": root["seed"],
                            "phase": root["phase"], "world_index": world_index,
                            "action": action_name, **pair[action_name],
                        }, separators=(",", ":"), allow_nan=False) + "\n")
                        progress.flush()
                    samples.append({"root_id": root["id"], "seed_cluster": root["seed"],
                                    "phase": root["phase"], "world_index": world_index,
                                    "pair": pair})

    by_root: dict[str, list[dict]] = {root["id"]: [] for root in roots}
    for sample in samples:
        by_root[sample["root_id"]].append(sample)
    root_rows = []
    for root in roots:
        cells = by_root[root["id"]]
        deltas = [cell["pair"]["current"]["wdl"] - cell["pair"]["static"]["wdl"]
                  for cell in cells]
        spread = [cell["pair"]["current"]["spread"] - cell["pair"]["static"]["spread"]
                  for cell in cells]
        root_rows.append({"root_id": root["id"], "seed_cluster": root["seed"],
                          "phase": root["phase"], "changed": root["changed"],
                          "worlds": len(cells), "mean_mp_delta": statistics.fmean(deltas) if deltas else 0.0,
                          "mean_spread_delta": statistics.fmean(spread) if spread else 0.0})
    by_cluster: dict[int, list[float]] = {}
    for row in root_rows:
        by_cluster.setdefault(int(row["seed_cluster"]), []).append(float(row["mean_mp_delta"]))
    cluster_means = [statistics.fmean(by_cluster[cluster]) for cluster in sorted(by_cluster)]
    all_deltas = [sample["pair"]["current"]["wdl"] - sample["pair"]["static"]["wdl"]
                  for sample in samples]
    transitions = {"current_win_static_nonwin": sum(delta > 0 for delta in all_deltas),
                   "tie": sum(delta == 0 for delta in all_deltas),
                   "current_nonwin_static_win": sum(delta < 0 for delta in all_deltas)}
    ci = bootstrap_ci(cluster_means)
    mean_mp = statistics.fmean(cluster_means)
    mean_spread = statistics.fmean(float(row["mean_spread_delta"]) for row in root_rows)
    value_gate = len(changed) >= MIN_CHANGED_ROOTS and terminal_games == len(changed) * WORLDS_PER_CHANGED_ROOT * 2 and mean_mp > 0 and ci[0] > 0
    summary = {
        "experiment": "M1332", "status": "LOCAL_VALUE_SIGNAL" if value_gate else "CLOSED_NO_VALUE_SIGNAL",
        "source_clusters": 40, "selected_roots": len(roots), "changed_roots": len(changed),
        "activation_fraction": len(changed) / len(roots), "changed_by_phase": {
            phase: sum(root["changed"] and root["phase"] == phase for root in roots)
            for phase, _, _ in PHASES},
        "worlds_per_changed_root": WORLDS_PER_CHANGED_ROOT,
        "terminal_games": terminal_games, "all_terminal_replays_passed": True,
        "paired_wdl_transition_counts": transitions,
        "mean_match_point_delta_all_roots": mean_mp,
        "source_cluster_bootstrap_ci95": ci,
        "mean_spread_delta_all_roots": mean_spread,
        "mean_terminal_game_seconds": statistics.fmean(game_times),
        "max_terminal_game_seconds": max(game_times),
        "elapsed_seconds": time.perf_counter() - started,
        "root_rows": root_rows,
        "adapter_smoke_passed": True, "adapter_smoke_elapsed_ms": smoke_result.elapsed_ms,
        "hidden_worlds_and_traces_written": False, "strength_inference": False,
        "freeze_sha256": digest(STEMS["freeze"]), "roots_sha256": digest(STEMS["roots"]),
        "screen_sha256": digest(STEMS["screen"]), "progress_sha256": digest(STEMS["progress"]),
    }
    write_json(STEMS["summary"], summary)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--screen-only", action="store_true")
    modes.add_argument("--terminal-only", action="store_true")
    arguments = parser.parse_args()
    raise SystemExit(run(screen_only=arguments.screen_only))
