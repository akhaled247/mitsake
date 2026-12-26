from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1399_cheap_serious_suffix_calibration_results.json"
PROGRESS = EXP / "M1399_cheap_serious_suffix_calibration_progress.jsonl"
PREREG = EXP / "M1399_cheap_serious_suffix_calibration_preregistration.md"
ROOT_SEEDS = tuple(range(13990101, 13990113))
WORLD_COUNT = 2
DECISION_MS = 2000
MACONDO = REPO / ".tools/macondo-v1.0.8/unpacked/macondo-zig.exe"
MACONDO_DATA = REPO / ".tools/macondo-v1.0.8/unpacked/data"
MACONDO_MODEL = MACONDO_DATA / "strategy/default/models/macondo-tf/1/model.onnx"

sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import m1328_disagreement_macondo_terminal_pilot as prior  # noqa: E402
from scrabble_engine.endgame import _utility  # noqa: E402
from scrabble_engine.macondo_cgp import game_to_cgp  # noqa: E402
from scrabble_engine.macondo_move import parse_macondo_play_line  # noqa: E402
from scrabble_engine.moves import notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402
from scrabble_engine.m683_rollout import physical_assignment  # noqa: E402


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def source_freeze() -> dict:
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG,
        Path(prior.__file__).resolve(),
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
        "source_sha256": {path.relative_to(REPO).as_posix(): sha256(path) for path in paths},
        "native_extension_sha256": sha256(Path(scrabble_native.__file__).resolve()),
        "macondo_binary_sha256": sha256(MACONDO),
        "macondo_model_sha256": sha256(MACONDO_MODEL),
    }


def static_terminal(view, hidden, bag, root_move, world_id):
    game_seed = terminal_seed(world_id)
    game = prior.make_root_game(view, hidden, bag, game_seed)
    trace = []

    def apply(move, player, is_root=False):
        action = notation(game.board, move)
        game.apply(move)
        score = int(game.history[-1]["score"])
        if score != int(move.score):
            raise RuntimeError("static suffix score disagreed with applied move")
        game.assert_tile_invariant()
        trace.append({"player": player, "action": action, "score": score, "root": is_root})

    apply(root_move, 0, is_root=True)
    for _ in range(120):
        if game.over:
            break
        player = game.turn
        best = native_best_play(game.board, game.racks[player], view.lexicon).best
        apply(best if best is not None else pass_move(), player)
    if not game.over:
        raise RuntimeError("static terminal suffix exceeded 120 turns")
    spread = int(_utility(game, 0))
    outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
    return {"trace": trace, "spread": spread, "outcome": outcome, "game": game}


def world_seed(root_seed: int, world_index: int) -> int:
    label = f"M1399:{root_seed}:{world_index}"
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "big")


def terminal_seed(world_id: str) -> int:
    return int.from_bytes(hashlib.sha256(f"M1328:game:{world_id}".encode()).digest()[:8], "big")


def main() -> int:
    if OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1399 output/progress")
    if not PREREG.is_file() or not MACONDO.is_file() or not MACONDO_MODEL.is_file():
        raise RuntimeError("preregistration or pinned local Macondo assets missing")
    source = source_freeze()
    (EXP / "M1399_source_freeze.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    lexicon = prior.get_cached_lexicon(prior.default_lexicon_path())
    started = time.perf_counter()
    roots = []
    for seed in ROOT_SEEDS:
        root = prior.collect_root(seed, lexicon)
        if root is None:
            raise RuntimeError(f"fresh root collection failed for {seed}")
        roots.append(root)
    changed = [root for root in roots if root["changed"]]
    base = {
        "experiment": "M1399",
        "source_freeze": source,
        "root_seeds": list(ROOT_SEEDS),
        "roots": len(roots),
        "changed_roots": len(changed),
        "worlds_per_changed_root": WORLD_COUNT,
        "maximum_terminal_continuations": len(changed) * WORLD_COUNT * 4,
        "decision_ms": DECISION_MS,
        "strength_inference": False,
    }
    if len(changed) < 4:
        summary = {**base, "status": "STOP_LOW_ACTIVATION", "terminal_continuations": 0,
                   "elapsed_seconds": time.perf_counter() - started}
        OUTPUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        return 0

    records = []
    with prior.MacondoSiuClient(
        MACONDO, data_path=MACONDO_DATA, lexicon="NWL23", letter_distribution="english",
        threads=4, model="macondo-tf", onnx_threads=4, startup_timeout=60.0,
    ) as client:
        smoke_root = changed[0]
        smoke_seed = world_seed(int(smoke_root["seed"]), 99)
        smoke_hidden, smoke_bag = physical_assignment(
            smoke_root["view"].unseen, smoke_root["view"].opponent_rack_size, smoke_seed
        )
        smoke_game = prior.make_root_game(smoke_root["view"], smoke_hidden, smoke_bag, smoke_seed)
        smoke = client.search(
            game_to_cgp(smoke_game, on_turn=0, lexicon="NWL23"), mode="auto",
            movetime_ms=DECISION_MS, seed=smoke_seed, timeout=15.0,
            hard_deadline_at=time.perf_counter() + DECISION_MS / 1000,
            stop_reserve_ms=20.0, stop_grace_ms=250.0,
        )
        smoke_move = parse_macondo_play_line(smoke_game.board, smoke.bestmove, lexicon)
        smoke_game.apply(smoke_move)
        smoke_game.assert_tile_invariant()

        for root in changed:
            view = root["view"]
            for wi in range(WORLD_COUNT):
                sid = int(root["seed"])
                assignment = world_seed(sid, wi)
                hidden, bag = physical_assignment(view.unseen, view.opponent_rack_size, assignment)
                world_id = f"{sid}:{wi}"
                row = {"root_seed": sid, "world_index": wi, "cheap": {}, "serious": {}}
                with PROGRESS.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps({"root_seed": sid, "world_index": wi, "status": "STARTED"}) + "\n")
                for suffix, play in (
                    ("cheap", lambda move: static_terminal(view, hidden, bag, move, world_id)),
                    ("serious", lambda move: prior.play_terminal(view, hidden, bag, move, world_id, client)),
                ):
                    for action_name in ("current", "static"):
                        game_started = time.perf_counter()
                        result = play(root[action_name])
                        replay_seed = terminal_seed(world_id)
                        prior.replay_check(view, hidden, bag, replay_seed, root[action_name], result)
                        row[suffix][action_name] = {
                            "outcome": result["outcome"],
                            "mp": prior.wdl(result["outcome"]),
                            "spread": int(result["spread"]),
                            "seconds": round(time.perf_counter() - game_started, 4),
                        }
                records.append(row)
                with PROGRESS.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(row, sort_keys=True) + "\n")

    by_root = {int(root["seed"]): [] for root in changed}
    for row in records:
        by_root[row["root_seed"]].append(row)
    per_root = []
    for root in roots:
        if not root["changed"]:
            per_root.append({"seed": int(root["seed"]), "changed": False,
                             "cheap_delta_mp": 0.0, "serious_delta_mp": 0.0,
                             "cheap_delta_spread": 0.0, "serious_delta_spread": 0.0})
            continue
        worlds = by_root[int(root["seed"])]
        deltas = {}
        for suffix in ("cheap", "serious"):
            deltas[f"{suffix}_delta_mp"] = statistics.fmean(
                row[suffix]["current"]["mp"] - row[suffix]["static"]["mp"] for row in worlds
            )
            deltas[f"{suffix}_delta_spread"] = statistics.fmean(
                row[suffix]["current"]["spread"] - row[suffix]["static"]["spread"] for row in worlds
            )
        per_root.append({"seed": int(root["seed"]), "changed": True, **deltas})
    informative = [row for row in per_root if row["changed"] and
                   abs(row["cheap_delta_mp"]) >= 0.25 and abs(row["serious_delta_mp"]) >= 0.25]
    agreement = (
        sum(math.copysign(1, row["cheap_delta_mp"]) == math.copysign(1, row["serious_delta_mp"])
            for row in informative) / len(informative)
        if len(informative) >= 6 else None
    )
    agreement_ci = prior.bootstrap_ci(
        [float(math.copysign(1, row["cheap_delta_mp"]) == math.copysign(1, row["serious_delta_mp"]))
         for row in informative], 13990123
    ) if len(informative) >= 6 else None
    changed_rows = [row for row in per_root if row["changed"]]
    corr = None
    if len(changed_rows) >= 2:
        xs = [row["cheap_delta_mp"] for row in changed_rows]
        ys = [row["serious_delta_mp"] for row in changed_rows]
        corr = statistics.correlation(xs, ys) if len(set(xs)) > 1 and len(set(ys)) > 1 else None
    advance = len(informative) >= 6 and agreement is not None and agreement >= 0.70 and agreement_ci[0] > 0.50
    transitions = {}
    for suffix in ("cheap", "serious"):
        better = tied = worse = 0
        for row in records:
            delta = row[suffix]["current"]["mp"] - row[suffix]["static"]["mp"]
            better += delta > 0
            tied += delta == 0
            worse += delta < 0
        transitions[suffix] = {"current_better": better, "tie": tied, "static_better": worse}
    summary = {
        **base,
        "status": "ADVANCE_CALIBRATION" if advance else "CLOSED_PROXY_NOT_VALIDATED",
        "terminal_continuations": len(records) * 4,
        "terminal_replays_passed": True,
        "adapter_smoke_elapsed_ms": round(smoke.elapsed_ms, 3),
        "informative_roots": len(informative),
        "sign_agreement": agreement,
        "sign_agreement_root_bootstrap_ci95": agreement_ci,
        "all_changed_root_mp_delta_correlation": corr,
        "all_root_mean_cheap_delta_mp": statistics.fmean(row["cheap_delta_mp"] for row in per_root),
        "all_root_mean_serious_delta_mp": statistics.fmean(row["serious_delta_mp"] for row in per_root),
        "all_root_mean_cheap_delta_spread": statistics.fmean(row["cheap_delta_spread"] for row in per_root),
        "all_root_mean_serious_delta_spread": statistics.fmean(row["serious_delta_spread"] for row in per_root),
        "paired_world_transitions": transitions,
        "root_results": per_root,
        "mean_terminal_seconds": statistics.fmean(
            row[suffix][action]["seconds"] for row in records
            for suffix in ("cheap", "serious") for action in ("current", "static")
        ),
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "hidden_worlds_and_traces_written": False,
        "strength_inference": False,
    }
    OUTPUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
