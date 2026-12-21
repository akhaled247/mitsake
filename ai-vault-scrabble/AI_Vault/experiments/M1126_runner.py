"""Windows-side launcher and replay auditor for the local Quackle feasibility route."""
from __future__ import annotations

import argparse
import json
import math
import os
import shlex
import subprocess
import sys
import time
from functools import lru_cache
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
TOOLS = ROOT / ".tools" / "quackle-35e11bb"
TOOLS_WSL = "/mnt/c/GitHub/scrabble/.tools/quackle-35e11bb"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ROLLOUT_DEPTH = int(os.environ.get("M1126_ROLLOUT_DEPTH", "1"))
if ROLLOUT_DEPTH not in (1, 2):
    raise ValueError("M1126_ROLLOUT_DEPTH must be 1 or 2")
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import DISTRIBUTION, Tile, make_bag


@lru_cache(maxsize=1)
def lexicon():
    return load_wordlist(ROOT / "mitsake" / "lexicons" / "nwl23.txt")


def run_exit_probes() -> dict:
    ok = subprocess.run(["wsl.exe", "--exec", "bash", "-c", "exit 0"], check=False)
    bad = subprocess.run(["wsl.exe", "--exec", "bash", "-c", "exit 37"], check=False)
    result = {"zero_returncode": ok.returncode, "nonzero_returncode": bad.returncode}
    if ok.returncode != 0 or bad.returncode != 37:
        raise RuntimeError(f"WSL child return-code propagation failed: {result}")
    return result


def replay_view(view: dict, action: dict, lexicon) -> tuple[list[list[str | None]], list[int], int]:
    actor = int(view["actor_seat"])
    rack = [Tile(ch.upper(), ch == ch.lower() or ch == "?") if ch == "?" else Tile(ch.upper(), ch.islower()) for ch in view["rack"]]
    unseen = Counter({str(k): int(v) for k, v in view["unseen"].items() if int(v) > 0})
    bag_count = int(view["bag_count"])
    opponent_size = int(view["opponent_rack_size"])
    if sum(unseen.values()) != bag_count + opponent_size:
        raise ValueError("unseen inventory does not reconcile with bag and opponent rack size")
    remaining = Counter(unseen)
    bag_tokens: list[Tile] = []
    for token in sorted(remaining):
        count = min(remaining[token], bag_count - len(bag_tokens))
        bag_tokens.extend(Tile("A" if token == "?" else token, token == "?") for _ in range(count))
    if len(bag_tokens) != bag_count:
        raise ValueError("could not construct public-consistent bag for legal replay")
    for tile in bag_tokens:
        remaining["?" if tile.is_blank else tile.letter] -= 1
    opponent = [Tile("A" if token == "?" else token, token == "?") for token, count in remaining.items() for _ in range(count)]

    game = Game(lexicon, seed=0)
    board = Board()
    board.grid = [[None if ch == "." else Tile(ch.upper(), ch.islower()) for ch in row] for row in view["board"]]
    board._placed_count = sum(cell is not None for row in board.grid for cell in row)
    game.board = board
    game.racks = [[], []]
    game.racks[actor] = rack
    game.racks[1 - actor] = opponent
    game.bag = bag_tokens
    actor_score, opponent_score = map(int, view["scores"])
    game.scores = [0, 0]
    game.scores[actor] = actor_score
    game.scores[1 - actor] = opponent_score
    game.turn = actor
    game.consecutive_zeros = int(view["consecutive_zeros"])
    if action["kind"] == "play":
        move = Move(kind="play", placements=tuple(Placement(int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"])) for p in action["placements"]), direction=action["direction"])
    elif action["kind"] == "exchange":
        move = Move(kind="exchange", exchange=tuple("?" if ch == "?" else ch.upper() for ch in action["exchange"]))
    elif action["kind"] == "pass":
        move = Move(kind="pass")
    else:
        raise ValueError(f"unknown action kind {action['kind']}")
    game.apply(move)
    return [["." if x is None else x.token() for x in row] for row in game.board.grid], game.scores, len(game.bag)


def audit_trace(path: Path) -> dict:
    words = lexicon()
    pending = None
    decisions = []
    clock_used = [0.0, 0.0]
    terminated = False
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        row = json.loads(line)
        if row.get("event") == "decision_start":
            if terminated:
                raise ValueError(f"decision recorded after terminal state at line {line_no}")
            if pending is not None:
                raise ValueError(f"start without preceding completion at line {line_no}")
            view = row.get("view", {})
            if set(view) != {"board", "rack", "unseen", "bag_count", "opponent_rack_size", "scores", "actor_seat", "consecutive_zeros", "remaining_ms"}:
                raise ValueError(f"unexpected/missing public-view fields at line {line_no}")
            actor = int(row["actor_seat"])
            expected_remaining = 60000.0 - clock_used[actor]
            if expected_remaining <= 0 or not math.isclose(float(view["remaining_ms"]), expected_remaining, abs_tol=0.01):
                raise ValueError(f"actor clock does not reconcile at line {line_no}")
            pending = row
        elif row.get("event") == "decision_complete":
            if pending is None or pending["actor_seat"] != row["actor_seat"] or pending["engine"] != row["engine"]:
                raise ValueError(f"completion does not match start at line {line_no}")
            if not row.get("valid"):
                raise ValueError(f"invalid decision at line {line_no}")
            actor = int(row["actor_seat"])
            wall_ms = float(row["wall_ms"])
            clock_used[actor] += wall_ms
            should_forfeit = clock_used[actor] > 60000.0
            if bool(row.get("clock_forfeit", False)) != should_forfeit:
                raise ValueError(f"clock-forfeit marker does not match cumulative actor wall at line {line_no}")
            if should_forfeit:
                raise ValueError(f"cumulative clock forfeit at line {line_no}")
            before_board = [list(row) for row in pending["view"]["board"]]
            after_board, scores, bag_count = replay_view(pending["view"], row["action"], words)
            game_over = bool(row.get("game_over", False))
            decisions.append({"actor": actor, "engine": row["engine"], "move": row["notation"], "wall_ms": wall_ms, "legal": True, "view": pending["view"], "before_board": before_board, "after_board": after_board, "scores_after": scores, "bag_after": bag_count, "game_over": game_over})
            terminated = game_over
            pending = None
        else:
            raise ValueError(f"unknown trace record at line {line_no}")
    if pending is not None or not decisions:
        raise ValueError("trace ends with incomplete decision or no decisions")
    for prev, nxt in zip(decisions, decisions[1:]):
        if prev["after_board"] != nxt["before_board"]:
            differences = [(r, c, prev["after_board"][r][c], nxt["before_board"][r][c]) for r in range(15) for c in range(15) if prev["after_board"][r][c] != nxt["before_board"][r][c]]
            raise ValueError(f"board continuity failure between decisions: {differences[:4]}")
        next_actor = nxt["actor"]
        expected_scores = [prev["scores_after"][next_actor], prev["scores_after"][1 - next_actor]]
        if expected_scores != nxt["view"]["scores"]:
            raise ValueError("score continuity failure")
        if prev["bag_after"] != nxt["view"]["bag_count"]:
            raise ValueError("bag continuity failure")
        if next_actor == prev["actor"]:
            raise ValueError("actor turn order did not alternate")
    return {"decisions": len(decisions), "legal_actions": len(decisions), "continuity": "board, actor, scores and bag verified", "charged_ms_by_actor": clock_used, "terminal_record": terminated}


def self_test_audit() -> dict:
    from scrabble_engine.moves import generate_plays, notation as move_notation

    words = lexicon()
    root = TOOLS / "m1093_audit_fixtures"
    root.mkdir(exist_ok=True)

    def snapshot(game: Game) -> dict:
        view = game.public_view()
        unseen = Counter(view.unseen)
        return {"board": [["." if x is None else x.token() for x in row] for row in view.board.grid],
                "rack": "".join(t.token() for t in view.rack), "unseen": dict(unseen),
                "bag_count": view.bag_count, "opponent_rack_size": view.opponent_rack_size,
                "scores": [view.scores[view.player], view.scores[1 - view.player]],
                "actor_seat": view.player, "consecutive_zeros": view.consecutive_zeros,
                "remaining_ms": 60000.0}

    def as_action(move: Move) -> dict:
        if move.kind == "play":
            return {"kind": "play", "direction": move.direction,
                    "placements": [{"row": p.row, "col": p.col, "letter": p.letter, "is_blank": p.is_blank} for p in move.placements]}
        if move.kind == "exchange": return {"kind": "exchange", "exchange": list(move.exchange)}
        return {"kind": "pass"}

    def write_trace(name: str, game: Game, moves: list[tuple[Move, float, bool]]) -> Path:
        path = root / f"{name}.jsonl"
        clock_used = [0.0, 0.0]
        with path.open("w", encoding="utf-8") as f:
            for move, wall_ms, forfeit in moves:
                view = snapshot(game)
                actor = game.turn
                view["remaining_ms"] = 60000.0 - clock_used[actor]
                notation = move_notation(game.board, move)
                if not forfeit: game.apply(move)
                terminal = game.over
                f.write(json.dumps({"event": "decision_start", "actor_seat": actor, "engine": "synthetic", "view": view}) + "\n")
                f.write(json.dumps({"event": "decision_complete", "actor_seat": actor, "engine": "synthetic", "action": as_action(move), "notation": notation,
                                    "score": move.score, "wall_ms": wall_ms, "valid": True, "clock_forfeit": forfeit, "game_over": terminal}) + "\n")
                clock_used[actor] += wall_ms
                if forfeit or terminal: break
        return path

    results = {}
    # Ordinary and blank placements use legal generator outputs from real tile inventories.
    ordinary = Game.new(words, seed=1091)
    ordinary_move = generate_plays(ordinary.board, ordinary.racks[ordinary.turn], words)[0]
    results["ordinary"] = audit_trace(write_trace("ordinary", ordinary, [(ordinary_move, 2501.0, False)]))
    blank_game = Game.new(words, seed=1092)
    bag_blank = next(i for i, tile in enumerate(blank_game.bag) if tile.is_blank)
    blank = blank_game.bag.pop(bag_blank)
    returned = blank_game.racks[blank_game.turn].pop()
    blank_game.bag.append(returned); blank_game.racks[blank_game.turn].append(blank)
    blank_move = next(m for m in generate_plays(blank_game.board, blank_game.racks[blank_game.turn], words) if any(p.is_blank for p in m.placements))
    results["blank"] = audit_trace(write_trace("blank", blank_game, [(blank_move, 100.0, False)]))

    exchange_game = Game.new(words, seed=1093)
    exchange_move = Move(kind="exchange", exchange=(exchange_game.racks[exchange_game.turn][0].token(),))
    results["exchange"] = audit_trace(write_trace("exchange", exchange_game, [(exchange_move, 100.0, False)]))
    pass_game = Game.new(words, seed=1094)
    results["pass"] = audit_trace(write_trace("pass", pass_game, [(Move(kind="pass"), 100.0, False)]))
    terminal_game = Game.new(words, seed=1095); terminal_game.consecutive_zeros = 5
    terminal_path = write_trace("terminal_pass", terminal_game, [(Move(kind="pass"), 100.0, False)])
    results["terminal"] = audit_trace(terminal_path)
    if not results["terminal"]["terminal_record"]:
        raise AssertionError("terminal fixture did not persist terminal record")

    clock_game = Game.new(words, seed=1096)
    clock_moves = [(Move(kind="pass"), 2501.0, False), (Move(kind="pass"), 3000.0, False), (Move(kind="pass"), 57498.0, False)]
    results["clock"] = audit_trace(write_trace("clock_under_cap", clock_game, clock_moves))
    over_game = Game.new(words, seed=1097)
    over_path = write_trace("clock_forfeit", over_game, [(Move(kind="pass"), 60001.0, True)])
    try:
        audit_trace(over_path)
        raise AssertionError("cumulative overrun fixture was not rejected")
    except ValueError as exc:
        if "forfeit" not in str(exc): raise
        results["clock_forfeit"] = {"rejected": True, "reason": str(exc)}

    results["M1091_archived_trace"] = audit_trace(EXP / "M1091_game0.trace.jsonl")
    results["M1092_game0_trace"] = audit_trace(EXP / "M1092_game0.trace.jsonl")
    results["M1092_game1_trace"] = audit_trace(EXP / "M1092_game1.trace.jsonl")
    return {"fixtures": results, "pass_exchange_blank_terminal_clock_covered": True}


def run_game(seed: int, seat: int, prefix: Path, trace: Path) -> dict:
    prefix.parent.mkdir(parents=True, exist_ok=True)
    for p in (prefix.with_suffix(".stdout.log"), prefix.with_suffix(".stderr.log"), prefix.with_suffix(".process.json"), trace):
        if p.exists():
            raise FileExistsError(p)
    trace_wsl = "/mnt/c/" + trace.relative_to(Path("C:/")).as_posix()
    command = f"cd {shlex.quote(TOOLS_WSL)} && M1126_ROLLOUT_DEPTH={ROLLOUT_DEPTH} exec ./m1126_adapter {seed} {seat} {shlex.quote(trace_wsl)}"
    started = time.time()
    with prefix.with_suffix(".stdout.log").open("wb") as stdout, prefix.with_suffix(".stderr.log").open("wb") as stderr:
        proc = subprocess.run(["wsl.exe", "--exec", "bash", "-c", command], stdout=stdout, stderr=stderr, check=False)
        stdout.flush(); os.fsync(stdout.fileno())
        stderr.flush(); os.fsync(stderr.fileno())
    result = {"seed": seed, "seat": seat, "returncode": proc.returncode, "started_unix": started, "finished_unix": time.time(), "stdout": prefix.with_suffix(".stdout.log").name, "stderr": prefix.with_suffix(".stderr.log").name, "trace": trace.name, "audit_status": "NOT_RUN"}
    audit_error = None
    if proc.returncode == 0:
        try:
            result["trace_audit"] = audit_trace(trace)
            stdout_lines = prefix.with_suffix(".stdout.log").read_text(encoding="utf-8", errors="replace").splitlines()
            game_rows = [json.loads(line) for line in stdout_lines if line.startswith("{")]
            if not game_rows:
                raise ValueError("adapter emitted no terminal game summary")
            game = game_rows[-1]
            if game.get("seed") != seed or game.get("mitsake_seat") != seat or not game.get("terminal"):
                raise ValueError("summary seed/seat/terminal gate failed")
            if game.get("plies") != result["trace_audit"]["decisions"]:
                raise ValueError("terminal plies do not match complete actor trace")
            if not result["trace_audit"]["terminal_record"]:
                raise ValueError("terminal summary lacks terminal decision record")
            actor_walls = result["trace_audit"]["charged_ms_by_actor"]
            charged = game["charged_game_wall_ms_by_engine"]
            if not math.isclose(actor_walls[seat], charged["Mitsake"], rel_tol=0, abs_tol=0.01):
                raise ValueError("Mitsake cumulative clock does not match replay trace")
            if not math.isclose(actor_walls[1-seat], charged["Quackle Toronto"], rel_tol=0, abs_tol=0.01):
                raise ValueError("Quackle cumulative clock does not match replay trace")
            if max(charged.values()) > 60000:
                raise ValueError("side cumulative clock exceeds cap")
            result["terminal"] = True
            result["plies"] = game["plies"]
            result["charged_game_wall_ms_by_engine"] = charged
            result["game_summary"] = {key: game[key] for key in ("mitsake_score", "quackle_score", "mitsake_spread", "deadline_overruns_gt_2100ms")}
            result["audit_status"] = "PASS"
        except Exception as exc:
            result["audit_status"] = "FAIL"
            audit_error = f"{type(exc).__name__}: {exc}"
            result["audit_error"] = audit_error
    out = prefix.with_suffix(".process.json")
    with out.open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2); f.write("\n"); f.flush(); os.fsync(f.fileno())
    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, command)
    if audit_error:
        raise RuntimeError(audit_error)
    return result


def run_pair(seed: int, prefix: Path) -> dict:
    summary_path = prefix.with_suffix(".summary.json")
    if summary_path.exists():
        raise FileExistsError(summary_path)
    games = []
    for seat in (0, 1):
        stem = prefix.with_name(prefix.name + f"_game{seat}")
        games.append(run_game(seed, seat, stem, stem.with_suffix(".trace.jsonl")))
    spreads = [g["game_summary"]["mitsake_spread"] for g in games]
    points = [1.0 if x > 0 else 0.5 if x == 0 else 0.0 for x in spreads]
    charged = {"Mitsake": sum(g["charged_game_wall_ms_by_engine"]["Mitsake"] for g in games), "Quackle Toronto": sum(g["charged_game_wall_ms_by_engine"]["Quackle Toronto"] for g in games)}
    pair = {"seed": seed, "games": games, "mitsake_wins": sum(x > 0 for x in spreads), "draws": sum(x == 0 for x in spreads), "quackle_wins": sum(x < 0 for x in spreads), "mitsake_match_points": sum(points), "match_point_rate": sum(points) / 2.0, "spread_by_game": spreads, "charged_game_wall_ms_by_engine": charged}
    with summary_path.open("w", encoding="utf-8") as f:
        json.dump(pair, f, indent=2); f.write("\n"); f.flush(); os.fsync(f.fileno())
    return pair


def run_panel(seed_start: int, clusters: int, prefix: Path, bootstrap_seed: int = 1126) -> dict:
    if clusters <= 0:
        raise ValueError("cluster count must be positive")
    progress = prefix.with_name(prefix.name + "_progress.jsonl")
    summary_path = prefix.with_name(prefix.name + "_panel_summary.json")
    if progress.exists() or summary_path.exists():
        raise FileExistsError("panel progress or summary already exists")
    for index in range(clusters):
        pair_prefix = prefix.with_name(prefix.name + f"_cluster{index + 1:02d}")
        candidates = [pair_prefix.with_suffix(".summary.json")]
        for seat in (0, 1):
            stem = pair_prefix.with_name(pair_prefix.name + f"_game{seat}")
            candidates.extend(stem.with_suffix(suffix) for suffix in (".stdout.log", ".stderr.log", ".process.json", ".trace.jsonl"))
        existing = [str(path) for path in candidates if path.exists()]
        if existing:
            raise FileExistsError("panel output exists before invocation: " + ", ".join(existing))
    cluster_rows = []
    with progress.open("x", encoding="utf-8") as f:
        for index in range(clusters):
            row = run_pair(seed_start + index, prefix.with_name(prefix.name + f"_cluster{index + 1:02d}"))
            cluster_rows.append(row)
            f.write(json.dumps({"cluster": index + 1, "seed": seed_start + index, "match_point_rate": row["match_point_rate"], "spread_by_game": row["spread_by_game"]}, separators=(",", ":")) + "\n")
            f.flush(); os.fsync(f.fileno())
    game_points = [1.0 if s > 0 else 0.5 if s == 0 else 0.0 for row in cluster_rows for s in row["spread_by_game"]]
    cluster_points = [row["match_point_rate"] for row in cluster_rows]
    w = sum(s > 0 for row in cluster_rows for s in row["spread_by_game"])
    d = sum(s == 0 for row in cluster_rows for s in row["spread_by_game"])
    l = sum(s < 0 for row in cluster_rows for s in row["spread_by_game"])
    charged = {engine: sum(row["charged_game_wall_ms_by_engine"][engine] for row in cluster_rows) for engine in ("Mitsake", "Quackle Toronto")}
    import random
    rng = random.Random(bootstrap_seed)
    bootstrap = []
    for _ in range(10000):
        bootstrap.append(sum(rng.choice(cluster_points) for _ in cluster_points) / len(cluster_points))
    bootstrap.sort()
    summary = {"seed_start": seed_start, "clusters": clusters, "games": 2 * clusters, "wins": w, "draws": d, "losses": l,
               "match_point_rate": sum(game_points) / len(game_points),
               "cluster_bootstrap_95pct_ci": [bootstrap[int(.025 * (len(bootstrap) - 1))], bootstrap[int(.975 * (len(bootstrap) - 1))]],
               "mean_spread": sum(s for row in cluster_rows for s in row["spread_by_game"]) / (2 * clusters),
               "charged_game_wall_ms_by_engine": charged,
               "bootstrap_seed": bootstrap_seed, "all_clusters_complete": True, "inference": "exploratory external competitive panel; W/D primary; no champion promotion"}
    with summary_path.open("x", encoding="utf-8") as f:
        json.dump(summary, f, indent=2); f.write("\n"); f.flush(); os.fsync(f.fileno())
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-exit-codes", action="store_true")
    parser.add_argument("--test-audit", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--game", nargs=4, metavar=("SEED", "SEAT", "PREFIX", "TRACE"))
    parser.add_argument("--pair", nargs=2, metavar=("SEED", "PREFIX"))
    parser.add_argument("--panel", nargs=3, metavar=("SEED_START", "CLUSTERS", "PREFIX"))
    parser.add_argument("--audit-trace")
    args = parser.parse_args()
    if args.test_exit_codes:
        print(json.dumps(run_exit_probes(), sort_keys=True))
        return 0
    if args.test_audit:
        print(json.dumps(self_test_audit(), sort_keys=True))
        return 0
    if args.audit_trace:
        print(json.dumps(audit_trace(EXP / args.audit_trace), sort_keys=True))
        return 0
    if args.preflight:
        p = subprocess.run(["wsl.exe", "--exec", "bash", "-lc", f"M1126_ROLLOUT_DEPTH={ROLLOUT_DEPTH} exec {TOOLS_WSL}/m1126_adapter --preflight"], capture_output=True, check=False)
        (EXP / f"M1126_depth{ROLLOUT_DEPTH}_seedless_preflight.stdout.log").write_bytes(p.stdout)
        (EXP / f"M1126_depth{ROLLOUT_DEPTH}_seedless_preflight.stderr.log").write_bytes(p.stderr)
        record = {"returncode": p.returncode, "rollout_depth": ROLLOUT_DEPTH,
                  "stdout_path": f"M1126_depth{ROLLOUT_DEPTH}_seedless_preflight.stdout.log",
                  "stderr_path": f"M1126_depth{ROLLOUT_DEPTH}_seedless_preflight.stderr.log"}
        if p.returncode != 0:
            raise subprocess.CalledProcessError(p.returncode, "m1126_adapter --preflight")
        record["decision_trace_audit"] = audit_trace(TOOLS / "m1126_preflight_trace.jsonl")
        (EXP / f"M1126_depth{ROLLOUT_DEPTH}_seedless_preflight.process.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(record))
        return p.returncode
    if args.game:
        seed, seat, prefix, trace = args.game
        result = run_game(int(seed), int(seat), EXP / prefix, EXP / trace)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.pair:
        seed, prefix = args.pair
        result = run_pair(int(seed), EXP / prefix)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.panel:
        seed, clusters, prefix = args.panel
        result = run_panel(int(seed), int(clusters), EXP / prefix)
        print(json.dumps(result, sort_keys=True))
        return 0
    parser.error("select --test-exit-codes or --preflight")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
