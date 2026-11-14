"""Create M608 CGP+GCG inference fixtures from audited public game records."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = EXP / "bench-external" / "M-608_retry1_macondo_simming_20270433_20games_turns.jsonl"
OUTDIR = EXP / "M-608_retry1_fixtures_clean"
EXCLUDED_LABEL_EXPOSURE_SEED = 20270439
sys.path.insert(0, str(ROOT / "scripts"))
import m539_corrected_gcg_fixtures as m539  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402


def rack_leave_from_telemetry(rack: str, row: dict) -> str:
    counts = Counter(rack)
    for r, (before, after) in enumerate(zip(row["board_before"], row["board_after"])):
        for col, (old, new) in enumerate(zip(before, after)):
            if old == "." and new != ".":
                tile = "?" if new.islower() else new.upper()
                if counts[tile] <= 0:
                    raise RuntimeError(f"played tile absent from telemetry rack at {r},{col}")
                counts[tile] -= 1
    remaining = [ch for ch, count in counts.items() for _ in range(count)]
    return "".join(sorted(remaining))


def main() -> int:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    if any(OUTDIR.iterdir()):
        raise FileExistsError(f"refusing to overwrite fixture directory {OUTDIR}")
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for line in TRACE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            grouped[int(row["seed"]), int(row["game_index"])].append(row)
    if len(grouped) != 20:
        raise RuntimeError(f"expected 20 complete-game turn groups, got {len(grouped)}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    m539.OUTDIR = OUTDIR
    fixtures = []
    for (seed, game_index), rows in sorted(grouped.items()):
        if seed == EXCLUDED_LABEL_EXPOSURE_SEED:
            continue
        rows.sort(key=lambda row: int(row["turn_index"]))
        if any("acting_rack_before" not in row for row in rows if row["player"] == row["search_seat"]):
            raise RuntimeError(f"missing acting-rack telemetry for seed {seed}")
        meta = m539.build_fixture(seed, game_index, rows, lexicon)
        target_idx = next(i for i, row in enumerate(rows) if int(row["turn_index"]) == meta["turn_index"])
        if target_idx == 0:
            raise RuntimeError("selected state has no preceding search move")
        prior = rows[target_idx - 1]
        if int(prior["player"]) != int(prior["search_seat"]) or prior["move_kind"] != "play":
            raise RuntimeError("selected target does not follow a search-seat play")
        observed_leave = rack_leave_from_telemetry(prior["acting_rack_before"], prior)
        if observed_leave != meta["true_leave"]:
            raise RuntimeError(f"rack telemetry/replay true leave mismatch seed={seed}: {observed_leave}!={meta['true_leave']}")
        if int(meta["prior_search_tiles"]) not in range(1, 7):
            raise RuntimeError("selected preceding move is not a 1-6 tile play")
        if int(meta["bag_count"]) < 25 or int(meta["search_plays_before"]) < 5:
            raise RuntimeError("selected fixture violates public eligibility")
        fixtures.append(meta)
    truth = {f"seed{row['seed']}_game{row['game_index']}": row.pop("true_leave") for row in fixtures}
    (OUTDIR / "true_leaves.json").write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / "fixture_manifest.json").write_text(json.dumps(fixtures, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fixtures": len(fixtures), "unique_games": len({row['game_index'] for row in fixtures}),
                      "eligibility_minimum_pass": len(fixtures) >= 15,
                      "excluded_label_exposure_seed": EXCLUDED_LABEL_EXPOSURE_SEED,
                      "acting_rack_truth_verified": True,
                      "output": str(OUTDIR)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
