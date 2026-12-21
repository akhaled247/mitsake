"""Reconstruct M1172 discovery-world raw values without changing its result."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _board_after, _rank_search_candidates
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key
from M1172_board_scored_bingo_value_screen import sampled_bag, action_json, token_tile, digest

FIX = EXP / "M1172_frozen_fixtures.json"
RESULT = EXP / "M1172_board_scored_bingo_value_results.json"
PROGRESS = EXP / "M1172_discovery_replay_progress.jsonl"
OUT = EXP / "M1172_discovery_world_values.json"


def reconstruct(fixture: dict, recorded: dict, lexicon) -> dict:
    view = parse_view(fixture["view"], lexicon)
    roots = _rank_search_candidates(generate_plays(view.board, view.rack, lexicon), view,
                                    candidates=6, candidate_pool="equity")
    if [action_json(m) for m in roots] != fixture["root_actions"]:
        raise RuntimeError("root-set identity mismatch during discovery replay")
    leaves = [remaining_letters(view.rack, move.placements) for move in roots]
    boards = [_board_after(view.board, move) for move in roots]
    matrix = []
    for seed in fixture["world_seeds"][:32]:
        bag, hidden_count = sampled_bag(view, int(seed))
        scores = []
        for move, leave, board in zip(roots, leaves, boards):
            needed = 7 - len(leave)
            rack = [token_tile(token) for token in leave + bag[:needed]]
            if len(rack) != 7 or board.tile_count() + len(rack) + hidden_count + len(bag) - needed != 100:
                raise RuntimeError("discovery replay inventory check failed")
            scores.append(max((int(p.score) for p in generate_plays(board, rack, lexicon)
                               if len(p.placements) == 7), default=0))
        matrix.append(scores)
    means = [statistics.mean(row[i] for row in matrix) for i in range(len(roots))]
    baseline = int(recorded["baseline_index"])
    selected = max(range(len(roots)), key=lambda i: (float(roots[i].score) + means[i],
                                                      i == baseline, -i))
    if selected != int(recorded["candidate_index"]):
        raise RuntimeError("discovery replay does not reproduce candidate root")
    if any(abs(a-b) > 1e-12 for a,b in zip(means, recorded["discovery_mean_bingo_score"])):
        raise RuntimeError("discovery replay means differ from original result")
    return {"cluster": fixture["cluster"], "phase": fixture["phase"],
            "world_seeds": fixture["world_seeds"][:32], "bingo_score_by_world_and_root": matrix,
            "mean_by_root": means, "selected_index_reproduced": selected}


def main() -> int:
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    result = json.loads(RESULT.read_text(encoding="utf-8"))
    fixture_hash = hashlib.sha256(FIX.read_bytes()).hexdigest()
    prior = {}
    if PROGRESS.exists():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            if item["fixture_hash"] != fixture_hash:
                raise RuntimeError("discovery progress belongs to another fixture")
            prior[int(item["index"])] = item["record"]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    with PROGRESS.open("a", encoding="utf-8") as stream:
        for index, fixture in enumerate(frozen["fixtures"]):
            if index in prior:
                continue
            row = reconstruct(fixture, result["records"][index], lexicon)
            prior[index] = row
            stream.write(json.dumps({"fixture_hash": fixture_hash, "index": index, "record": row}) + "\n")
            stream.flush()
    records = [prior[i] for i in range(len(frozen["fixtures"]))]
    report = {"experiment": "M1172", "status": "DISCOVERY_RAW_VALUES_REPLAYED",
              "purpose": "reconstruct preregistered discovery values omitted from the first result serialization",
              "views": len(records), "root_world_values": sum(len(r["bingo_score_by_world_and_root"][0]) * 32 for r in records),
              "selected_roots_reproduced": all(r["selected_index_reproduced"] == result["records"][i]["candidate_index"]
                                                for i,r in enumerate(records)),
              "records": records,
              "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (Path(__file__), FIX, RESULT, Path(default_lexicon_path()))}}
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1172 discovery sidecar")
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
