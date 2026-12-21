"""M-974 preregistered direct synthetic rack-draw screen; no games/assets."""

import random
import statistics
import time

from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import Tile


UNSEEN = {letter: 10 for letter in "ABCDEFGHIJ"}


def full_shuffle(unseen, size, rng):
    pool = []
    for letter, count in sorted(unseen.items()):
        pool.extend([letter] * count)
    rng.shuffle(pool)
    return [Tile(letter, letter == "?") for letter in pool[:size]]


def timed(draw):
    rng = random.Random(974)
    started = time.perf_counter()
    for _ in range(10_000):
        draw(UNSEEN, 7, rng)
    return time.perf_counter() - started


def main():
    ratios = []
    for repeat in range(3):
        if repeat % 2:
            treatment = timed(sample_opponent_rack)
            control = timed(full_shuffle)
        else:
            control = timed(full_shuffle)
            treatment = timed(sample_opponent_rack)
        ratio = treatment / control
        ratios.append(ratio)
        print(f"batch={repeat + 1} control_s={control:.6f} treatment_s={treatment:.6f} ratio={ratio:.6f}")
    print(f"median_ratio={statistics.median(ratios):.6f}")


if __name__ == "__main__":
    main()
