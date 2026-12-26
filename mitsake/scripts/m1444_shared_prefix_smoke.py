"""M1444: correctness smoke for shared-prefix paired Macondo games.

The two SearchAgents are independently instantiated with the same configuration
and seed. While public states agree, a Macondo move is requested once and
replayed to both arms. Search decisions are requested from each agent. At the
first disagreement, both arms continue independently from their own states.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import _MacondoAgent, _search_agent
from scrabble_engine.macondo_opponents import (
    assert_panel_ready,
    get_macondo_opponent,
    macondo_shell_executable,
)
from scrabble_engine.moves import Move
from scrabble_engine.native_bridge import native_list_plays
import scrabble_native

DEFAULT_MACONDO = ROOT.parent / ".tools" / "macondo-v1.0.8" / "unpacked"
OUT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1444_smoke.json"
FREEZE = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1444_source_freeze_v4.json"
HELPER = ROOT.parent / ".tools" / "macondo-cgp-bot.exe"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_paths(cwd: Path, exe: Path, helper: Path) -> list[Path]:
    return [Path(__file__).resolve(), ROOT.parent / "ai-vault-scrabble/AI_Vault/experiments/M1444_shared_prefix_preregistration.md",
            ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/board.py",
            ROOT / "scrabble_engine/tiles.py", ROOT / "scrabble_engine/rules.py",
            ROOT / "scrabble_engine/lexicon.py", ROOT / "scrabble_engine/moves.py",
            ROOT / "scrabble_engine/agents.py",
            ROOT / "scrabble_engine/macondo_match.py", ROOT / "scrabble_engine/macondo_opponents.py",
            ROOT / "scrabble_engine/macondo_move.py", ROOT / "scrabble_engine/macondo_cgp.py",
            ROOT / "scrabble_engine/macondo_client.py", ROOT / "scrabble_engine/native_bridge.py",
            ROOT.parent / ".tools/cgp-helper-v108-build/main.go",
            ROOT.parent / ".tools/cgp-helper-v108-build/go.mod",
            ROOT.parent / ".tools/cgp-helper-v108-build/go.sum",
            Path(scrabble_native.__file__).resolve(),
            default_lexicon_path(), exe, helper,
            cwd / "data/strategy/default/winpct.csv"]


def freeze(cwd: Path, exe: Path, helper: Path) -> None:
    paths = frozen_paths(cwd, exe, helper)
    expected = {str(p.relative_to(ROOT.parent)) if p.is_relative_to(ROOT.parent) else str(p): sha(p)
                for p in paths}
    data = {"experiment": "M1444", "git_head": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT.parent, text=True).strip(),
        "sha256": expected}
    if FREEZE.exists():
        raise SystemExit(f"refusing to overwrite {FREEZE}")
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def verify(cwd: Path, exe: Path, helper: Path) -> None:
    expected = json.loads(FREEZE.read_text(encoding="utf-8"))["sha256"]
    actual = {str(p.relative_to(ROOT.parent)) if p.is_relative_to(ROOT.parent) else str(p): sha(p)
              for p in frozen_paths(cwd, exe, helper)}
    if expected != actual:
        raise RuntimeError("M1444 frozen source, native build, lexicon, or Macondo mismatch")


def move_key(move: Move) -> tuple:
    return (move.kind, move.placement_key(), move.exchange)


def macondo_move(game: Game, *, spec, exe: Path, cwd: Path, helper: Path) -> tuple[Move, float]:
    agent = _MacondoAgent(game, spec=spec, macondo_exe=exe, macondo_cwd=cwd,
                          lua_script=None, cgp_bot_exe=helper)
    start = time.perf_counter()
    move = agent.choose(game.public_view(game.turn))
    return move, (time.perf_counter() - start) * 1000.0


def run_seed(seed: int, lex, spec, exe: Path, cwd: Path, helper: Path,
             *, force_first_divergence: bool = False) -> dict:
    left_game = Game.new(lex, seed=seed)
    right_game = copy.deepcopy(left_game)
    left_agent = _search_agent(seed, candidates=6, trials=4, rollout_depth=1)
    right_agent = _search_agent(seed, candidates=6, trials=4, rollout_depth=1)
    search_seat = 0
    shared_plies = 0
    shared_opponent_calls = 0
    independently_called_opponent_turns = 0
    first_divergence = None
    fixture_forced = False
    left_search_ms = right_search_ms = 0.0
    left_opp_ms = right_opp_ms = host_ms = 0.0

    for ply in range(240):
        live = [not left_game.over, not right_game.over]
        if not any(live):
            break
        same = live == [True, True] and left_game.turn == right_game.turn
        if same:
            # Equality here includes all referee state, including both hidden
            # racks and bag order; these are internal test comparisons only.
            same = (left_game.board.grid == right_game.board.grid
                    and left_game.racks == right_game.racks
                    and left_game.bag == right_game.bag
                    and left_game.scores == right_game.scores
                    and left_game.consecutive_zeros == right_game.consecutive_zeros
                    and left_game.history == right_game.history
                    and left_game.endgame_mode == right_game.endgame_mode)
        if same:
            actor = left_game.turn
            if actor == search_seat:
                t0 = time.perf_counter()
                left_move = left_agent.choose(left_game.public_view(actor))
                left_elapsed = (time.perf_counter() - t0) * 1000.0
                t1 = time.perf_counter()
                right_move = right_agent.choose(right_game.public_view(actor))
                right_elapsed = (time.perf_counter() - t1) * 1000.0
                if force_first_divergence and not fixture_forced:
                    alternative = next((move for move in native_list_plays(
                        right_game.board, right_game.racks[actor], right_game.lexicon)
                        if move_key(move) != move_key(left_move)), None)
                    if alternative is None:
                        raise RuntimeError("M1444 branch fixture found no alternate legal play")
                    right_move = alternative
                    fixture_forced = True
                left_search_ms += left_elapsed
                right_search_ms += right_elapsed
                host_ms += left_elapsed + right_elapsed
                left_game.apply(left_move)
                right_game.apply(right_move)
                shared_plies += 1
                if move_key(left_move) != move_key(right_move):
                    first_divergence = {"ply": ply, "actor": "mitsake",
                                        "forced_fixture": fixture_forced}
            else:
                move, elapsed = macondo_move(left_game, spec=spec, exe=exe,
                                             cwd=cwd, helper=helper)
                left_game.apply(move)
                right_game.apply(move)
                shared_plies += 1
                shared_opponent_calls += 1
                left_opp_ms += elapsed
                right_opp_ms += elapsed
                host_ms += elapsed
        else:
            # Once policy actions diverge, resume ordinary independent games.
            for game, agent, side in ((left_game, left_agent, 0),
                                      (right_game, right_agent, 1)):
                if game.over:
                    continue
                actor = game.turn
                if actor == search_seat:
                    start = time.perf_counter()
                    move = agent.choose(game.public_view(actor))
                    elapsed = (time.perf_counter() - start) * 1000.0
                    if side == 0:
                        left_search_ms += elapsed
                    else:
                        right_search_ms += elapsed
                else:
                    move, elapsed = macondo_move(game, spec=spec, exe=exe,
                                                 cwd=cwd, helper=helper)
                    if side == 0:
                        left_opp_ms += elapsed
                    else:
                        right_opp_ms += elapsed
                    independently_called_opponent_turns += 1
                host_ms += elapsed
                game.apply(move)
    else:
        raise RuntimeError(f"M1444 turn bound exceeded for seed {seed}")

    if not left_game.over or not right_game.over:
        raise RuntimeError(f"M1444 did not reach two terminal games for seed {seed}")
    same_sequence = first_divergence is None
    same_terminal = (left_game.scores == right_game.scores
                     and left_game.end_reason == right_game.end_reason)
    return {
        "seed": seed,
        "shared_plies": shared_plies,
        "shared_opponent_calls": shared_opponent_calls,
        "independently_called_opponent_turns": independently_called_opponent_turns,
        "first_divergence": first_divergence,
        "forced_fixture_applied": fixture_forced,
        "identical_action_sequence": same_sequence,
        "identical_terminal_result": same_terminal,
        "left_scores": left_game.scores,
        "right_scores": right_game.scores,
        "left_end_reason": left_game.end_reason,
        "right_end_reason": right_game.end_reason,
        "left_search_decision_ms": left_search_ms,
        "right_search_decision_ms": right_search_ms,
        "left_opponent_decision_ms_charged": left_opp_ms,
        "right_opponent_decision_ms_charged": right_opp_ms,
        "shared_host_wall_ms": host_ms,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=14449101)
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit(f"refusing to overwrite {args.output}")
    spec = get_macondo_opponent("macondo-hasty-cgp")
    assert_panel_ready(spec)
    cwd = args.macondo_dir.resolve()
    exe = macondo_shell_executable(cwd)
    if not exe.is_file():
        raise FileNotFoundError(exe)
    if not HELPER.is_file():
        raise FileNotFoundError(HELPER)
    if args.freeze:
        freeze(cwd, exe, HELPER)
        return 0
    verify(cwd, exe, HELPER)
    lex = get_cached_lexicon(str(default_lexicon_path()))
    identical = run_seed(args.seed, lex, spec, exe, cwd, HELPER)
    branch = run_seed(args.seed, lex, spec, exe, cwd, HELPER, force_first_divergence=True)
    result = {"identical_policy": identical, "forced_branch_fixture": branch}
    result.update({"experiment": "M1444", "stage": "identical_policy_smoke",
                   "strength_inference_permitted": False})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if (not identical["identical_action_sequence"] or not identical["identical_terminal_result"]
            or not branch["forced_fixture_applied"] or branch["first_divergence"] is None):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
