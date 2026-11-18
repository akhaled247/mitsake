"""Bounded M694 training worker for one public root."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def main(stage: str, root_index: int) -> None:
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m683_protocol import action_record
    from scrabble_engine.m683_rollout import top_equity_support
    from scrabble_engine.m694_decision_value import train_root

    cohort_path = EXP / f"M-694_{stage}_cohort.json"
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    root = cohort["roots"][root_index]
    row = root["public_state"]
    lexicon = get_cached_lexicon(str(ROOT / "mitsake/lexicons/nwl23.txt"))
    template = public_state_to_template(row, lexicon)
    root_actions = top_equity_support(template, count=4)
    if len(root_actions) != 4:
        raise RuntimeError("frozen M694 root support is not four actions")
    root_id = f"M694-train:{stage}:{root['source_seed']}:{root['turn_index']}"
    arms = train_root(template, root_actions, root_player=int(row["player"]),
                      root_id=root_id, repetitions=5, simulations=512)
    for repetitions in arms.values():
        for repetition in repetitions:
            repetition["selected_action"] = action_record(
                root_actions[repetition["selected_root_index"]]
            )
    print(json.dumps({
        "experiment": "M694", "stage": stage,
        "source_seed": root["source_seed"], "turn_index": root["turn_index"],
        "public_root_sha256": root["public_root_sha256"],
        "root_action_support": [action_record(a) for a in root_actions],
        "treatment": arms["treatment"], "control": arms["control"],
        "complete": True, "hidden_rack_or_bag_order_persisted": False,
    }, sort_keys=True), flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"development", "heldout"}:
        raise SystemExit("usage: m694_train_worker.py development|heldout ROOT_INDEX")
    main(sys.argv[1], int(sys.argv[2]))
