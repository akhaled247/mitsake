"""Held-out panel seed guards (mirrors docs/plan/benchmark-seeds.md)."""

from __future__ import annotations

_FORBIDDEN_SINGLES = frozenset(
    {
        20261010,
        20261050,
        20261120,
        20261160,
        20261130,
        20261150,
        20261310,
    }
)
_FORBIDDEN_RANGES: tuple[tuple[int, int], ...] = (
    (20261210, 20261260),
    (20261431, 20261448),
)


def panel_game_seeds(base_seed: int, games: int) -> list[int]:
    return [base_seed + i for i in range(games)]


def game_seed_forbidden(seed: int) -> bool:
    if seed in _FORBIDDEN_SINGLES:
        return True
    for lo, hi in _FORBIDDEN_RANGES:
        if lo <= seed <= hi:
            return True
    return False


def validate_panel_seeds(base_seed: int, games: int) -> str | None:
    if games < 1:
        return "games must be at least 1"
    for seed in panel_game_seeds(base_seed, games):
        if game_seed_forbidden(seed):
            return f"forbidden game seed {seed} (see docs/plan/benchmark-seeds.md)"
    return None
