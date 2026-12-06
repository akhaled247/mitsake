#!/usr/bin/env python3
"""Descriptive post-screen first-divergence audit; not a second outcome analysis."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
SEEDS = range(20297488, 20297496)
ARMS = ("recompute_500ms", "cached_onepass_400ms")


def turns(seed: int, arm: str, game_index: int) -> list[dict]:
    path = DATA / str(seed) / arm / "turns.jsonl"
    return [row for row in (json.loads(line) for line in path.read_text().splitlines() if line)
            if row["game_index"] == game_index]


def same_prestate(a: dict, b: dict) -> bool:
    return (a["board_before"] == b["board_before"]
            and a["scores_before"] == b["scores_before"]
            and a["bag_count_before"] == b["bag_count_before"]
            and a["rack_sizes_before"] == b["rack_sizes_before"]
            and a["player"] == b["player"])


def main() -> None:
    rows = []
    for seed in SEEDS:
        for game_index in (0, 1):
            control = turns(seed, ARMS[0], game_index)
            treatment = turns(seed, ARMS[1], game_index)
            first = None
            for index, (c, t) in enumerate(zip(control, treatment)):
                if (c["player"], c["move_notation"], c["move_kind"]) != (
                        t["player"], t["move_notation"], t["move_kind"]):
                    first = (index, c, t)
                    break
            if first is None:
                rows.append({"seed": seed, "game_index": game_index,
                             "first_action_divergence": None,
                             "identical_action_count": min(len(control), len(treatment)),
                             "control_action_count": len(control),
                             "treatment_action_count": len(treatment)})
                continue
            index, c, t = first
            rows.append({
                "seed": seed,
                "game_index": game_index,
                "first_action_divergence": index,
                "first_diverging_agent": c["agent_id"],
                "same_prestate": same_prestate(c, t),
                "board_occupied_rows": sum(row != "..............." for row in c["board_before"]),
                "bag_count_control": c["bag_count_before"],
                "bag_count_treatment": t["bag_count_before"],
                "scores_before_control": c["scores_before"],
                "scores_before_treatment": t["scores_before"],
                "control": {"agent": c["agent_id"], "move": c["move_notation"],
                            "move_score": c["move_score"], "decision_ms": c["decision_elapsed_ms"]},
                "treatment": {"agent": t["agent_id"], "move": t["move_notation"],
                              "move_score": t["move_score"], "decision_ms": t["decision_elapsed_ms"]},
            })

    opponent_first = sum(r.get("first_diverging_agent") == "macondo-simming" for r in rows)
    search_first = sum(r.get("first_diverging_agent") == "search" for r in rows)
    identical = sum(r.get("first_action_divergence") is None for r in rows)
    lines = [
        "# M900 descriptive position audit",
        "",
        "This is post-screen descriptive diagnosis, not a second hypothesis test. It uses the already analyzed M900 games and makes no promotion claim.",
        "",
        f"Across 16 seat-swapped game pairs, the logged action sequences first differed in {len(rows) - identical}; {opponent_first} first differences were Macondo actions, {search_first} were Mitsake actions, and {identical} pairs had identical logged actions throughout.",
        "The rows record the first action mismatch in each game pair. When Macondo diverges first, later Mitsake positions are no longer a same-position comparison. The output logs do not contain per-turn full rack contents, so exact root-candidate reconstruction for those choices is not possible from this block.",
        "",
        "| Seed | Game | First mismatch at action | First diverging agent | Same observed pre-state | Control action | Treatment action | Bag before C/T |",
        "|---:|---:|---|---|---|---|---|",
    ]
    for r in rows:
        if r["first_action_divergence"] is None:
            lines.append(f"| {r['seed']} | {r['game_index']} | none ({r['identical_action_count']} actions) | same sequence | yes | — | — | — |")
        else:
            c, t = r["control"], r["treatment"]
            lines.append(f"| {r['seed']} | {r['game_index']} | {r['first_action_divergence']} | {r['first_diverging_agent']} | {r['same_prestate']} | {c['move']} ({c['move_score']}) | {t['move']} ({t['move_score']}) | {r['bag_count_control']}/{r['bag_count_treatment']} |")
    lines.extend([
        "",
        "## Interpretation and follow-up",
        "",
        "The observed initial racks and ordered-bag fingerprints matched across arms and seat swaps, but identical positions did not always produce identical first Macondo SIMMING moves. The pinned Macondo source derives a separate random stream for each simulation worker in `montecarlo/montecarlo.go` (`makeRNGs`); `simThreaded` allocates simulation iterations dynamically to goroutines. This is a plausible source of run-to-run variation under the same seed and position, though this audit does not prove that scheduling caused each observed divergence. The randomized eight-cluster comparison remains the registered result; this finding explains why a small screen can be noisy.",
        "",
        "The two first Mitsake divergences occur at identical logged pre-states: seed 20297490 game 0 chose the same-scoring 82-point placement under both arms; seed 20297494 game 1, with an empty bag, selected 28 points (`MEM`) under control versus 26 (`JIVE`) under treatment. The latter game finished +55 for control versus a draw for treatment. These are concrete candidates for deeper root-choice diagnosis, but full rack telemetry was not saved, so this block cannot establish whether the two-point move difference caused the game result.",
        "",
        "Seed 20297493 game 1 illustrates why later move strings should not be compared as if they were the same position: after a Macondo action first diverged, control later played the 91-point `NOVENAS` while treatment played `NOVA` on a different observed board/bag state. That is descriptive trajectory evidence, not a matched decision comparison.",
        "",
        "A follow-up screen should capture each decision's full rack, pre-move CGP/state fingerprint, legal root candidate set, root-equity ranks, evaluated trials, deadline stop reason, and selected move. Before using SIMMING as the evaluator in small paired screens, validate repeated-run determinism at fixed position/thread count; otherwise increase the preregistered number of independent clusters and report opponent variability explicitly. Any follow-up requires a new seed reservation and frozen protocol. No M900 seed is reused.",
        "",
    ])
    report = {"audit_type": "descriptive first-action divergence", "clusters": 8,
              "paired_games": len(rows), "first_divergences": len(rows) - identical,
              "macondo_first_divergences": opponent_first, "mitsake_first_divergences": search_first,
              "identical_action_sequences": identical, "pairs": rows,
              "inferential_reanalysis": False, "promotion_authorized": False}
    (HERE / "diagnostics.json").write_text(json.dumps(report, indent=2) + "\n")
    (HERE / "diagnostics.md").write_text("\n".join(lines))
    print(json.dumps({k: report[k] for k in report if k != "pairs"}, indent=2))


if __name__ == "__main__":
    main()
