"""M1338: complete Python/native root move-set parity on public game states."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1338_cross_implementation_movegen_parity.json"
PREREG = EXP / "M1338_cross_implementation_movegen_preregistration.md"
M1336_SCRIPT = ROOT / "scripts/m1336_competitive_bagless_exact_value.py"
TURNS = EXP / "M1331_main_control_turns.jsonl"
AUDIT = EXP / "M1331_main_control_audit.json"
EXCLUDED = EXP / "M1332_source_roots.json"
SEEDS = tuple(range(20303010, 20303050))

sys.path.insert(0, str(ROOT))
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_m1336_helpers():
    spec = importlib.util.spec_from_file_location("m1336_helpers", M1336_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen public-view helper")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def select_rows():
    audit = json.loads(AUDIT.read_text(encoding="utf-8-sig"))
    if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise RuntimeError("M1331 source is not authorized for outcome-blind use")
    if audit.get("integrity_errors"):
        raise RuntimeError("M1331 source audit has integrity errors")
    if audit.get("input_sha256", {}).get(TURNS.name) != digest(TURNS):
        raise RuntimeError("M1331 turns hash differs from independent audit")
    old = json.loads(EXCLUDED.read_text(encoding="utf-8-sig"))
    if old.get("stage") != "FROZEN_OUTCOME_BLIND_ROOT_SAMPLE":
        raise RuntimeError("M1332 exclusion artifact identity mismatch")
    excluded = {(int(r["seed"]), int(r["game_index"]), int(r["turn_index"])) for r in old["roots"]}
    helpers = load_m1336_helpers()
    lexicon = get_cached_lexicon(default_lexicon_path())
    prior, _, _ = helpers.select_roots(lexicon)
    excluded.update((int(r["seed"]), int(r["game_index"]), int(r["turn_index"])) for r, _ in prior)
    candidates = defaultdict(list)
    for line in TURNS.open("r", encoding="utf-8-sig"):
        if not line.strip():
            continue
        row = json.loads(line)
        seed = int(row.get("seed", -1))
        if (seed not in SEEDS or row.get("event_type") != "completed_decision"
                or row.get("agent_id") != "search"):
            continue
        key = (seed, int(row["game_index"]), int(row["turn_index"]))
        if key in excluded:
            continue
        data = row.get("public_view_before")
        if not isinstance(data, dict):
            raise RuntimeError("completed search turn has no public view")
        rank = hashlib.sha256(f"M1338:{seed}:{key[1]}:{key[2]}".encode()).hexdigest()
        candidates[seed].append((rank, row))
    chosen = [min(candidates[s], key=lambda item: item[0])[1] for s in SEEDS if candidates.get(s)]
    if len(chosen) != 40:
        raise RuntimeError(f"M1338 requires 40 source clusters; found {len(chosen)}")
    return chosen, lexicon, helpers, len(excluded)


def move_key(move):
    return (
        move.kind,
        tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
                     for p in move.placements)),
        int(move.score),
    )


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUT}")
    if not PREREG.is_file():
        raise RuntimeError("M1338 preregistration missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    rows, lexicon, helpers, excluded_count = select_rows()
    records = []
    for source in rows:
        data = helpers.actor_view_data(source["public_view_before"])
        view = deserialize_view(data, lexicon)
        py_plays = generate_plays(view.board, view.rack, view.lexicon)
        rust_plays = native_list_plays(view.board, view.rack, view.lexicon)
        py_keys = [move_key(m) for m in py_plays]
        rust_keys = [move_key(m) for m in rust_plays]
        py_set, rust_set = set(py_keys), set(rust_keys)
        native_only, python_only = sorted(rust_set - py_set), sorted(py_set - rust_set)
        records.append({
            "seed_cluster": int(source["seed"]),
            "game_index": int(source["game_index"]),
            "turn_index": int(source["turn_index"]),
            "bag_count": int(view.bag_count),
            "board_tiles": int(view.board.tile_count()),
            "rack_size": len(view.rack),
            "python_moves": len(py_keys),
            "rust_moves": len(rust_keys),
            "python_duplicates": len(py_keys) - len(py_set),
            "rust_duplicates": len(rust_keys) - len(rust_set),
            "python_only": python_only,
            "rust_only": native_only,
            "exact_set_match": py_set == rust_set and len(py_keys) == len(rust_keys),
        })
    import scrabble_native

    result = {
        "experiment": "M1338",
        "source_freeze": {
            "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                check=True, capture_output=True, text=True).stdout.strip(),
            "files_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in (
                Path(__file__).resolve(), PREREG, TURNS, AUDIT, EXCLUDED,
                M1336_SCRIPT, ROOT / "scrabble_engine/native_bridge.py",
                ROOT / "scrabble_engine/moves.py", ROOT / "scrabble_native/src/lib.rs",
                ROOT / "scrabble_native/src/movegen.rs", default_lexicon_path(),
                Path(scrabble_native.__file__).resolve(),
            )},
        },
        "roots": len(records),
        "distinct_seed_clusters": len({r["seed_cluster"] for r in records}),
        "excluded_prior_positions": excluded_count,
        "exact_set_matches": sum(bool(r["exact_set_match"]) for r in records),
        "total_python_only": sum(len(r["python_only"]) for r in records),
        "total_rust_only": sum(len(r["rust_only"]) for r in records),
        "phase_bag_count_bins": dict(Counter(
            "opening_61_plus" if r["bag_count"] > 60 else "middle_21_60" if r["bag_count"] >= 21 else "late_0_20"
            for r in records)),
        "records": records,
        "strength_inference": False,
    }
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
    return 0 if result["roots"] == 40 else 1


if __name__ == "__main__":
    raise SystemExit(main())
