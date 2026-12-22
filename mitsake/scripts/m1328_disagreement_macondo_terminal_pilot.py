"""M1328 paired current-vs-static root continuations against local Macondo."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1328_disagreement_macondo_terminal_pilot_preregistration.md"
OUTPUT = EXP / "M1328_disagreement_macondo_terminal_pilot_summary.json"
ROOT_SEEDS = tuple(range(13280001, 13280017))
MIN_CHANGED = 4
WORLDS = 4
DECISION_MS = 2000
MACONDO = REPO / ".tools/macondo-v1.0.8/unpacked/macondo-zig.exe"
MACONDO_DATA = REPO / ".tools/macondo-v1.0.8/unpacked/data"
MACONDO_MODEL = MACONDO_DATA / "strategy/default/models/macondo-tf/1/model.onnx"
MACONDO_THREADS = 4

sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import _utility  # noqa: E402
from scrabble_engine.game import Game, PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.macondo_cgp import game_to_cgp  # noqa: E402
from scrabble_engine.macondo_move import parse_macondo_play_line  # noqa: E402
from scrabble_engine.macondo_siu import MacondoSiuClient  # noqa: E402
from scrabble_engine.moves import Move, notation, pass_move, tie_key  # noqa: E402
from scrabble_engine.native_bridge import native_best_play, native_list_plays  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402
from scrabble_engine.m683_rollout import physical_assignment, _tile  # noqa: E402


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def source_freeze() -> dict:
    import scrabble_native

    files = (
        Path(__file__).resolve(), PREREG,
        ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/game.py",
        ROOT / "scrabble_engine/macondo_cgp.py",
        ROOT / "scrabble_engine/macondo_move.py",
        ROOT / "scrabble_engine/macondo_siu.py",
        ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_engine/m683_rollout.py",
        REPO / "mitsake/scrabble_native/src/lib.rs",
    )
    return {
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
            capture_output=True, text=True,
        ).stdout.strip(),
        "source_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in files},
        "native_extension_sha256": digest(Path(scrabble_native.__file__).resolve()),
        "macondo": {
            "revision": "v1.0.8+NWL23",
            "binary_sha256": digest(MACONDO),
            "model_sha256": digest(MACONDO_MODEL),
        },
    }


def search_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=float(DECISION_MS),
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def collect_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            legal = native_list_plays(view.board, view.rack, lexicon)
            if not legal:
                return None
            static = max(legal, key=lambda move: (move.score, tie_key(move)))
            current = search_agent(seed * 101 + ply).choose(view)
            return {"seed": seed, "ply": ply, "view": view,
                    "current": current, "static": static,
                    "changed": current.placement_key() != static.placement_key()}
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def make_root_game(view: PublicView, hidden: tuple[str, ...], bag: tuple[str, ...], seed: int) -> Game:
    game = Game(view.lexicon, seed=0, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.turn = 0
    game.scores = [int(view.scores[0]), int(view.scores[1])]
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.racks[0] = list(view.rack)
    game.racks[1] = [_tile(token) for token in hidden]
    game.bag = [_tile(token) for token in reversed(bag)]
    game.rng = random.Random(seed)
    game.assert_tile_invariant()
    return game


def play_terminal(view: PublicView, hidden: tuple[str, ...], bag: tuple[str, ...],
                  root: Move, world_id: str, client: MacondoSiuClient) -> dict:
    rng_seed = int.from_bytes(hashlib.sha256(f"M1328:game:{world_id}".encode()).digest()[:8], "big")
    game = make_root_game(view, hidden, bag, rng_seed)
    trace = []

    def apply(move: Move, player: int, *, is_root: bool = False) -> None:
        action = notation(game.board, move)
        game.apply(move)
        # A rackout settles rack value after the scored play. History stores
        # the independently applied move score before that settlement.
        score = int(game.history[-1]["score"])
        if score != int(move.score):
            raise RuntimeError("candidate transition score differs from independent scoring")
        game.assert_tile_invariant()
        trace.append({"player": player, "action": action, "score": score, "root": is_root})

    apply(root, 0, is_root=True)
    actor_agent = search_agent(int.from_bytes(hashlib.sha256(
        f"M1328:actor:{world_id}".encode()).digest()[:8], "big"))
    for turn_index in range(120):
        if game.over:
            break
        player = game.turn
        if player == 0:
            move = actor_agent.choose(game.public_view(0))
        else:
            cgp = game_to_cgp(game, on_turn=1, lexicon="NWL23")
            seed = int.from_bytes(hashlib.sha256(
                f"M1328:macondo:{world_id}:{turn_index}".encode()).digest()[:8], "big")
            result = client.search(
                cgp,
                mode="auto",
                movetime_ms=DECISION_MS,
                seed=seed,
                timeout=15.0,
                hard_deadline_at=time.perf_counter() + DECISION_MS / 1000.0,
                stop_reserve_ms=20.0,
                stop_grace_ms=250.0,
            )
            move = parse_macondo_play_line(game.board, result.bestmove, view.lexicon)
        apply(move, player)
    if not game.over:
        raise RuntimeError("terminal suffix exceeded the 120-turn limit")
    spread = int(_utility(game, 0))
    outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
    return {"trace": trace, "spread": spread, "outcome": outcome,
            "terminal": True, "turns": len(trace), "game": game}


def replay_check(view: PublicView, hidden: tuple[str, ...], bag: tuple[str, ...],
                 seed: int, root: Move, result: dict) -> None:
    game = make_root_game(view, hidden, bag, seed)
    for index, event in enumerate(result["trace"]):
        if int(event["player"]) != game.turn:
            raise RuntimeError("terminal trace player-to-move mismatch")
        player = game.turn
        move = parse_macondo_play_line(game.board, event["action"], view.lexicon)
        game.apply(move)
        if int(game.history[-1]["score"]) != int(event["score"]):
            raise RuntimeError("terminal trace score mismatch")
        game.assert_tile_invariant()
        if index == 0 and move.placement_key() != root.placement_key():
            raise RuntimeError("fixed root action was not replayed")
    if not game.over:
        raise RuntimeError("terminal trace did not finish the game")
    if int(_utility(game, 0)) != int(result["spread"]):
        raise RuntimeError("terminal replay spread mismatch")


def wdl(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def bootstrap_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    means = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(20_000)
    )
    return [means[499], means[19499]]


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    if not PREREG.is_file():
        raise SystemExit("M1328 preregistration missing")
    for path in (MACONDO, MACONDO_MODEL):
        if not path.is_file():
            raise RuntimeError(f"pinned local Macondo asset is missing: {path}")
    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.perf_counter()
    roots = []
    for seed in ROOT_SEEDS:
        row = collect_root(seed, lexicon)
        if row is None:
            raise RuntimeError("fresh public root collection failed")
        roots.append(row)
    changed = [row for row in roots if row["changed"]]
    base_summary = {
        "experiment": "M1328",
        "source_freeze": source_freeze(),
        "root_seeds": list(ROOT_SEEDS),
        "roots": len(roots),
        "changed_roots": len(changed),
        "activation_fraction": len(changed) / len(roots),
        "terminal_worlds_per_changed_root": WORLDS,
        "clock_ms_per_decision": DECISION_MS,
        "strength_inference": False,
    }
    samples = []
    terminal_games = 0
    with MacondoSiuClient(
        MACONDO,
        data_path=MACONDO_DATA,
        lexicon="NWL23",
        letter_distribution="english",
        threads=MACONDO_THREADS,
        model="macondo-tf",
        onnx_threads=4,
        startup_timeout=60.0,
    ) as client:
        smoke_root = roots[0]
        smoke_seed = int.from_bytes(hashlib.sha256(
            f"M13280211:adapter-smoke:{smoke_root['seed']}".encode()).digest()[:8], "big")
        smoke_hidden, smoke_bag = physical_assignment(
            smoke_root["view"].unseen, smoke_root["view"].opponent_rack_size, smoke_seed
        )
        smoke_game = make_root_game(smoke_root["view"], smoke_hidden, smoke_bag, smoke_seed)
        smoke_cgp = game_to_cgp(smoke_game, on_turn=0, lexicon="NWL23")
        smoke_result = client.search(
            smoke_cgp,
            mode="auto",
            movetime_ms=DECISION_MS,
            seed=smoke_seed,
            timeout=15.0,
            hard_deadline_at=time.perf_counter() + DECISION_MS / 1000.0,
            stop_reserve_ms=20.0,
            stop_grace_ms=250.0,
        )
        smoke_move = parse_macondo_play_line(smoke_game.board, smoke_result.bestmove, lexicon)
        smoke_game.apply(smoke_move)
        if int(smoke_game.history[-1]["score"]) != int(smoke_move.score):
            raise RuntimeError("Macondo adapter smoke score mismatch")
        smoke_game.assert_tile_invariant()
        base_summary["macondo_adapter_smoke_passed"] = True
        base_summary["macondo_adapter_smoke_elapsed_ms"] = smoke_result.elapsed_ms

        if len(changed) < MIN_CHANGED:
            result = {**base_summary, "status": "STOP_LOW_ACTIVATION_NO_TERMINAL_WORLDS",
                      "terminal_games": 0, "elapsed_seconds": time.perf_counter() - started}
            OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(result, indent=2))
            return 0

        for root in changed:
            for world_index in range(WORLDS):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    f"M13280210:{root['seed']}:{world_index}".encode()).digest()[:8], "big")
                hidden, bag = physical_assignment(
                    root["view"].unseen, root["view"].opponent_rack_size, assignment_seed
                )
                world_id = f"{root['seed']}:{world_index}"
                pair = {}
                for action_name in ("current", "static"):
                    game_started = time.perf_counter()
                    result = play_terminal(root["view"], hidden, bag, root[action_name], world_id, client)
                    replay_seed = int.from_bytes(hashlib.sha256(
                        f"M1328:game:{world_id}".encode()).digest()[:8], "big")
                    replay_check(root["view"], hidden, bag, replay_seed, root[action_name], result)
                    terminal_games += 1
                    pair[action_name] = {
                        "outcome": result["outcome"],
                        "wdl": wdl(result["outcome"]),
                        "spread": int(result["spread"]),
                        "game_seconds": time.perf_counter() - game_started,
                        "turns": len(result["trace"]),
                    }
                samples.append({"root_seed": root["seed"], "world": world_index, "pair": pair})

    root_delta = {int(row["seed"]): {"mp": 0.0, "spread": 0.0, "samples": 0} for row in roots}
    transitions = {"current_win_static_nonwin": 0, "tie": 0, "current_nonwin_static_win": 0}
    for sample in samples:
        current = sample["pair"]["current"]
        static = sample["pair"]["static"]
        row = root_delta[int(sample["root_seed"])]
        row["mp"] += float(current["wdl"]) - float(static["wdl"])
        row["spread"] += int(current["spread"]) - int(static["spread"])
        row["samples"] += 1
        if current["wdl"] > static["wdl"]:
            transitions["current_win_static_nonwin"] += 1
        elif current["wdl"] < static["wdl"]:
            transitions["current_nonwin_static_win"] += 1
        else:
            transitions["tie"] += 1
    per_root = []
    for root in roots:
        row = root_delta[int(root["seed"])]
        divisor = row["samples"] or 1
        per_root.append({"seed": int(root["seed"]), "changed": bool(root["changed"]),
                         "worlds": int(row["samples"]), "mean_mp_delta": row["mp"] / divisor,
                         "mean_spread_delta": row["spread"] / divisor})
    cluster_values = [float(row["mean_mp_delta"]) for row in per_root]
    ci = bootstrap_ci(cluster_values, 13280123)
    mean_mp = statistics.fmean(cluster_values)
    mean_spread = statistics.fmean(float(row["mean_spread_delta"]) for row in per_root)
    signal = mean_mp > 0 and ci[0] > 0
    result = {
        **base_summary,
        "status": "LOCAL_VALUE_SIGNAL" if signal else "CLOSED_NO_VALUE_SIGNAL",
        "terminal_games": terminal_games,
        "all_terminal_replays_passed": True,
        "paired_wdl_transition_counts": transitions,
        "mean_match_point_delta_all_roots_including_zeros": mean_mp,
        "root_cluster_bootstrap_ci95": ci,
        "mean_spread_delta_all_roots_including_zeros": mean_spread,
        "root_clusters": per_root,
        "mean_terminal_game_seconds": statistics.fmean(
            item["pair"][action]["game_seconds"] for item in samples for action in ("current", "static")
        ),
        "max_terminal_game_seconds": max(
            item["pair"][action]["game_seconds"] for item in samples for action in ("current", "static")
        ),
        "elapsed_seconds": time.perf_counter() - started,
        "hidden_worlds_and_traces_written": False,
        "strength_inference": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

