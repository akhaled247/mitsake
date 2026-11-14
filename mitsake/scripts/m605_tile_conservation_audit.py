"""Supplemental M605 tile-inventory audit; emits no move-quality metrics."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
import m569_posterior_blend_vs_uniform as m569
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

TURNS = ROOT / "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-605_macondo_simming_20270373_40games_turns.jsonl"
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-605_tile_conservation_audit.json"


def board_tile_count(game) -> int:
    return sum(ch != "." for row in m569.board_rows(game) for ch in row)


def main() -> None:
    groups = defaultdict(list)
    for line in TURNS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            groups[int(row["game_index"])].append(row)
    if sorted(groups) != list(range(40)):
        raise AssertionError(("game indices", sorted(groups)))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    audits = []
    for index in range(40):
        rows = sorted(groups[index], key=lambda x: int(x["turn_index"]))
        seed = 20270373 + index
        game = m569.Game.new(lexicon, seed=seed)
        observed = 0
        for row in rows:
            if game.turn != int(row["player"]):
                raise AssertionError(("turn mismatch", seed, row["turn_index"]))
            game.apply(m569.move_from_row(row))
            total = len(game.bag) + sum(map(len, game.racks)) + board_tile_count(game)
            if total != 100:
                raise AssertionError(("tile conservation", seed, row["turn_index"], total))
            observed += 1
        if not game.over or not rows[-1]["game_over"]:
            raise AssertionError(("nonterminal", seed))
        audits.append({"seed": seed, "turns_checked": observed, "terminal": True, "all_states_total_100": True})
    OUT.write_text(json.dumps({"experiment_id":"M-605","status":"PASS_SUPPLEMENTAL_TILE_CONSERVATION",
        "games":40,"turn_rows":sum(x["turns_checked"] for x in audits),"inventory_total":100,
        "metrics_computed":False,"per_game":audits},indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"PASS","games":40,"turn_rows":sum(x["turns_checked"] for x in audits),"inventory_total":100,"metrics_computed":False}))


if __name__ == "__main__":
    main()
