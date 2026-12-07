#!/usr/bin/env python3
"""Reproducible AGENTS.md baseline: legal-play gens/s plus matched score_rate.

Uses existing Mitsake tooling only (native/Python movegen + run_strength_panel /
match_eval). Does not change champion defaults. Missing metrics fail nonzero.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ENGINE_ROOT = REPO_ROOT / "mitsake"
AI_VAULT = REPO_ROOT / "ai-vault-scrabble" / "AI_Vault"
SEED_REGISTRY = REPO_ROOT / "docs" / "plan" / "benchmark-seeds.md"
EXPERIMENTS_DIR = AI_VAULT / "experiments"

P0_SEED_LO, P0_SEED_HI = 20261601, 20261640
M952_SEED_LO, M952_SEED_HI = 20298111, 20298150
RESERVED_STATUS = "RESERVED_NOT_INVOKED"
INVOKED_STATUS = "INVOKED_RETIRED"
CONSUMED_STATUS = "CONSUMED"
BLOCKED_STATUSES = frozenset({CONSUMED_STATUS, "RETIRED", INVOKED_STATUS})
LIFECYCLE_MARKER = "Root AGENTS.md harness seed lifecycle"
_SEED_KEYS = frozenset(
    {
        "base_seed",
        "seed",
        "games_seed",
        "game_seeds",
        "cluster_seeds",
        "seeds",
        "invoked_seeds",
    }
)
_SEED_TOKEN_RE = re.compile(r"\d{7,}")
_SEED_RANGE_RE = re.compile(r"(\d{7,})\s*[-–—]\s*(\d{7,})")

WARMUP_REPS = 3
TIMED_REPS = 20
CHAMPION_CANDIDATES = 6
CHAMPION_TRIALS = 4
SEARCH_ENGINE = "rust"

OPENING_PATH = AI_VAULT / "experiments" / "sample_opening.json"
LEXICON_NWL23 = ENGINE_ROOT / "lexicons" / "nwl23.txt"

def opponent_label(search_rollout_depth: int = 1) -> str:
    return (
        "frozen heuristic (search vs heuristic; champion 6x4; max_score reply; "
        f"legacy rollout; depth {int(search_rollout_depth)})"
    )


OPPONENT_LABEL = opponent_label(1)
MACONDO_SKIP_REASON = (
    "skipped: Macondo panel not invoked; first baseline opponent is the "
    "documented frozen heuristic, not Macondo"
)


def venv_python() -> Path:
    if os.name == "nt":
        return ENGINE_ROOT / ".venv" / "Scripts" / "python.exe"
    return ENGINE_ROOT / ".venv" / "bin" / "python"


def running_under_mitsake_venv() -> bool:
    try:
        return Path(sys.executable).resolve() == venv_python().resolve()
    except OSError:
        return False


def refuse_overwrite(path: Path, *, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise SystemExit(f"refusing to overwrite {path}; pass --overwrite")


def read_registry_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return raw.decode("utf-8")


def panel_game_seeds(base_seed: int, games: int) -> list[int]:
    return [base_seed + i for i in range(games)]


def artifact_paths(experiments_dir: Path, base_seed: int, games: int) -> tuple[Path, Path]:
    artifact = experiments_dir / f"BENCH-root-harness-{base_seed}.json"
    panel = experiments_dir / f"BENCH-champion_vs_heuristic_{base_seed}_{games}games.json"
    return artifact, panel


def parse_lifecycle_rows(text: str) -> list[dict]:
    idx = text.find(LIFECYCLE_MARKER)
    if idx < 0:
        return []
    rest = text[idx:]
    nxt = re.search(r"\n## ", rest[1:])
    section = rest if nxt is None else rest[: nxt.start() + 1]
    rows: list[dict] = []
    for line in section.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in stripped.strip("|").split("|")]
        if len(cells) < 4 or not cells[0].isdigit() or not cells[1].isdigit() or not cells[2].isdigit():
            continue
        rows.append(
            {
                "base_seed": int(cells[0]),
                "games": int(cells[1]),
                "last_seed": int(cells[2]),
                "status": cells[3].strip().upper(),
            }
        )
    return rows


def _lifecycle_section_span(text: str) -> tuple[int, int] | None:
    idx = text.find(LIFECYCLE_MARKER)
    if idx < 0:
        return None
    rest = text[idx:]
    nxt = re.search(r"\n## ", rest[1:])
    end = len(text) if nxt is None else idx + nxt.start() + 1
    return idx, end


def _atomic_write_bytes(path: Path, payload: bytes) -> None:
    temporary = path.with_name(path.name + ".lifecycle.tmp")
    temporary.write_bytes(payload)
    os.replace(temporary, path)


def mark_lifecycle_row_status(
    path: Path,
    *,
    base_seed: int,
    games: int,
    from_status: str,
    to_status: str,
) -> None:
    text = read_registry_text(path)
    span = _lifecycle_section_span(text)
    if span is None:
        raise SystemExit(f"seed lifecycle table missing in {path}")
    start, end = span
    section = text[start:end]
    expected_last = base_seed + games - 1
    replaced = False
    out_lines: list[str] = []
    for line in section.splitlines(keepends=True):
        body = line
        newline = ""
        if body.endswith("\r\n"):
            newline = "\r\n"
            body = body[:-2]
        elif body.endswith("\n"):
            newline = "\n"
            body = body[:-1]
        stripped = body.strip()
        if stripped.startswith("|"):
            cells = [cell.strip().strip("`") for cell in stripped.strip("|").split("|")]
            if (
                len(cells) >= 4
                and cells[0].isdigit()
                and cells[1].isdigit()
                and cells[2].isdigit()
                and int(cells[0]) == base_seed
                and int(cells[1]) == games
                and int(cells[2]) == expected_last
            ):
                current = cells[3].strip().upper()
                if current != from_status:
                    raise SystemExit(
                        f"seed block {base_seed}-{expected_last} status {current} "
                        f"is not {from_status}; refusing status write"
                    )
                notes = cells[4] if len(cells) > 4 else ""
                out_lines.append(
                    f"| {base_seed} | {games} | {expected_last} | {to_status} | {notes} |{newline}"
                )
                replaced = True
                continue
        out_lines.append(line)
    if not replaced:
        raise SystemExit(
            f"exact lifecycle row base_seed={base_seed} games={games} not found in {path}"
        )
    _atomic_write_bytes(path, (text[:start] + "".join(out_lines) + text[end:]).encode("utf-8"))


def _is_seed_field(key: object) -> bool:
    name = str(key).lower()
    return name in _SEED_KEYS or "seed" in name


def _interval_overlaps_seeds(lo: int, hi: int, seeds: set[int]) -> bool:
    if lo > hi:
        lo, hi = hi, lo
    return any(lo <= seed <= hi for seed in seeds)


def _text_overlaps_seeds(text: str, seeds: set[int]) -> bool:
    for match in _SEED_RANGE_RE.finditer(text):
        if _interval_overlaps_seeds(int(match.group(1)), int(match.group(2)), seeds):
            return True
    return any(int(token.group(0)) in seeds for token in _SEED_TOKEN_RE.finditer(text))


def _value_has_seed(value: object, seeds: set[int]) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value in seeds
    if isinstance(value, str):
        return _text_overlaps_seeds(value, seeds)
    if isinstance(value, dict):
        nested = value.get("game_seeds") or value.get("cluster_seeds") or value.get("base_seed")
        if nested is not None and _value_has_seed(nested, seeds):
            return True
        for key, inner in value.items():
            if _is_seed_field(key) and _value_has_seed(inner, seeds):
                return True
        return False
    if isinstance(value, list):
        if (
            len(value) == 2
            and all(isinstance(item, int) and not isinstance(item, bool) for item in value)
            and _interval_overlaps_seeds(value[0], value[1], seeds)
        ):
            return True
        return any(_value_has_seed(item, seeds) for item in value)
    return False


def payload_uses_seeds(payload: object, seeds: set[int]) -> bool:
    if isinstance(payload, dict):
        for key, value in payload.items():
            if _is_seed_field(key) and _value_has_seed(value, seeds):
                return True
            if payload_uses_seeds(value, seeds):
                return True
        return False
    if isinstance(payload, list):
        return any(payload_uses_seeds(item, seeds) for item in payload)
    if isinstance(payload, str):
        return _text_overlaps_seeds(payload, seeds)
    return False


def iter_seed_record_json(experiments_dir: Path) -> list[Path]:
    if not experiments_dir.is_dir():
        return []
    return sorted(path for path in experiments_dir.rglob("*.json") if path.is_file())


# Audited PowerShell Set-Content typo: two literal characters backslash + n.
_POWERSHELL_LITERAL_NEWLINE_TRAILER = "\\n"


def decode_experiment_json_bytes(raw: bytes) -> str:
    """Decode experiment JSON using an explicit BOM, else strict UTF-8.

    UTF-32 BOMs are checked before UTF-16 because a little-endian UTF-32 BOM
    begins with the same two bytes as a little-endian UTF-16 BOM.
    """
    if raw.startswith((b"\x00\x00\xfe\xff", b"\xff\xfe\x00\x00")):
        return raw.decode("utf-32")
    if raw.startswith((b"\xfe\xff", b"\xff\xfe")):
        return raw.decode("utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8")
    return raw.decode("utf-8")


def parse_experiment_json_text(text: str):
    """Parse one JSON value; allow only the audited PowerShell ``\\n`` trailer.

    Strict ``json.loads`` first. If that fails, ``JSONDecoder.raw_decode`` may
    accept the file only when it yields one complete JSON value and the
    remaining suffix is exactly the two characters backslash+n. Any other
    trailing text or whitespace outside the parsed value fails closed.
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        idx = json.decoder.WHITESPACE.match(text, 0).end()
        payload, end = json.JSONDecoder().raw_decode(text, idx)
        if text[end:] == _POWERSHELL_LITERAL_NEWLINE_TRAILER:
            return payload
        raise


def artifacts_already_use_seeds(experiments_dir: Path, seeds: set[int]) -> str | None:
    for path in iter_seed_record_json(experiments_dir):
        try:
            raw = path.read_bytes()
        except OSError:
            return (
                f"malformed or unreadable seed record {path}; "
                "reuse check fail closed"
            )
        if len(raw) == 0:
            # Zero-byte captures contain no seed data and are not valid JSON.
            continue
        try:
            payload = parse_experiment_json_text(decode_experiment_json_bytes(raw))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return (
                f"malformed or unreadable seed record {path}; "
                "reuse check fail closed"
            )
        if payload_uses_seeds(payload, seeds):
            return f"seed block already appears in artifact {path}; reuse is forbidden"
    return None


def _exact_lifecycle_row_line(line: str, base_seed: int, games: int) -> bool:
    body = line.rstrip("\r\n").strip()
    if not body.startswith("|"):
        return False
    cells = [cell.strip().strip("`") for cell in body.strip("|").split("|")]
    expected_last = base_seed + games - 1
    return (
        len(cells) >= 4
        and cells[0].isdigit()
        and cells[1].isdigit()
        and cells[2].isdigit()
        and int(cells[0]) == base_seed
        and int(cells[1]) == games
        and int(cells[2]) == expected_last
    )


def registry_text_outside_exact_lifecycle_row(text: str, base_seed: int, games: int) -> str:
    span = _lifecycle_section_span(text)
    if span is None:
        return text
    start, end = span
    kept: list[str] = []
    for line in text[start:end].splitlines(keepends=True):
        if _exact_lifecycle_row_line(line, base_seed, games):
            continue
        kept.append(line)
    return text[:start] + "".join(kept) + text[end:]


def ledger_overlap_error(registry_text: str, base_seed: int, games: int, registry: Path) -> str | None:
    seeds = set(panel_game_seeds(base_seed, games))
    remainder = registry_text_outside_exact_lifecycle_row(registry_text, base_seed, games)
    if _text_overlaps_seeds(remainder, seeds):
        last_seed = base_seed + games - 1
        return (
            f"seed block {base_seed}-{last_seed} overlaps a seed id or range "
            f"stated elsewhere in the seed ledger {registry}; reuse is forbidden"
        )
    return None


def seed_block_error(
    base_seed: int,
    games: int,
    *,
    registry_path: Path | None = None,
    experiments_dir: Path | None = None,
    overwrite: bool = False,
) -> str | None:
    del overwrite  # overwrite never authorizes seed reuse
    if games < 2:
        return "games must be at least 2 so score_rate has a sample SE"
    seeds = panel_game_seeds(base_seed, games)
    for seed in seeds:
        if P0_SEED_LO <= seed <= P0_SEED_HI:
            return f"P0 held-out seed {seed} is forbidden for a new baseline"
        if M952_SEED_LO <= seed <= M952_SEED_HI:
            return f"retired M952 seed {seed} must not be reused"
    if str(ENGINE_ROOT) not in sys.path:
        sys.path.insert(0, str(ENGINE_ROOT))
    from scrabble_engine.benchmark_seeds import validate_panel_seeds

    err = validate_panel_seeds(base_seed, games)
    if err:
        return err

    registry = registry_path or SEED_REGISTRY
    try:
        registry_text = read_registry_text(registry)
    except OSError:
        return f"seed registry missing: {registry}"
    except UnicodeDecodeError:
        return f"seed registry is not valid UTF-8: {registry}"
    if LIFECYCLE_MARKER not in registry_text:
        return f"seed lifecycle table missing in {registry}"
    rows = parse_lifecycle_rows(registry_text)
    if not rows:
        return f"seed lifecycle table malformed or empty in {registry}"
    match = next((row for row in rows if row["base_seed"] == base_seed and row["games"] == games), None)
    if match is None:
        return (
            f"unregistered seed block base_seed={base_seed} games={games}; "
            f"preregister the exact block in {registry} with status {RESERVED_STATUS}"
        )
    expected_last = base_seed + games - 1
    if match["last_seed"] != expected_last:
        return (
            f"registered last_seed {match['last_seed']} does not match "
            f"exact block {base_seed}-{expected_last}"
        )
    if match["status"] in BLOCKED_STATUSES:
        return (
            f"seed block {base_seed}-{expected_last} is {match['status'].lower()}; "
            "reuse is forbidden even with --overwrite"
        )
    if match["status"] != RESERVED_STATUS:
        return (
            f"seed block {base_seed}-{expected_last} status {match['status']} "
            f"is not {RESERVED_STATUS}"
        )
    ledger_err = ledger_overlap_error(registry_text, base_seed, games, registry)
    if ledger_err:
        return ledger_err

    experiments = experiments_dir or EXPERIMENTS_DIR
    used = artifacts_already_use_seeds(experiments, set(seeds))
    if used:
        return used
    return None


def worktree_identity(repo: Path) -> dict:
    def _git_bytes(*args: str) -> bytes:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=False,
            check=False,
        )
        if proc.returncode != 0:
            err = (proc.stderr or b"").decode("utf-8", errors="backslashreplace")
            raise RuntimeError(f"git {' '.join(args)} failed (exit {proc.returncode}): {err}")
        if proc.stdout is None:
            raise RuntimeError(f"git {' '.join(args)} produced no stdout")
        return proc.stdout

    try:
        git_revision = _git_bytes("rev-parse", "HEAD").decode("ascii").strip()
    except UnicodeDecodeError as exc:
        raise RuntimeError("git rev-parse HEAD is not ASCII") from exc
    if not git_revision:
        raise RuntimeError("git rev-parse HEAD returned empty revision")

    status_raw = _git_bytes("status", "--porcelain")
    diff_raw = _git_bytes("diff", "HEAD")
    patch = status_raw + b"\n" + diff_raw
    return {
        "git_revision": git_revision,
        "dirty": bool(status_raw.strip()),
        "status_porcelain": status_raw.decode("utf-8", errors="backslashreplace").strip(),
        "patch_sha256": hashlib.sha256(patch).hexdigest(),
    }


def require_leg_metrics(moves_per_sec: float | None, score_rate: float | None) -> None:
    if moves_per_sec is None or not (moves_per_sec > 0):
        raise SystemExit("moves/sec leg failed: missing or non-positive legal-play generations/sec")
    if score_rate is None:
        raise SystemExit("match leg failed: missing score_rate (never substitute 0)")


def native_available() -> bool:
    try:
        import scrabble_native  # noqa: F401

        return True
    except ImportError:
        return False


def measure_legal_play_generations(
    *,
    lexicon_path: Path,
    opening_path: Path,
    warmup: int = WARMUP_REPS,
    timed_reps: int = TIMED_REPS,
) -> dict:
    if str(ENGINE_ROOT) not in sys.path:
        sys.path.insert(0, str(ENGINE_ROOT))
    os.environ["SCRABBLE_NATIVE"] = "1"
    os.environ["SCRABBLE_ENGINE"] = SEARCH_ENGINE
    from scrabble_engine.lexicon import load_wordlist
    from scrabble_engine.moves import generate_plays_max_score
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    if not lexicon_path.is_file():
        raise SystemExit(f"lexicon not found: {lexicon_path}")
    if not opening_path.is_file():
        raise SystemExit(f"frozen opening not found: {opening_path}")

    use_native = native_available()
    if not use_native:
        os.environ.pop("SCRABBLE_NATIVE", None)

    lexicon = load_wordlist(str(lexicon_path))
    game = build_after_one_greedy_opening(opening_path, lexicon)
    view = game.public_view()
    board, rack = view.board, view.rack

    for _ in range(warmup):
        summary = generate_plays_max_score(board, rack, lexicon)
        if summary.count <= 0:
            raise SystemExit("warmup generate_plays_max_score returned no legal plays")

    started = time.perf_counter()
    last_count = 0
    for _ in range(timed_reps):
        summary = generate_plays_max_score(board, rack, lexicon)
        last_count = int(summary.count)
    timed_wall = time.perf_counter() - started
    if timed_wall <= 0 or last_count <= 0 or timed_reps <= 0:
        raise SystemExit("timed legal-play generation produced no usable count/wall")

    legal_plays_per_sec = (last_count * timed_reps) / timed_wall
    generation_calls_per_sec = timed_reps / timed_wall
    return {
        "position": "after_one_greedy_opening",
        "opening_path": str(opening_path),
        "lexicon_path": str(lexicon_path),
        "lexicon": lexicon.name,
        "lexicon_size": len(lexicon),
        "warmup_reps": warmup,
        "timed_reps": timed_reps,
        "legal_play_count": last_count,
        "timed_wall_seconds": timed_wall,
        "legal_plays_per_sec": legal_plays_per_sec,
        "generation_calls_per_sec": generation_calls_per_sec,
        "generator": "generate_plays_max_score",
        "native_available": use_native,
        "engine_mode": SEARCH_ENGINE if use_native else "python",
        "native_movegen": bool(use_native),
        "env_SCRABBLE_NATIVE": os.environ.get("SCRABBLE_NATIVE"),
        "env_SCRABBLE_ENGINE": os.environ.get("SCRABBLE_ENGINE"),
    }


def run_matched_heuristic_panel(
    *,
    base_seed: int,
    games: int,
    lexicon_path: Path,
    panel_json: Path,
    overwrite: bool,
    search_rollout_depth: int = 1,
) -> tuple[dict, float]:
    err = seed_block_error(base_seed, games)
    if err:
        raise SystemExit(err)
    refuse_overwrite(panel_json, overwrite=overwrite)
    python = venv_python()
    if not python.is_file():
        raise SystemExit(f"mitsake venv python not found: {python}")
    cmd = [
        str(python),
        str(ENGINE_ROOT / "scripts" / "run_strength_panel.py"),
        "--base-seed",
        str(base_seed),
        "--games",
        str(games),
        "--lexicon",
        str(lexicon_path),
        "--json-out",
        str(panel_json),
        "--search-engine",
        SEARCH_ENGINE,
        "--native-movegen",
        "--search-rollout-depth",
        str(int(search_rollout_depth)),
    ]
    if overwrite:
        cmd.append("--overwrite")
    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = SEARCH_ENGINE
    env["SCRABBLE_NATIVE"] = "1"
    mark_lifecycle_row_status(
        SEED_REGISTRY,
        base_seed=base_seed,
        games=games,
        from_status=RESERVED_STATUS,
        to_status=INVOKED_STATUS,
    )
    started = time.perf_counter()
    result = subprocess.run(cmd, cwd=str(ENGINE_ROOT), env=env)
    wall = time.perf_counter() - started
    if result.returncode != 0:
        raise SystemExit(f"match leg failed: run_strength_panel exit {result.returncode}")
    if not panel_json.is_file():
        raise SystemExit("match leg failed: panel JSON was not written")
    report = json.loads(panel_json.read_text(encoding="utf-8"))
    if report.get("score_rate") is None:
        raise SystemExit("match leg failed: score_rate missing in panel JSON")
    actual_depth = report.get("search_rollout_depth")
    if actual_depth is None or int(actual_depth) != int(search_rollout_depth):
        raise SystemExit(
            f"match leg failed: search_rollout_depth {actual_depth!r} != {int(search_rollout_depth)}"
        )
    report["panel_runner_wall_seconds"] = wall
    return report, wall


def build_stdout_report(
    *,
    moves_per_sec: float,
    score_rate: float,
    identity: dict,
    movegen: dict,
    match_report: dict,
    match_wall: float,
    artifact_path: Path,
    panel_json_path: Path,
    base_seed: int,
    games: int,
    search_rollout_depth: int = 1,
) -> dict:
    depth = int(search_rollout_depth)
    return {
        "Moves/Sec": moves_per_sec,
        "Win Rate": score_rate,
        "Win Rate vs. Baseline/Macondo": MACONDO_SKIP_REASON,
        "opponent": opponent_label(depth),
        "opponent_is_macondo": False,
        "score_rate": match_report.get("score_rate"),
        "score_rate_se": match_report.get("score_rate_se"),
        "score_rate_ci95": match_report.get("score_rate_ci95"),
        "mean_spread": match_report.get("mean_spread"),
        "spread_se": match_report.get("spread_se"),
        "spread_ci95": match_report.get("spread_ci95"),
        "wins": match_report.get("wins"),
        "draws": match_report.get("draws"),
        "losses": match_report.get("losses"),
        "games": match_report.get("games"),
        "git_revision": identity.get("git_revision"),
        "dirty_tree": identity.get("dirty"),
        "patch_sha256": identity.get("patch_sha256"),
        "status_porcelain": identity.get("status_porcelain"),
        "lexicon": movegen.get("lexicon"),
        "lexicon_path": movegen.get("lexicon_path"),
        "engine_mode": movegen.get("engine_mode"),
        "native_movegen": movegen.get("native_movegen"),
        "search_engine": SEARCH_ENGINE,
        "cli": {
            "base_seed": base_seed,
            "games": games,
            "search_rollout_depth": depth,
        },
        "seeds": {
            "base_seed": base_seed,
            "games": games,
            "game_seeds": panel_game_seeds(base_seed, games),
        },
        "budgets": {
            "candidates": CHAMPION_CANDIDATES,
            "trials": CHAMPION_TRIALS,
            "search_reply_eval": "max_score",
            "search_rollout_utility": "legacy",
            "search_rollout_depth": depth,
        },
        "wall_times": {
            "movegen_timed_seconds": movegen.get("timed_wall_seconds"),
            "match_panel_seconds": match_wall,
            "match_games_total_seconds": match_report.get("total_wall_seconds"),
        },
        "artifact_path": str(artifact_path),
        "panel_json_path": str(panel_json_path),
        "claim": "baseline-only; not a performance improvement; not promotion",
        "movegen": movegen,
    }


def write_artifact(path: Path, payload: dict, *, overwrite: bool) -> None:
    refuse_overwrite(path, overwrite=overwrite)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".partial")
    temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def _reinvoke_in_venv(argv: list[str]) -> int:
    python = venv_python()
    if not python.is_file():
        print(f"mitsake venv python not found: {python}", file=sys.stderr)
        return 2
    return int(subprocess.call([str(python), str(Path(__file__).resolve()), *argv]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mitsake AGENTS.md baseline harness")
    parser.add_argument(
        "--base-seed",
        type=int,
        required=True,
        help="first game seed; required, no default. Game i uses base_seed + i",
    )
    parser.add_argument(
        "--games",
        type=int,
        required=True,
        help="game count; required, no default (minimum 2)",
    )
    parser.add_argument(
        "--search-rollout-depth",
        type=int,
        default=1,
        help="search rollout depth forwarded to run_strength_panel (default 1)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace existing harness/panel JSON for a fresh reserved block; never reuses seeds",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="check seed lifecycle and derived paths, then exit without movegen or match",
    )
    args = parser.parse_args(argv)

    if not running_under_mitsake_venv():
        return _reinvoke_in_venv(sys.argv[1:] if argv is None else argv)

    artifact_path, panel_json_path = artifact_paths(EXPERIMENTS_DIR, args.base_seed, args.games)
    err = seed_block_error(
        args.base_seed,
        args.games,
        registry_path=SEED_REGISTRY,
        experiments_dir=EXPERIMENTS_DIR,
        overwrite=args.overwrite,
    )
    if err:
        print(err, file=sys.stderr)
        return 2

    if args.validate_only:
        print(
            json.dumps(
                {
                    "ok": True,
                    "validate_only": True,
                    "base_seed": args.base_seed,
                    "games": args.games,
                    "search_rollout_depth": int(args.search_rollout_depth),
                    "game_seeds": panel_game_seeds(args.base_seed, args.games),
                    "artifact_path": str(artifact_path),
                    "panel_json_path": str(panel_json_path),
                },
                indent=2,
            )
        )
        return 0

    refuse_overwrite(artifact_path, overwrite=args.overwrite)
    refuse_overwrite(panel_json_path, overwrite=args.overwrite)

    identity = worktree_identity(REPO_ROOT)
    total_started = time.perf_counter()
    movegen = measure_legal_play_generations(
        lexicon_path=LEXICON_NWL23,
        opening_path=OPENING_PATH,
    )
    moves_per_sec = float(movegen["legal_plays_per_sec"])
    match_report, match_wall = run_matched_heuristic_panel(
        base_seed=args.base_seed,
        games=args.games,
        lexicon_path=LEXICON_NWL23,
        panel_json=panel_json_path,
        overwrite=args.overwrite,
        search_rollout_depth=args.search_rollout_depth,
    )
    score_rate = match_report.get("score_rate")
    require_leg_metrics(moves_per_sec, score_rate if isinstance(score_rate, (int, float)) else None)

    report = build_stdout_report(
        moves_per_sec=moves_per_sec,
        score_rate=float(score_rate),
        identity=identity,
        movegen=movegen,
        match_report=match_report,
        match_wall=match_wall,
        artifact_path=artifact_path,
        panel_json_path=panel_json_path,
        base_seed=args.base_seed,
        games=args.games,
        search_rollout_depth=args.search_rollout_depth,
    )
    report["wall_times"]["harness_total_seconds"] = time.perf_counter() - total_started
    write_artifact(artifact_path, report, overwrite=args.overwrite)
    mark_lifecycle_row_status(
        SEED_REGISTRY,
        base_seed=args.base_seed,
        games=args.games,
        from_status=INVOKED_STATUS,
        to_status=CONSUMED_STATUS,
    )

    print(f"Moves/Sec: {moves_per_sec:.2f}")
    print(f"Win Rate: {float(score_rate):.1%}")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
