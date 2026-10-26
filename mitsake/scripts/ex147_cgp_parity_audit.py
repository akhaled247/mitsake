"""EX-147: harvest level-5 loss positions and audit static CGP parity vs Macondo gen."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.cgp_parity_audit import (
    audit_from_game,
    default_macondo_paths,
    harvest_search_turns,
    level5_opponent_setup,
    loss_seeds_from_panel_json,
    write_audit_json,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EX-147 CGP static parity audit")
    parser.add_argument(
        "--panel-json",
        type=Path,
        action="append",
        help="bench-external JSON with games_detail (default EX-144/145/146)",
    )
    parser.add_argument("--max-loss-games", type=int, default=6)
    parser.add_argument("--max-positions-per-game", type=int, default=8)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--git-rev", default=None)
    args = parser.parse_args(argv)

    panel_paths = args.panel_json or [
        AI_VAULT_ROOT / "experiments/bench-external/EX-144_nwl23_level5_cand8_20262981_10games.json",
        AI_VAULT_ROOT / "experiments/bench-external/EX-145_nwl23_level5_cand8_20262991_20games.json",
        AI_VAULT_ROOT / "experiments/bench-external/EX-146_nwl23_level5_amend_20263011_20games.json",
    ]
    seeds: list[int] = []
    for path in panel_paths:
        if not path.is_file():
            print(f"missing panel json {path}", file=sys.stderr)
            return 2
        seeds.extend(loss_seeds_from_panel_json(path, max_games=args.max_loss_games))
    seeds = list(dict.fromkeys(seeds))[: args.max_loss_games]

    macondo_exe, macondo_cwd, lua_script = default_macondo_paths(REPO)
    if not macondo_exe.is_file():
        print(f"missing {macondo_exe}", file=sys.stderr)
        return 2
    if not lua_script.is_file():
        print(f"missing {lua_script}", file=sys.stderr)
        return 2

    spec, lua_opp, cgp_bot = level5_opponent_setup(macondo_cwd)
    lex = get_cached_lexicon(str(default_lexicon_path()))
    rev = args.git_rev
    if rev is None:
        rev = (
            subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
        )

    audits = []
    for index, seed in enumerate(seeds):
        captures = harvest_search_turns(
            lex,
            seed,
            game_index=index,
            opponent_spec=spec,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_opp,
            cgp_bot_exe=cgp_bot,
            max_positions=args.max_positions_per_game,
        )
        for snap, seat, turn_idx in captures:
            audits.append(
                audit_from_game(
                    snap,
                    on_turn=seat,
                    seed=seed,
                    turn_index=turn_idx,
                    lexicon=lex,
                    macondo_exe=macondo_exe,
                    macondo_cwd=macondo_cwd,
                    lua_script=lua_script,
                )
            )

    meta = {
        "experiment_id": "EX-147",
        "git_revision": rev,
        "loss_seeds": seeds,
        "panel_json": [str(p) for p in panel_paths],
        "opponent_id": spec.opponent_id,
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    write_audit_json(args.json_out, audits, meta)
    from scrabble_engine.cgp_parity_audit import summarize_audits

    summary = summarize_audits(audits)
    print(f"positions={len(audits)} pass_rate={summary.get('pass_rate', 0):.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
