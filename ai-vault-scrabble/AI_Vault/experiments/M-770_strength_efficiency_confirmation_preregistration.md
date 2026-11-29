# M770 preregistration: fresh M752-package confirmation

**Status:** preregistered before source freeze and seed invocation. **Purpose:** independent strength/efficiency confirmation; not a champion-promotion court.

## Prior-attempt audit

M768 was invalidated after one complete cluster because its spread was exposed during an integrity probe. M769 was aborted after a help-command mistake launched its collector before the required source freeze; one seed produced partial turns, with no completed panel or outcome inspection. Retire all seeds 20297208-20297271. Neither attempt produced a usable strength result or informed package/threshold changes. M770 uses a fresh block and the same package, metrics, and criteria already fixed in M768/M769.

## Hypothesis and frozen package

The exact M752 16-worker package has a positive general playing-strength advantage over pinned Macondo v0.13.9 SIMMING while consuming less aggregate decision wall across seat-swapped games.

Mitsake uses NWL23 and the Rust engine; 12 `equity_score_union` candidates; 8 trials per root; depth 2; 6000 ms rollout cap; 16 rollout workers; `legacy_fixed` parallel root policy; uniform depth-2 allocator; exact endgame threshold 6; all other settings as in M755. Persistent-worker reuse is disabled and root-work tracing is unset. No paired halving or M760 treatment.

Opponent is pinned Macondo v0.13.9 SIMMING_BOT with NWL23 and standard Stop99/endgame settings on the same 16-logical-CPU host. The 1800-second per-cluster watchdog is fault containment, not Macondo's search budget. Run serially and compare actual per-game total decision wall, not hypothetical per-move times.

## Seeds and collection

Reserve and validate 32 fresh official seed clusters 20297272-20297303, two games per cluster with seat swap and initial agent racks preserved (64 games). No interim outcome analysis, stopping, retries, or replacement seeds. Failed clusters retire with their reason. Require at least 28 valid clusters for summary; below that is feasibility-inconclusive.

Run the serial driver with explicit `--execute` only after source freeze and hash verification. The driver may print and persist seed, elapsed time, exit status, and process-integrity flags only. It must not open or report panel scores, spreads, wins, or game outcomes. Stop on process/helper CPU coverage or protocol integrity failure. Open outcome artifacts only after all scheduled clusters complete or the frozen integrity stop occurs.

M755's four development clusters had paired-spread SD 61.84. Under a normal cluster model, n=32 gives approximately 87.5% two-sided 5%-level power to detect the development mean +35.125. This power estimate is uncertain because it uses four clusters; M770 remains one fixed confirmation with no interim peeking.

## Outcomes and fixed criteria

Primary strength outcome: cluster mean search-minus-Macondo spread over the two seat-swapped games; report mean and two-sided 95% Student-t interval. Pass requires mean at least +10 points/game and interval lower endpoint above zero.

Primary efficiency outcome: cluster total Mitsake decision wall divided by total Macondo decision wall across the same games; analyze cluster log ratios and report geometric mean plus two-sided 95% t interval. Pass requires the one-sided 95% t upper bound for mean log ratio below zero. Process CPU is secondary. The joint research claim requires both primary criteria and valid integrity. No champion/default or formal promotion-gate changes follow.

Keep completed legal fallback/cap-hit games. Exclude only whole clusters for frozen protocol integrity failures, never based on outcomes or elapsed time. Freeze code, binaries, lexicon, runner and aggregator hashes before invoking seed 20297272. Store full artifacts and exact reproduction commands in the vault.
