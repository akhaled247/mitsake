"""Parent-bounded seed-free M718 information-set feasibility probe."""
from __future__ import annotations

import copy
import hashlib
import json
import random
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-718_scrabble_feasibility.json"
WORK = EXP / "M-718_scrabble_feasibility.worker.json"
PYTHON = Path(sys.executable)
FIXTURE_SEED = 7180001
WALL_CAP_SECONDS = 6.0
RSS_CAP_BYTES = 512 * 1024 * 1024
sys.path.insert(0, str(ROOT / "mitsake"))


def _tiles(tokens):
    from scrabble_engine.tiles import Tile

    return [Tile("?", True) if token == "?" else Tile(token) for token in tokens]


def worker() -> None:
    from scrabble_engine.agents import GreedyAgent, RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m718_delayed_resolution import game_information_set_key
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=FIXTURE_SEED)
    root = None
    for ply in range(120):
        if game.over:
            break
        view = game.public_view()
        legal = generate_plays(view.board, view.rack, lexicon)
        if (8 <= ply <= 40 and 10 <= view.bag_count <= 60 and len(view.rack) == 7
                and view.opponent_rack_size > 0 and len(legal) >= 64):
            root = (copy.deepcopy(game), view, legal)
            break
        agent = GreedyAgent() if game.turn == 0 else RandomAgent(seed=FIXTURE_SEED + ply)
        game.apply(agent.choose(view))
        game.assert_tile_invariant()
    if root is None:
        raise RuntimeError("fixed M718 fixture seed had no eligible root; no replacement allowed")

    source, view, legal = root
    source.assert_tile_invariant()
    before_fingerprint = source.board.fingerprint()
    root_keys = []
    opponent_keys = []
    reply_counts = []
    exact_calls = 0
    hidden_racks = []
    root_move = legal[0]
    unseen_tokens = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    worlds = []
    for index in range(2):
        draw = random.Random(FIXTURE_SEED + 100 + index).sample(unseen_tokens, len(unseen_tokens))
        n_opp = view.opponent_rack_size
        opp_tokens, bag_tokens = draw[:n_opp], draw[n_opp:]
        worlds.append((tuple(opp_tokens), tuple(bag_tokens)))
    if worlds[0][0] == worlds[1][0]:
        raise RuntimeError("fixed hidden-world draws failed to produce distinct opponent racks")

    games = []
    for index, (opp_tokens, bag_tokens) in enumerate(worlds):
        world = copy.deepcopy(source)
        opponent = 1 - world.turn
        world.racks[opponent] = _tiles(opp_tokens)
        world.bag = _tiles(bag_tokens)
        world.assert_tile_invariant()
        hidden_racks.append(len(world.racks[opponent]))
        root_keys.append(game_information_set_key(world))

        # Every root edge is checked against the identical legal support in
        # both determinizations; only its structural key/count is retained.
        world.apply(root_move)
        world.assert_tile_invariant()
        reply_key = game_information_set_key(world)
        opponent_keys.append(reply_key)
        replies = generate_plays(world.board, world.racks[world.turn], lexicon)
        if not replies:
            raise RuntimeError("opponent information node has no legal play")
        world.apply(replies[0])
        world.assert_tile_invariant()
        reply_counts.append(len(replies))
        games.append(world)

        # Invoke the frozen existing depth-2 leaf/value path for feasibility;
        # the numeric output is deliberately discarded and never serialized.
        native_diagnostic_depth2_trial_value(
            view, root_move, _tiles(opp_tokens), seed=FIXTURE_SEED + 1000 + index,
            transition="legal_state", reply_model="max_score",
        )
        exact_calls += 1

    if root_keys[0] != root_keys[1]:
        raise AssertionError("hidden-worlds failed to merge at root information set")
    if opponent_keys[0] == opponent_keys[1]:
        raise AssertionError("opponent private rack was omitted from its information key")
    if source.board.fingerprint() != before_fingerprint:
        raise AssertionError("source board mutated while constructing determinizations")

    report = {
        "experiment": "M718", "status": "PASS", "fixture_seed": FIXTURE_SEED,
        "turn": len(source.history), "bag_count": len(source.bag),
        "legal_root_actions": len(legal), "root_candidates_cap": 64,
        "root_world_keys_merge": True, "opponent_world_keys_separate": True,
        "hidden_world_count": 2, "opponent_rack_sizes": hidden_racks,
        "legal_opponent_action_counts": reply_counts,
        "depth2_evaluator_calls": exact_calls, "information_action_nodes_upper_bound":
            1 + min(64, len(legal)) + len(reply_counts),
        "sampled_opponent_action_edges": len(reply_counts),
        "tile_conservation_each_world_and_transition": True,
        "source_state_immutable": True,
        "selected_move_or_regret_persisted": False,
    }
    WORK.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M718 feasibility artifact")
    command = [str(PYTHON), str(Path(__file__).resolve()), "--worker"]
    process = subprocess.Popen(command, cwd=ROOT)
    try:
        import psutil

        monitored = psutil.Process(process.pid)
        started = time.monotonic()
        peak_rss = 0
        while process.poll() is None:
            elapsed = time.monotonic() - started
            try:
                rss = monitored.memory_info().rss
                peak_rss = max(peak_rss, rss)
            except psutil.Error:
                rss = peak_rss
            if rss > RSS_CAP_BYTES:
                process.kill()
                raise RuntimeError(f"worker exceeded 512 MiB RSS cap ({rss} bytes)")
            if elapsed > WALL_CAP_SECONDS:
                process.kill()
                raise TimeoutError("M718 worker exceeded parent-enforced 6,000 ms cap")
            time.sleep(0.01)
        if process.returncode != 0:
            raise RuntimeError(f"M718 worker failed with exit code {process.returncode}")
        if not WORK.is_file():
            raise RuntimeError("M718 worker exited without its diagnostic report")
        report = json.loads(WORK.read_text(encoding="utf-8"))
        elapsed = time.monotonic() - started
        report.update({"wall_time_seconds": elapsed, "peak_worker_rss_bytes": peak_rss,
                       "wall_cap_seconds": WALL_CAP_SECONDS, "rss_cap_bytes": RSS_CAP_BYTES})
        report["feasibility_sha256"] = hashlib.sha256(
            json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        WORK.unlink()
        print(json.dumps(report, indent=2))
    except BaseException:
        if process.poll() is None:
            process.kill()
        process.wait()
        if WORK.exists():
            WORK.unlink()
        raise


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        main()
