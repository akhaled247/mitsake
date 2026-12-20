"""M1211: Pareto root admission vs six-equity roots on early public views."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _board_after, _rollout_trial_value, _sample_tiles  # noqa: E402
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays, notation  # noqa: E402
from scrabble_engine.search_stats import SearchStats  # noqa: E402
from scripts.m1198_score_diverse_root_admission import _choose, _normalize, _stable_id

PREREG = EXP / "M1211_pareto_root_admission_preregistration.md"
PROGRESS = EXP / "M1211_pareto_root_admission_progress.jsonl"
OUTPUT = EXP / "M1211_pareto_root_admission_results.json"
HOLDOUTS = 128
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_111_001


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ci(values: dict[int, float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    keys = sorted(values)
    draws = sorted(
        sum(values[rng.choice(keys)] for _ in keys) / len(keys)
        for _ in range(BOOTSTRAP_REPLICATES)
    )
    return [draws[int(.025 * len(draws))], draws[int(.975 * len(draws)) - 1]]


def select_positions(lexicon) -> tuple[list[dict], dict[str, str]]:
    positions: list[dict] = []
    hashes: dict[str, str] = {}
    for cluster in range(11, 21):
        path = EXP / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"
        if not path.is_file():
            raise FileNotFoundError(path)
        hashes[str(path.relative_to(REPO)).replace("\\", "/")] = sha(path)
        found = None
        with path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                event = json.loads(line)
                if event.get("event") != "decision_start" or event.get("engine") != "Mitsake":
                    continue
                raw = event.get("view")
                if not isinstance(raw, dict) or int(raw["bag_count"]) <= 45:
                    continue
                public = _normalize(raw)
                view = deserialize_view(public, lexicon)
                if not generate_plays(view.board, view.rack, lexicon):
                    continue
                found = {
                    "cluster": cluster,
                    "trace": str(path.relative_to(REPO)).replace("\\", "/"),
                    "line": line_number,
                    "view": public,
                }
                break
        if found is None:
            raise ValueError(f"no legal early public decision for cluster {cluster}")
        positions.append(found)
    return positions, hashes


def main() -> int:
    if PROGRESS.exists() or OUTPUT.exists():
        raise FileExistsError("refusing to overwrite M1211 artifacts")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lexicon.name):
        raise RuntimeError("M1211 requires local NWL23 KLV2")
    klv = configured_klv2_path()
    native_dir = ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = sorted(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1 or not klv.is_file():
        raise RuntimeError("M1211 frozen native/KLV2 dependencies are unavailable")
    positions, input_hashes = select_positions(lexicon)
    prereg_hash = sha(PREREG)
    rows: list[dict] = []
    for item in positions:
        view = deserialize_view(item["view"], lexicon)
        search_seed = 12_111_000 + item["cluster"]
        control, control_ms, control_n, control_ids = _choose(
            view, seed=search_seed, roots=6, pool="equity", lexicon=lexicon
        )
        treatment, treatment_ms, treatment_n, treatment_ids = _choose(
            view, seed=search_seed, roots=3,
            pool="pareto_score_leave_exposure", lexicon=lexicon,
        )
        if treatment_n > control_n or treatment_n > 6:
            raise ValueError(f"Pareto selector exceeded six-root control at cluster {item['cluster']}")
        legal = {notation(view.board, move): move for move in generate_plays(view.board, view.rack, lexicon)}
        if control not in legal or treatment not in legal:
            raise ValueError(f"selected illegal action at cluster {item['cluster']}")
        holdout_seed = 12_112_000 + item["cluster"]
        rng = random.Random(holdout_seed)
        worlds = [
            _sample_tiles(Counter(view.unseen), view.opponent_rack_size, rng)
            for _ in range(HOLDOUTS)
        ]
        cm, tm = legal[control], legal[treatment]
        cb, tb = _board_after(view.board, cm), _board_after(view.board, tm)
        deltas = []
        holdout_started = time.perf_counter()
        for rack in worlds:
            cv = _rollout_trial_value(
                view, cm, cb, rack, reply_eval="max_score",
                rollout_utility="legacy", stats=SearchStats(),
            )
            tv = _rollout_trial_value(
                view, tm, tb, rack, reply_eval="max_score",
                rollout_utility="legacy", stats=SearchStats(),
            )
            deltas.append(tv - cv)
        row = {
            "cluster": item["cluster"], "trace": item["trace"], "line": item["line"],
            "view_sha256": hashlib.sha256(json.dumps(
                item["view"], sort_keys=True, separators=(",", ":")
            ).encode()).hexdigest(),
            "search_seed": search_seed, "holdout_seed": holdout_seed,
            "control": {"action": control, "root_count": control_n,
                        "root_ids": sorted(control_ids), "selection_wall_ms": control_ms},
            "treatment": {"action": treatment, "root_count": treatment_n,
                          "root_ids": sorted(treatment_ids), "selection_wall_ms": treatment_ms},
            "action_changed": control != treatment,
            "root_overlap": len(control_ids & treatment_ids),
            "holdout_worlds": HOLDOUTS,
            "heldout_utility_delta_treatment_minus_control": sum(deltas) / HOLDOUTS,
            "holdout_wall_ms": (time.perf_counter() - holdout_started) * 1000.0,
        }
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            stream.flush()
            import os
            os.fsync(stream.fileno())
        print(f"completed {len(rows)}/{len(positions)} positions", flush=True)

    per_position = {row["cluster"]: row["heldout_utility_delta_treatment_minus_control"] for row in rows}
    mean_delta = sum(per_position.values()) / len(per_position)
    result = {
        "experiment_id": "M1211", "status": "COMPLETE_FROZEN_POSITION_DIAGNOSTIC",
        "preregistration_sha256": prereg_hash,
        "input_trace_sha256": input_hashes,
        "source_sha256": {
            str(path.relative_to(REPO)).replace("\\", "/"): sha(path)
            for path in sorted((ROOT / "scrabble_engine").glob("*.py"))
        },
        "asset_sha256": {
            str(path.relative_to(REPO)).replace("\\", "/") if path.is_relative_to(REPO) else str(path): sha(path)
            for path in (native_files[0], default_lexicon_path(), klv)
        },
        "positions": len(rows), "action_changes": sum(row["action_changed"] for row in rows),
        "mean_heldout_utility_delta_treatment_minus_control": mean_delta,
        "cluster_bootstrap_95_ci": ci(per_position),
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "holdout_worlds_per_position": HOLDOUTS, "position_results": rows,
        "decision_gate_met": (
            sum(row["action_changed"] for row in rows) >= 3
            and mean_delta >= 1.0
            and ci(per_position)[0] > 0.0
            and all(row["treatment"]["root_count"] <= row["control"]["root_count"] for row in rows)
        ),
        "outcomes_read": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "status", "positions", "action_changes",
        "mean_heldout_utility_delta_treatment_minus_control",
        "cluster_bootstrap_95_ci", "decision_gate_met",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
