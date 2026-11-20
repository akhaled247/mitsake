"""Score fresh M738 roots, then freeze QD elite/control identities before exact work."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-738_public_cohort.json"
PILOTS = EXP / "M-738_pilot_scores.json"
PAIRS = EXP / "M-738_frozen_pairs.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def freeze() -> dict:
    if PILOTS.exists() or PAIRS.exists():
        raise FileExistsError("M738 pilot/frozen-pair artifact exists; no rerun or replacement")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if cohort.get("status") != "PUBLIC_COHORT_FROZEN" or len(cohort.get("roots", [])) != 80:
        raise ValueError("M738 public cohort status/quota gate failed")
    if cohort.get("bag_counts") != {"1": 40, "2": 40}:
        raise ValueError("M738 exact-bag quota failed")
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m738_discovery import pilot_candidate

    lexicon = get_cached_lexicon(default_lexicon_path())
    candidates, audits = [], []
    for row in cohort["roots"]:
        candidate, audit = pilot_candidate(row, lexicon)
        candidates.append(candidate)
        audits.append(audit)
    from scrabble_engine.m738_discovery import select_qd_pairs
    selected = select_qd_pairs(candidates, minimum_cells=16, maximum_cells=24)
    lookup = selected.pop("candidate_by_id")
    pilot_payload = {
        "experiment": "M738", "status": "PILOT_SCORES_FROZEN",
        "cohort_sha256": cohort["cohort_sha256"], "root_audits": audits,
    }
    pilot_payload["pilot_sha256"] = _sha(pilot_payload)
    pair_payload = {
        key: value for key, value in selected.items()
    }
    pair_payload.update({
        "cohort_sha256": cohort["cohort_sha256"],
        "pilot_sha256": pilot_payload["pilot_sha256"],
        "pairs": [
            {**pair,
             "elite_public_sha256": _sha(lookup[tuple(pair["elite_root_id"])].public_state),
             "control_public_sha256": _sha(lookup[tuple(pair["control_root_id"])].public_state)}
            for pair in pair_payload["pairs"]
        ],
    })
    # Include integrity references in the frozen hash; exact outcomes are not yet opened.
    pair_payload.pop("pair_list_sha256", None)
    pair_payload["pair_list_sha256"] = _sha(pair_payload)
    for path, payload in ((PILOTS, pilot_payload), (PAIRS, pair_payload)):
        temp = path.with_name(path.name + ".tmp")
        temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(path)
    return {"status": "PAIR_LIST_FROZEN_PRE_EXACT", "root_count": len(candidates),
            "archive_coverage": pair_payload["archive_coverage"],
            "paired_cell_count": pair_payload["paired_cell_count"],
            "pair_list_sha256": pair_payload["pair_list_sha256"],
            "pilot_sha256": pilot_payload["pilot_sha256"]}


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2))
