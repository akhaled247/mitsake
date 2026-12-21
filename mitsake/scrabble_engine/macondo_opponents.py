"""Macondo external opponent ids for S4 ladder (CGP oracle protocol)."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final

REPO_MACONDO_LUA = Path(__file__).resolve().parents[1] / "macondo_lua"

CGP_BOT_ORACLE: Final[str] = "cgp_bot"
LUA_ORACLE: Final[str] = "lua"
SIU_ORACLE: Final[str] = "siu"

# Bot codes that use Macondo simming / elite BestPlay (longer subprocess timeout).
# Macondo v0.13.8: HASTY_PLUS_ENDGAME uses eliteBestPlay without initializing simmer (opening panic).
CGP_BOT_BESTPLAY_BROKEN: Final[frozenset[str]] = frozenset({"macondo-hasty-plus-eg"})

SIMMING_BOT_CODES: Final[frozenset[str]] = frozenset(
    {
        "SIMMING_BOT",
        "SIMMING_BOT_NO_EG",
        "SIMMING_INFER_BOT",
        "SIMMING_INFER_BOT_NO_EG",
        "FAST_ML_BOT",
    }
)

# Legacy ENABLE1 panels only: simming endgame (bag empty) panics in macondo-cgp-bot.
# NWL23 (product default) keeps full SIMMING_BOT at bag=0.
_SIMMING_EG_FALLBACK: Final[dict[str, str]] = {
    "SIMMING_BOT": "SIMMING_BOT_NO_EG",
    "SIMMING_INFER_BOT": "SIMMING_INFER_BOT_NO_EG",
}


def effective_cgp_bot_code(
    bot_code: str,
    *,
    tiles_in_bag: int,
    cgp_lexicon: str = "NWL23",
    on_turn_rack_size: int | None = None,
    opponent_rack_size: int | None = None,
) -> str:
    """Pick CGP helper bot code; avoid Macondo endgame when ``plies < 2`` (``use at least 2 plies``)."""
    if on_turn_rack_size is not None and opponent_rack_size is not None:
        unseen = tiles_in_bag + opponent_rack_size
        if bot_code in ("SIMMING_BOT", "SIMMING_INFER_BOT") and unseen <= 7:
            endgame_plies = unseen + on_turn_rack_size - 1
            if endgame_plies < 2:
                return _SIMMING_EG_FALLBACK.get(bot_code, bot_code)
    if tiles_in_bag > 0:
        return bot_code
    if cgp_lexicon.upper() not in ("ENABLE1", "ENABLE"):
        return bot_code
    return _SIMMING_EG_FALLBACK.get(bot_code, bot_code)


def cgp_lexicon_from_game_lexicon(name: str) -> str:
    """Map engine lexicon stem to Macondo CGP lex token."""
    stem = name.strip().lower()
    if stem in ("enable1", "enable"):
        return "ENABLE1"
    if stem in ("nwl23", "nwl2023"):
        return "NWL23"
    return name.upper()


@dataclass(frozen=True, slots=True)
class MacondoOpponentSpec:
    opponent_id: str
    bot_code: str
    lua_script: str
    cgp_feasible: bool
    ladder_rung: int | None
    oracle: str = "lua"
    notes: str = ""


# Pinned Macondo v0.13.8 ladder order (strength / inventory order).
# First entry is Lua HASTY only; all others use ``macondo-cgp-bot`` (BestPlay).
MACONDO_BOT_INVENTORY: Final[tuple[tuple[str, str], ...]] = (
    ("HASTY_BOT", "macondo-hasty"),
    ("NO_LEAVE_BOT", "macondo-no-leave"),
    ("HASTY_PLUS_ENDGAME_BOT", "macondo-hasty-plus-eg"),
    ("LEVEL1_COMMON_WORD_BOT", "macondo-level1-common"),
    ("LEVEL2_COMMON_WORD_BOT", "macondo-level2-common"),
    ("LEVEL3_COMMON_WORD_BOT", "macondo-level3-common"),
    ("LEVEL4_COMMON_WORD_BOT", "macondo-level4-common"),
    ("LEVEL1_PROBABILISTIC", "macondo-level1-prob"),
    ("LEVEL2_PROBABILISTIC", "macondo-level2-prob"),
    ("LEVEL3_PROBABILISTIC", "macondo-level3-prob"),
    ("LEVEL4_PROBABILISTIC", "macondo-level4-prob"),
    ("LEVEL5_PROBABILISTIC", "macondo-level5-prob"),
    ("SIMMING_BOT", "macondo-simming"),
    ("SIMMING_BOT_NO_EG", "macondo-simming-no-eg"),
    ("SIMMING_INFER_BOT", "macondo-simming-infer"),
    ("SIMMING_INFER_BOT_NO_EG", "macondo-simming-infer-no-eg"),
    ("FAST_ML_BOT", "macondo-fast-ml"),
    ("elite_play", "macondo-elite"),
)


def _helper_bot_code(inventory_code: str) -> str:
    """Map inventory label to ``BotRequest_BotCode`` string for the CGP helper."""
    if inventory_code == "elite_play":
        return "SIMMING_BOT"
    return inventory_code


def _build_macondo_opponents() -> dict[str, MacondoOpponentSpec]:
    opponents: dict[str, MacondoOpponentSpec] = {
        "macondo-zig-auto": MacondoOpponentSpec(
            opponent_id="macondo-zig-auto",
            bot_code="auto",
            lua_script="",
            oracle=SIU_ORACLE,
            cgp_feasible=False,
            ladder_rung=None,
            notes="Macondo Zig SIU auto search; configure the executable and local DataPath explicitly",
        ),
        "macondo-hasty": MacondoOpponentSpec(
            opponent_id="macondo-hasty",
            bot_code="HASTY_BOT",
            lua_script="cgp_hasty_move.lua",
            cgp_feasible=True,
            ladder_rung=1,
            notes="EX-043 gen+#1; cleared EX-049",
        ),
        "macondo-hasty-gen1": MacondoOpponentSpec(
            opponent_id="macondo-hasty-gen1",
            bot_code="HASTY_BOT",
            lua_script="cgp_hasty_move.lua",
            cgp_feasible=True,
            ladder_rung=1,
            notes="Alias for JSON source field macondo-hasty-gen1",
        ),
        "macondo-hasty-cgp": MacondoOpponentSpec(
            opponent_id="macondo-hasty-cgp",
            bot_code="HASTY_BOT",
            lua_script="",
            oracle=CGP_BOT_ORACLE,
            cgp_feasible=True,
            ladder_rung=1,
            notes="BestPlay(HASTY_BOT) via macondo-cgp-bot; NWL23 formal rung 1 (D-NWL23-HASTY-ORACLE B)",
        ),
    }
    for rung, (inventory_code, opponent_id) in enumerate(MACONDO_BOT_INVENTORY, start=1):
        if opponent_id == "macondo-hasty":
            continue
        helper_code = _helper_bot_code(inventory_code)
        note = f"BestPlay({helper_code}) via macondo-cgp-bot"
        if inventory_code == "elite_play":
            note = "elite_play shell policy ≈ SIMMING_BOT BestPlay"
        feasible = opponent_id not in CGP_BOT_BESTPLAY_BROKEN
        if not feasible:
            note += "; eliteBestPlay nil simmer on v0.13.8 — not panel-ready"
        opponents[opponent_id] = MacondoOpponentSpec(
            opponent_id=opponent_id,
            bot_code=helper_code,
            lua_script="",
            oracle=CGP_BOT_ORACLE,
            cgp_feasible=feasible,
            ladder_rung=rung,
            notes=note,
        )
    return opponents


MACONDO_OPPONENTS: Final[dict[str, MacondoOpponentSpec]] = _build_macondo_opponents()

LADDER_ORDER: Final[tuple[str, ...]] = tuple(opp_id for _code, opp_id in MACONDO_BOT_INVENTORY)

DEFAULT_MACONDO_OPPONENT: Final[str] = "macondo-hasty"


def cgp_bot_timeout_seconds(spec: MacondoOpponentSpec) -> float:
    if spec.oracle != CGP_BOT_ORACLE:
        return 180.0
    if spec.bot_code in SIMMING_BOT_CODES or spec.opponent_id == "macondo-elite":
        return float(os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM", "600"))
    return float(os.environ.get("MACONDO_CGP_BOT_TIMEOUT", "180"))


def cgp_bot_helper_path(macondo_dir: Path) -> Path:
    override = os.environ.get("MACONDO_CGP_BOT_EXE")
    if override:
        return Path(override).expanduser().resolve()
    helper_dir = macondo_dir.expanduser().resolve().parent
    windows_helper = helper_dir / "macondo-cgp-bot.exe"
    linux_helper = helper_dir / "macondo-cgp-bot-linux"
    if sys.platform.startswith("linux") and linux_helper.is_file():
        return linux_helper
    return windows_helper


def macondo_shell_executable(macondo_dir: Path) -> Path:
    """Return the platform-specific Macondo shell executable in its data directory."""
    filename = "macondo" if sys.platform.startswith("linux") else "macondo.exe"
    return macondo_dir / filename


def require_cgp_bot_helper(macondo_dir: Path) -> Path:
    path = cgp_bot_helper_path(macondo_dir)
    if not path.is_file():
        raise FileNotFoundError(
            f"missing CGP bot helper {path}; build per docs/plan/macondo-cgp-bot.md"
        )
    if sys.platform.startswith("linux") and not os.access(path, os.X_OK):
        raise PermissionError(f"CGP bot helper is not executable: {path}")
    return path


def get_macondo_opponent(opponent_id: str) -> MacondoOpponentSpec:
    key = opponent_id.strip().lower()
    if key not in MACONDO_OPPONENTS:
        known = ", ".join(sorted(MACONDO_OPPONENTS))
        raise ValueError(f"unknown macondo opponent {opponent_id!r}; known opponents: {known}")
    return MACONDO_OPPONENTS[key]


def resolve_lua_script(opponent_id: str, macondo_dir: Path) -> Path:
    spec = get_macondo_opponent(opponent_id)
    if spec.oracle == CGP_BOT_ORACLE:
        raise ValueError(f"opponent {opponent_id} uses CGP bot helper, not Lua")
    overlay = REPO_MACONDO_LUA / spec.lua_script
    if overlay.is_file():
        return overlay
    bundled = macondo_dir / "scripts" / "lua" / spec.lua_script
    if bundled.is_file():
        return bundled
    raise FileNotFoundError(
        f"lua script {spec.lua_script} not found for {opponent_id} "
        f"(checked {overlay} and {bundled})"
    )


def iter_cgp_bot_opponents(
    *,
    panel_ready_only: bool = False,
    fast_only: bool = False,
) -> tuple[MacondoOpponentSpec, ...]:
    specs = [s for s in MACONDO_OPPONENTS.values() if s.oracle == CGP_BOT_ORACLE]
    if panel_ready_only:
        specs = [s for s in specs if s.cgp_feasible]
    if fast_only:
        specs = [
            s
            for s in specs
            if s.bot_code not in SIMMING_BOT_CODES and s.opponent_id != "macondo-elite"
        ]
    return tuple(specs)


def assert_panel_ready(spec: MacondoOpponentSpec) -> None:
    if spec.oracle == CGP_BOT_ORACLE and not spec.cgp_feasible:
        raise ValueError(f"opponent {spec.opponent_id} is not panel-ready: {spec.notes}")
