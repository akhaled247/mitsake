"""M934 fixed-world diagnosis of the root-refill rollout correction."""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-934"
LEX = REPO / "mitsake/lexicons/nwl23.txt"
KLV = REPO / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2"
BIN_ROOT = Path("/tmp/mitsake-m934")
ARMS = ("baseline", "treatment")
sha = lambda b: hashlib.sha256(b).hexdigest()


def source_files():
    files = list((REPO / "mitsake/scrabble_engine").glob("*.py"))
    files += list((REPO / "mitsake/scrabble_native/src").rglob("*.rs"))
    files += [REPO / "mitsake/scrabble_native/Cargo.toml", Path(__file__)]
    return sorted(set(files))


def fixture_rows():
    files = sorted((REPO / "ai-vault-scrabble/AI_Vault/experiments/M-916/data").glob("*/fixed_depth2/turns.jsonl"))
    fixtures = []
    input_hashes = {}
    for path in files:
        seed = int(path.parent.parent.name)
        lines = path.read_bytes().splitlines()
        input_hashes[str(path.relative_to(REPO))] = sha(b"\n".join(lines))
        for ordinal in (2, 6):
            if ordinal >= len(lines):
                raise RuntimeError(f"missing public decision ordinal {ordinal} in {path}")
            row = json.loads(lines[ordinal])
            view = row.get("public_view_before")
            if not view or view.get("bag_count", 0) < 14:
                raise RuntimeError(f"selected row is not in the registered public bag stratum: {path}:{ordinal}")
            if len(view.get("rack", [])) != 7 or view.get("opponent_rack_size") != 7:
                raise RuntimeError(f"selected public view has invalid rack sizes: {path}:{ordinal}")
            fixtures.append({"seed": seed, "ordinal": ordinal, "source": str(path.relative_to(REPO)), "view": view})
    if len(fixtures) != 10 or len({(x["seed"], x["ordinal"]) for x in fixtures}) != 10:
        raise RuntimeError("expected exactly two unused public states from each of five seeds")
    return fixtures, input_hashes


def prepare():
    if (OUT / "freeze.json").exists() or (OUT / "raw.json").exists():
        raise RuntimeError("M934 position audit is already frozen or invoked")
    fixtures, inputs = fixture_rows()
    (OUT / "position_fixtures.json").write_text(json.dumps(fixtures, indent=2) + "\n")
    print(json.dumps({"fixture_count": len(fixtures), "source_inputs": inputs, "states": [(f["seed"], f["ordinal"]) for f in fixtures]}))


def freeze():
    prereg = OUT / "position_preregistration.md"
    fixtures_path = OUT / "position_fixtures.json"
    binaries = {a: BIN_ROOT / a / "scrabble_native.cpython-312-x86_64-linux-gnu.so" for a in ARMS}
    hashes = {a: sha(p.read_bytes()) for a, p in binaries.items()}
    if len(set(hashes.values())) != 2:
        raise RuntimeError("baseline and treatment native binaries must be distinct")
    _, inputs = fixture_rows()
    source_hashes = {str(p.relative_to(REPO)): sha(p.read_bytes()) for p in source_files()}
    record = {
        "experiment_id": "M-934-position-audit",
        "sources": source_hashes,
        "input_logs": inputs,
        "fixture_sha256": sha(fixtures_path.read_bytes()),
        "preregistration_sha256": sha(prereg.read_bytes()),
        "lexicon_sha256": sha(LEX.read_bytes()),
        "klv2_sha256": sha(KLV.read_bytes()),
        "binaries": hashes,
        "binary_paths": {a: str(p) for a, p in binaries.items()},
        "settings": {"states": 10, "seed_clusters": 5, "roots_per_state": 4, "worlds_per_state": 8,
                     "reply_policy": "max-score", "rollout_depth": 2, "seed_domain": "M934-public-world-v1"},
    }
    (OUT / "position_freeze.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"frozen": True, "binary_hashes": hashes, "fixture_count": 10}))


def worker():
    sys.path.insert(0, str(REPO / "mitsake"))
    os.environ.update(MITSAKE_NWL23_KLV2_PATH=str(KLV), SCRABBLE_ENGINE="rust", SCRABBLE_NATIVE="1")
    import scrabble_native
    from scrabble_engine.evaluate import equity
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.m683_rollout import physical_assignment
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_list_plays
    from scrabble_engine.moves import tie_key

    arm = os.environ["M934_ARM"]
    frozen = json.loads((OUT / "position_freeze.json").read_text())
    actual_hash = sha(Path(scrabble_native.__file__).read_bytes())
    if actual_hash != frozen["binaries"][arm]:
        raise RuntimeError(f"imported binary mismatch for {arm}: {actual_hash}")
    for name, expected in frozen["sources"].items():
        if sha((REPO / name).read_bytes()) != expected:
            raise RuntimeError(f"source changed after freeze: {name}")
    lexicon = get_cached_lexicon(str(LEX))
    if len(lexicon) != 196601:
        raise RuntimeError(f"unexpected lexicon size: {len(lexicon)}")
    fixtures = json.loads((OUT / "position_fixtures.json").read_text())
    rows = []
    for fixture_index, fixture in enumerate(fixtures):
        view = deserialize_view(fixture["view"], lexicon)
        plays = native_list_plays(view.board, view.rack, lexicon)
        ranked = sorted(plays, key=lambda m: (equity(view.board, view.rack, m, lexicon_name=lexicon.name), m.score, tie_key(m)), reverse=True)
        roots = ranked[:4]
        if len(roots) != 4:
            raise RuntimeError(f"fewer than four legal root plays: {fixture['seed']}:{fixture['ordinal']}")
        worlds = []
        for wi in range(8):
            seed = 93400000 + fixture["seed"] * 31 + fixture["ordinal"] * 997 + wi
            opponent_rack, _ = physical_assignment(view.unseen, view.opponent_rack_size, seed)
            worlds.append((tuple(opponent_rack), seed ^ 0x5A17D3))
        values = []
        for move_index, move in enumerate(roots):
            move_values = []
            for opponent_rack, draw_seed in worlds:
                value = native_diagnostic_depth2_trial_value(view, move, opponent_rack, seed=draw_seed,
                                                               transition="legacy", reply_model="max_score")
                if not math.isfinite(value):
                    raise RuntimeError("nonfinite fixed-world value")
                move_values.append(value)
            values.append({"root_key": [(p.row, p.col, p.letter, p.is_blank) for p in move.placements],
                           "static_equity": equity(view.board, view.rack, move, lexicon_name=lexicon.name),
                           "score": move.score, "values": move_values, "mean": statistics.mean(move_values)})
        rows.append({"seed": fixture["seed"], "ordinal": fixture["ordinal"], "world_count": len(worlds),
                     "legal_move_count": len(plays), "roots": values})
    print(json.dumps({"arm": arm, "binary_sha256": actual_hash, "rows": rows}))


def execute():
    frozen = json.loads((OUT / "position_freeze.json").read_text())
    if sha((OUT / "position_fixtures.json").read_bytes()) != frozen["fixture_sha256"]:
        raise RuntimeError("fixture freeze mismatch")
    if sha((OUT / "position_preregistration.md").read_bytes()) != frozen["preregistration_sha256"]:
        raise RuntimeError("preregistration freeze mismatch")
    records = {}
    order = ("baseline", "treatment")
    for arm in order:
        env = dict(os.environ, M934_ARM=arm, PYTHONPATH=str(BIN_ROOT / arm), MITSAKE_NWL23_KLV2_PATH=str(KLV), SCRABBLE_ENGINE="rust", SCRABBLE_NATIVE="1")
        run = subprocess.run([sys.executable, __file__, "--worker"], env=env, capture_output=True, text=True, timeout=600)
        (OUT / f"{arm}-stderr.log").write_text(run.stderr)
        if run.returncode:
            raise RuntimeError(f"{arm} worker failed: see {arm}-stderr.log")
        record = json.loads(run.stdout)
        if record["binary_sha256"] != frozen["binaries"][arm] or len(record["rows"]) != 10:
            raise RuntimeError(f"{arm} integrity failure")
        records[arm] = record
        # Preserve full arm output but do not analyze until both integrity checks pass.
        (OUT / f"{arm}-raw.json").write_text(json.dumps(record, indent=2) + "\n")
    baseline, treatment = records["baseline"], records["treatment"]
    deltas = []
    ranks = []
    for b, t in zip(baseline["rows"], treatment["rows"], strict=True):
        if (b["seed"], b["ordinal"]) != (t["seed"], t["ordinal"]):
            raise RuntimeError("paired state mismatch")
        if [r["root_key"] for r in b["roots"]] != [r["root_key"] for r in t["roots"]]:
            raise RuntimeError("root support mismatch")
        for br, tr in zip(b["roots"], t["roots"], strict=True):
            world_deltas = [tv - bv for bv, tv in zip(br["values"], tr["values"], strict=True)]
            deltas.append({"seed": b["seed"], "ordinal": b["ordinal"], "root_key": br["root_key"],
                           "mean_delta": statistics.mean(world_deltas), "world_deltas": world_deltas})
        b_order = sorted(range(4), key=lambda i: b["roots"][i]["mean"], reverse=True)
        t_order = sorted(range(4), key=lambda i: t["roots"][i]["mean"], reverse=True)
        ranks.append({"seed": b["seed"], "ordinal": b["ordinal"], "baseline_top": b_order[0], "treatment_top": t_order[0],
                      "top_changed": b_order[0] != t_order[0], "kendall_tau": None})
    seed_means = []
    for seed in sorted({x["seed"] for x in deltas}):
        seed_means.append({"seed": seed, "mean_delta": statistics.mean(x["mean_delta"] for x in deltas if x["seed"] == seed)})
    analysis = {"experiment_id": "M-934-position-audit", "state_count": 10, "seed_clusters": len(seed_means),
                "root_world_contrasts": deltas, "per_state_rank_changes": ranks, "per_seed_cluster_mean_delta": seed_means,
                "mean_candidate_utility_delta": statistics.mean(x["mean_delta"] for x in seed_means),
                "states_with_top_root_change": sum(x["top_changed"] for x in ranks),
                "interpretation": "Mechanism diagnostic on reused public M916 states; not strength, game outcome, or compute evidence."}
    (OUT / "position_analysis.json").write_text(json.dumps(analysis, indent=2) + "\n")
    print(json.dumps({"analysis_written": True, "mean_candidate_utility_delta": analysis["mean_candidate_utility_delta"],
                      "states_with_top_root_change": analysis["states_with_top_root_change"], "seed_clusters": len(seed_means)}))


if __name__ == "__main__":
    if "--prepare" in sys.argv:
        prepare()
    elif "--freeze" in sys.argv:
        freeze()
    elif "--worker" in sys.argv:
        worker()
    elif "--execute" in sys.argv:
        execute()
    else:
        raise SystemExit("use --prepare, --freeze, --worker, or --execute")
