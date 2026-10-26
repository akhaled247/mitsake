"""EX-042: champion search vs Macondo HASTY (external CGP oracle)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.benchmark_seeds import panel_game_seeds, validate_panel_seeds
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import play_search_vs_macondo
from scripts.run_bench_external import build_seed_manifest, merge_external_scores

DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"
OPPONENT_VERSION = os.environ.get("EX042_OPPONENT_VERSION", "v0.13.8+ENABLE1.kwg")


def _resolve_macondo_paths(macondo_dir: Path) -> tuple[Path, Path, Path]:
    exe = macondo_dir / "macondo.exe"
    lua = macondo_dir / "scripts" / "lua" / "cgp_hasty_move.lua"
    if not exe.is_file():
        raise SystemExit(f"macondo.exe not found at {exe}")
    if not lua.is_file():
        raise SystemExit(f"lua script not found at {lua}")
    return exe, macondo_dir, lua


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EX-042 search vs Macondo panel")
    parser.add_argument("--base-seed", type=int, default=20261681)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args(argv)

    err = validate_panel_seeds(args.base_seed, args.games)
    if err:
        print(err, file=sys.stderr)
        return 2
    if args.json_out.exists() and not args.overwrite:
        print(f"refusing to overwrite {args.json_out}", file=sys.stderr)
        return 2

    macondo_exe, macondo_cwd, lua_script = _resolve_macondo_paths(args.macondo_dir)
    lexicon = get_cached_lexicon(args.lexicon)
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=args.base_seed,
        games=args.games,
        opponent="macondo",
        opponent_version=OPPONENT_VERSION,
        lexicon_label=lexicon.name,
    )
    started = time.perf_counter()
    games: list[dict] = []
    for index, game_seed in enumerate(panel_game_seeds(args.base_seed, args.games)):
        row = play_search_vs_macondo(
            lexicon,
            game_seed,
            game_index=index,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
        )
        games.append(row)
        print(
            f"game {index + 1}/{args.games} seed={game_seed} spread={row['spread_search']} wall={row['wall_seconds']:.1f}s"
        )

    wall = time.perf_counter() - started
    report = merge_external_scores(
        manifest,
        games,
        git_revision=_git_revision(),
        wall_seconds=wall,
    )
    report["opponent_bot"] = "macondo-hasty-gen-rank-fallback"
    report["protocol"] = "docs/plan/bench-external-protocol.md#enable1-cgp-oracle"
    report["movegen_backend"] = "python" if os.environ.get("SCRABBLE_NATIVE") != "1" else "native"
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    summary = {k: v for k, v in report.items() if k != "games_detail"}
    print(json.dumps(summary, indent=2))
    return 0


def _git_revision() -> str | None:
    import subprocess

    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except OSError:
        return None
    return None


if __name__ == "__main__":
    raise SystemExit(main())
