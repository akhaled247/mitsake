"""Open exact M738 values only for the hashed, pre-frozen elite/control pairs."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-738_public_cohort.json"
PAIRS = EXP / "M-738_frozen_pairs.json"
PILOTS = EXP / "M-738_pilot_scores.json"
OUT = EXP / "M-738_exact_results.json"
FAIL = EXP / "M-738_exact_retired.json"
TOTAL_CAP_SECONDS = 14_400.0
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def score() -> dict:
    if OUT.exists() or FAIL.exists():
        raise FileExistsError("M738 exact outcome artifact exists; no rerun or replacement")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    frozen = json.loads(PAIRS.read_text(encoding="utf-8"))
    pilots = json.loads(PILOTS.read_text(encoding="utf-8"))
    claimed_hash = frozen.get("pair_list_sha256")
    hash_body = {key: value for key, value in frozen.items() if key != "pair_list_sha256"}
    if claimed_hash != _sha(hash_body):
        raise ValueError("M738 frozen pair-list hash mismatch")
    if frozen.get("cohort_sha256") != cohort.get("cohort_sha256"):
        raise ValueError("M738 frozen pair list points to a different source cohort")
    pilot_hash = pilots.get("pilot_sha256")
    if pilots.get("cohort_sha256") != cohort.get("cohort_sha256") or pilot_hash != _sha(
        {key: value for key, value in pilots.items() if key != "pilot_sha256"}
    ) or frozen.get("pilot_sha256") != pilot_hash:
        raise ValueError("M738 pilot-score integrity chain failed")
    roots = {tuple((int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))): row
             for row in cohort["roots"]}
    pairs = frozen.get("pairs", [])
    if len(pairs) < 16 or len(pairs) > 24:
        raise ValueError("M738 frozen pair count outside 16..24")
    from scrabble_engine.m738_qd import RootCandidate
    from scrabble_engine.m738_discovery import select_qd_pairs
    pilot_by_id = {}
    for audit in pilots.get("root_audits", []):
        rid = tuple(map(int, audit["root_id"]))
        if rid in pilot_by_id:
            raise ValueError("M738 pilot audit contains duplicate root identities")
        pilot_by_id[rid] = audit
    if set(pilot_by_id) != set(roots):
        raise ValueError("M738 pilot audit does not cover the source cohort exactly")
    candidates = [RootCandidate(
        rid, tuple(map(int, audit["descriptor"])), float(audit["pilot_regret"]), roots[rid]
    ) for rid, audit in sorted(pilot_by_id.items())]
    reproduced = select_qd_pairs(candidates, minimum_cells=16, maximum_cells=24)
    reproduced_pairs = [{
        "descriptor": pair["descriptor"], "elite_root_id": pair["elite_root_id"],
        "control_root_id": pair["control_root_id"],
        "elite_pilot_regret": pair["elite_pilot_regret"],
        "control_pilot_regret": pair["control_pilot_regret"],
    } for pair in reproduced["pairs"]]
    observed_pairs = [{key: pair[key] for key in (
        "descriptor", "elite_root_id", "control_root_id",
        "elite_pilot_regret", "control_pilot_regret",
    )} for pair in pairs]
    if observed_pairs != reproduced_pairs:
        raise ValueError("M738 frozen elite/control list failed independent reproduction")
    identifiers = []
    for pair in pairs:
        elite = tuple(map(int, pair["elite_root_id"]))
        control = tuple(map(int, pair["control_root_id"]))
        if elite not in roots or control not in roots or elite == control:
            raise ValueError("M738 pair references missing/duplicate source roots")
        if elite in identifiers or control in identifiers:
            raise ValueError("M738 frozen pairs reuse a root")
        identifiers.extend((elite, control))
        if _sha(roots[elite]) != pair["elite_public_sha256"]:
            raise ValueError("M738 elite public-state hash mismatch")
        if _sha(roots[control]) != pair["control_public_sha256"]:
            raise ValueError("M738 control public-state hash mismatch")

    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m738_discovery import exact_pair_value

    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.monotonic()
    results = []
    try:
        for pair_index, pair in enumerate(pairs):
            values = {}
            for role in ("elite", "control"):
                root_id = tuple(map(int, pair[f"{role}_root_id"]))
                if time.monotonic() - started >= TOTAL_CAP_SECONDS:
                    raise TimeoutError("M738 14,400-second aggregate exact-evaluation cap reached")
                result = exact_pair_value(roots[root_id], lexicon)
                values[role] = result
            results.append({"pair_index": pair_index, "descriptor": pair["descriptor"],
                            "elite": values["elite"], "control": values["control"]})
    except BaseException as exc:
        failure = {
            "experiment": "M738", "status": "SOURCE_FRAME_RETIRED_NO_PARTIAL_VALUES",
            "pair_list_sha256": claimed_hash, "completed_pairs_in_memory": len(results),
            "error": f"{type(exc).__name__}: {exc}",
            "elapsed_seconds": time.monotonic() - started,
        }
        FAIL.write_text(json.dumps(failure, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        raise
    payload = {
        "experiment": "M738", "status": "EXACT_VALUES_COMPLETE",
        "cohort_sha256": cohort["cohort_sha256"], "pair_list_sha256": claimed_hash,
        "elapsed_seconds": time.monotonic() - started, "pairs": results,
    }
    payload["results_sha256"] = _sha(payload)
    temp = OUT.with_name(OUT.name + ".tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    return {"status": payload["status"], "pair_count": len(results),
            "results_sha256": payload["results_sha256"],
            "elapsed_seconds": payload["elapsed_seconds"]}


if __name__ == "__main__":
    print(json.dumps(score(), indent=2))
