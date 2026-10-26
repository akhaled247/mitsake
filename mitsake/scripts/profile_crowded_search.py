"""One-shot cProfile target: SearchAgent on after_one_greedy_opening (EX-005 config)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import cProfile
import pstats
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.search_benchmark import build_after_one_greedy_opening


if __name__ == "__main__":
    out_prof = AI_VAULT_ROOT / "experiments" / "profile_crowded_after_greedy_2026-10-10_session4.prof"
    out_txt = AI_VAULT_ROOT / "experiments" / "profile_crowded_after_greedy_2026-10-10_session4_top40.txt"
    # Warm lexicon and board setup outside the profiler.
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    opening = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
    _game = build_after_one_greedy_opening(opening, lexicon)

    last_stats = None

    def profiled() -> None:
        global last_stats
        view = _game.public_view(0)
        agent = SearchAgent(seed=0, candidates=5, trials=4)
        agent.choose(view)
        last_stats = agent.last_stats

    profiler = cProfile.Profile()
    profiler.enable()
    profiled()
    profiler.disable()
    if last_stats is not None:
        rps = last_stats.opponent_reply_generations / last_stats.wall_seconds if last_stats.wall_seconds else 0.0
        print(
            f"wall={last_stats.wall_seconds:.3f}s reply_gens/s={rps:.2f} "
            f"(wrote {out_prof.name})"
        )
    profiler.dump_stats(str(out_prof))
    with out_txt.open("w", encoding="utf-8") as handle:
        stats = pstats.Stats(profiler, stream=handle)
        stats.sort_stats("cumulative")
        stats.print_stats(40)
        handle.write("\n--- sort by tottime ---\n")
        stats.sort_stats("tottime")
        stats.print_stats(40)
