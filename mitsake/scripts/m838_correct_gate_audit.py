"""One-shot M838 audit mapping raw actions to the preregistered gates."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE_FREEZE = EXP / "M-838_source_freeze.json"
CORRECTION_FREEZE = EXP / "M-838_correction_freeze.json"
RAW = EXP / "M-838_results.json"
CORRECTION = EXP / "M-838_postrun_correction01.md"
OUT = EXP / "M-838_results_correction01.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError("M838 corrected audit exists; refusing a second aggregate")
    frozen = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8"))
    for item in frozen["files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M838 source freeze mismatch: {item['path']}")
    correction_frozen = json.loads(CORRECTION_FREEZE.read_text(encoding="utf-8"))
    for item in correction_frozen["files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M838 correction freeze mismatch: {item['path']}")
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    rows = {(x["condition"], x["algorithm"]): x for x in raw["rows"]}

    def count(condition, algorithm, action):
        return sum(r["selected_action"] == action
                   for r in rows[(condition, algorithm)]["replicate_rows"])

    n = 32
    outcomes = {
        "ambiguous_ismcts_exit_count": count("ambiguous_balanced", "ismcts_shared_information_nodes", "EXIT"),
        "ambiguous_determinization_continue_count": count("ambiguous_balanced", "determinization", "CONTINUE"),
        "skewed_ismcts_continue_count": count("ambiguous_skewed", "ismcts_shared_information_nodes", "CONTINUE"),
        "revealed_ismcts_continue_count": count("revealed_balanced", "ismcts_shared_information_nodes", "CONTINUE"),
        "ambiguous_ismcts_info_key_counts": rows[("ambiguous_balanced", "ismcts_shared_information_nodes")]["information_node_key_counts"],
        "ambiguous_determinization_info_key_counts": rows[("ambiguous_balanced", "determinization")]["information_node_key_counts"],
        "all_finite": all(x["all_values_finite"] for x in raw["rows"]),
    }
    gates = {
        "balanced_ismcts_ge_30_of_32": outcomes["ambiguous_ismcts_exit_count"] >= 30,
        "balanced_determinization_fused_continue_ge_30_of_32": outcomes["ambiguous_determinization_continue_count"] >= 30,
        "skewed_ismcts_ge_30_of_32": outcomes["skewed_ismcts_continue_count"] >= 30,
        "revealed_ismcts_ge_30_of_32": outcomes["revealed_ismcts_continue_count"] >= 30,
        "finite_values": outcomes["all_finite"],
        "ambiguous_ismcts_single_guess_node": outcomes["ambiguous_ismcts_info_key_counts"] == [1],
        "determinization_separates_hidden_nodes": outcomes["ambiguous_determinization_info_key_counts"] == [2],
    }
    output = {
        "experiment_id": "M-838",
        "status": "CORRECTED_GATE_AUDIT",
        "raw_results_sha256": digest(RAW),
        "source_freeze_sha256": digest(SOURCE_FREEZE),
        "correction_freeze_sha256": digest(CORRECTION_FREEZE),
        "correction_sha256": digest(CORRECTION),
        "outcomes": outcomes,
        "gates": gates,
        "all_gates_pass": all(gates.values()),
        "interpretation": "No algorithm rerun; criteria copied from preregistration and evaluated from the frozen raw actions.",
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
