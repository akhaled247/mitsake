"""Append M739 disposition facts without rewriting legacy mixed-encoding logs."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
ENTRIES = {
    ROOT / "docs" / "plan" / "benchmark-seeds.md": (
        "\n\n**M739 development retirement (2026-11-19):** Retire used one-shot HASTY seeds 20297000-20297019 and SIMMING 20297020-20297039 after the frozen development prediction gate failed (-0.45495 nats/choice; confirmation not collected). Retire proposed confirmation 20297040-20297079 unused; it was never reserved or invoked. No replacements. Next fresh Macondo seed 20297080. See M-739 disposition and seed-retirement record.\n"
    ),
    VAULT / "EXPERIMENT_REGISTRY.md": (
        "\n| M-739 | Cross-fitted conditional opponent reply-choice model | Opponent action/reply policy (streak 1); fresh NWL23 Macondo v0.13.9 action choices; four-fold complete-game cross-fit | **FAIL_DO_NOT_COLLECT_CONFIRMATION.** Pooled treatment gain -0.45495 nats/choice, dev cluster CI [-0.55699,-0.35904]; profile controls selected HASTY T2 / SIMMING T6; integrity passed, no strength inference. Retire used 20297000-20297039; unused confirmation 20297040-20297079 retired unused. | M-739_disposition.md, prereg/amendments, Tier1/Tier2, freeze v02, reservation/amendment, integrity audit and analysis |\n"
    ),
    VAULT / "HYPOTHESES.md": (
        "\n\n**H-M739 (Opponent action/reply; streak 1):** A pooled six-feature conditional logit over legal choices was predicted to improve heldout choice log likelihood versus training-selected profile-specific equity-softmax controls. Development falsified advancement: -0.45495 nats/choice (95% descriptive game-cluster CI [-0.55699,-0.35904]); HASTY -0.76138, SIMMING -0.14852. Confirmation was not collected. Reject this exact pooled model on this cohort; do not tune on its labels. No decision or strength evidence. Fresh QD root-discovery experiment selected for M740. See M739 disposition and results.\n"
    ),
    VAULT / "DECISION_LOG.md": (
        "\n\n**2026-11-19 - M739 disposition / M740 route:** M739's frozen 40-game development cohort passed collection/replay integrity (20 games/profile, 448 legal choices, zero search-rack leaks), but the pooled conditional-logit treatment scored -0.45495 nats/choice versus training-selected fixed equity-softmax controls (descriptive game-cluster 95% CI [-0.55699,-0.35904]). HASTY was -0.76138; SIMMING -0.14852. The preregistered development gate failed, so confirmation seeds 20297040-20297079 were not reserved/used and are retired unused. Retire used seeds 20297000-20297039; no replacement. No strength inference or default/champion change. After the required three-family slate, select M740 fresh MAP-Elites counterexample discovery with a quota-bounded collector and exact observation-consistent regret scorer. M738 data/trace and all M739 labels are excluded.\n"
    ),
    VAULT / "SESSION_LOG.md": (
        "\n\n**2026-11-19 M739 development disposition:** Tier1 retry passed 9/9; seed-free exact-logit oracle max probability error 1.39e-16 and 10,000 action-row fit runtime 0.179s. The fresh HASTY/SIMMING development collection completed 40/40 games in 948.92s. Frozen replay/cross-fit integrity passed: 227 HASTY and 221 SIMMING legal choices, 20 eligible game groups/profile, no search-rack leak, and no fold overlap. Conditional-logit minus per-profile training-selected equity-softmax mean was -0.45495 nats/choice (descriptive stratified game-cluster 95% CI [-0.55699,-0.35904]); HASTY -0.76138 and SIMMING -0.14852. Do not collect confirmation or tune on these labels. Retire used 20297000-20297039 and unused confirmation proposal 20297040-20297079; next fresh seed 20297080. No strength inference. M740 slate selects fresh QD champion-action counterexample discovery.\n"
    ),
    VAULT / "RESEARCH_INDEX.md": (
        "\n- **M739 disposition:** Cross-fitted pooled conditional logit failed development (-0.45495 nats/choice; descriptive CI [-0.55699,-0.35904]); confirmation was not collected. Integrity passed and no strength inference. See `experiments/M-739_disposition.md`.\n- **M740 selected:** Fresh MAP-Elites champion-action counterexample discovery under Root candidate generation/action support, after a three-family slate. M738 algorithmic mechanism was untested; its seeds/data remain retired and excluded. Preregister quota-bounded collection and exact scorer before any new source seeds. See `experiments/M-739_post_disposition_three-family-slate.md`.\n"
    ),
    VAULT / "CURRENT_STATE.md": (
        "\n\n## Current NWL23 mission state (2026-11-19; M739 disposed)\n\nChampion `champion-guarded-legacy-depth1` and production defaults remain unchanged. M739's conditional-choice model failed its preregistered development advancement gate (-0.45495 nats/choice); confirmation was not collected. Used source seeds 20297000-20297039 and unused confirmation proposal 20297040-20297079 are retired. No strength inference. Current selected route is M740 fresh MAP-Elites champion-action counterexample discovery with a quota-bounded collector; M738 and M739 data are prohibited. See `AGENT_CURRENT.md` and the M739 disposition checkpoint.\n"
    ),
}
MARKERS = {
    "benchmark-seeds.md": b"M739 development retirement",
    "EXPERIMENT_REGISTRY.md": b"| M-739 |",
    "HYPOTHESES.md": b"H-M739 (Opponent action/reply; streak 1)",
    "DECISION_LOG.md": b"M739 disposition / M740 route",
    "SESSION_LOG.md": b"M739 development disposition",
    "RESEARCH_INDEX.md": b"M739 disposition:** Cross-fitted",
    "CURRENT_STATE.md": b"Current NWL23 mission state (2026-11-19; M739 disposed)",
}


def main() -> None:
    for path, entry in ENTRIES.items():
        path_bytes = path.read_bytes()
        if MARKERS[path.name] in path_bytes[-6000:]:
            raise SystemExit(f"M739 disposition already appears at tail of {path}")
        with path.open("ab") as stream:
            stream.write(entry.encode("utf-8"))
            stream.flush()
            os.fsync(stream.fileno())
    print(f"appended {len(ENTRIES)} M739 disposition records")


if __name__ == "__main__":
    main()
