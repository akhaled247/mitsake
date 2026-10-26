"""M-94: harvest simming loss positions and audit static CGP parity vs Macondo gen (EX-147 pattern)."""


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
    ex182_search_agent,
    harvest_search_turns,
    loss_seeds_from_panel_json,
    simming_opponent_setup,
    summarize_audits,
    write_audit_json,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="M-94 simming loss CGP static parity audit")
    parser.add_argument(
        "--panel-json",
        type=Path,
        default=AI_VAULT_ROOT / "experiments/bench-external/EX-184_nwl23_rust_union_cand12_main_20263421_20games.json",
    )
    parser.add_argument("--max-loss-games", type=int, default=4)
    parser.add_argument("--max-positions-per-game", type=int, default=6)
    parser.add_argument(
        "--json-out",
        type=Path,
        default=AI_VAULT_ROOT / "experiments/bench-external/M-94_simming_loss_audit.json",
    )
    parser.add_argument("--git-rev", default=None)
    args = parser.parse_args(argv)

    if not args.panel_json.is_file():
        print(f"missing panel json {args.panel_json}", file=sys.stderr)
        return 2

    seeds = list(dict.fromkeys(loss_seeds_from_panel_json(args.panel_json, max_games=args.max_loss_games)))

    macondo_exe, macondo_cwd, lua_script = default_macondo_paths(REPO)
    if not macondo_exe.is_file():
        print(f"missing {macondo_exe}", file=sys.stderr)
        return 2
    if not lua_script.is_file():
        print(f"missing {lua_script}", file=sys.stderr)
        return 2

    spec, lua_opp, cgp_bot = simming_opponent_setup(macondo_cwd)
    lex = get_cached_lexicon(str(default_lexicon_path()))
    rev = args.git_rev
    if rev is None:
        rev = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()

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
            search=ex182_search_agent(seed),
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
        "experiment_id": "M-94",
        "git_revision": rev,
        "loss_seeds": seeds,
        "panel_json": str(args.panel_json),
        "opponent_id": spec.opponent_id,
        "search_court": "EX-182",
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    write_audit_json(args.json_out, audits, meta)
    summary = summarize_audits(audits)
    print(f"positions={len(audits)} pass_rate={summary.get('pass_rate', 0):.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
