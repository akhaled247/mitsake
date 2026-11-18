# M667 development gate and held-out release

**Date:** 2026-11-16. Development results are diagnostics only; the fixed treatment, metric, and gates remain unchanged.

## Collection and integrity

The frozen one-shot collection completed 80/80 games in 1,462.91 seconds, within the 3,600-second cap. Development used seeds 20296048-20296087; the development scorer read only the matching 40-game panel and development turn stream. Held-out panel and turn files were not opened by the scorer.

Development replay passed for 640 turns: 292 legal Macondo plays met `bag_count_before >= 10` across all 40 groups, with 28 exchanges, no passes, no playout settlements, and zero Mitsake rack leaks. All games reached the 16-ply cap. The development support is sufficient to proceed to the already-frozen held-out run.

## Frozen diagnostic artifact

- Source freeze SHA-256: `54d85b8f44ddf92b9f0ef067615dde80c16f137071077a16c00076d36dc7b422`.
- Collection manifest SHA-256: `998f7be31d8fef51d2b46121b0a48532c4962c20b8e2e1fc7a6dffeec068c9ae`.
- Development analysis SHA-256: `55aa5abcb843734d2cbac17f21eba83f0cb702bff9d99c55e3fe03949dbe04ea`.
- Development turn stream SHA-256: `95894a4a5ec4c5ac685998ed98f3f27bc3d7ca18f24107f488f14fddc6e356ac`.
- Development panel SHA-256: `b4390aebe281e47b26ac4c0f1924a3e05e749351b11adf30046d8cea9799f0a4`.

The scorer emitted development predictive diagnostics, including a game-weighted gain of +0.02003 nats/action. This value is recorded as discovery-stage information only: it does not alter the frozen model, priors, filter, threshold, or primary metric and is not treated as confirmation. No code or model selection follows from it. Held-out outcomes now proceed exactly once under the preregistered gate.
