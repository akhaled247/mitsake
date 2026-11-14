# EX-281 disposition: wide-GADDAG posterior screen

**Date:** 2026-11-07. **Status:** screen ineligible; paired control interrupted during an unusually expensive Macondo response. **Promotion:** none; EX-182 remains frozen.

## Preregistered question

EX-281 asked whether replacing the 64-particle observed-play posterior's native likelihood generator with M-331's exact wide GADDAG could bring live decision compute within +/-5% of the uniform-rack control while preserving the earlier directional strength signal. No change to champion defaults was authorized.

## Treatment (complete)

Five games on seeds `20266249-20266253` completed without truncation:

- 0 wins, 0 draws, 5 losses; score rate 0.00.
- Mean spread -71.8; approximate 95% interval [-133.3, -10.3].
- Mean measured search time 4,071.2 ms/decision, including posterior inference; mean root generation 3,855.0 ms/decision.
- 17/58 depth-2 cap hits (29.31%); 13/58 deadline overruns, total 11,453 ms, maximum 1,995 ms.
- 51 posterior updates, 3,264 particles, ESS sum 1,713.7, 7 fallbacks (all due to no observed opponent play or no previous action).
- Panel wall time 535.9 seconds.

The treatment fails the preregistered non-crushed gate (mean spread must exceed -40 and score rate must exceed .15). This screen cannot advance to confirmation.

## Control (incomplete; diagnostic only)

The uniform control began on the same five seeds. Games 0 and 1 completed with spreads -67 and +43. Game 2 (seed `20266251`) was interrupted during a computationally expensive Macondo response: the turn log stopped after Mitsake's 21st turn with a nonterminal state while the helper continued consuming CPU. The panel was stopped for bounded resource use before its configured helper timeout of 1,200 seconds; the surviving helper child was explicitly terminated. There is no control summary JSON, and the remaining games were not run. Partial trace: `bench-external/EX-281_uniform_control_20266249_5games.jsonl`.

This is an incomplete run, not a game loss or a valid spread observation. The partial control cannot be used to estimate arm mean, paired spread, WDL, or compute match. No treatment-control compute comparison is available. The configured `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` is in seconds (20 minutes), so it had not expired when the run was stopped. Ctrl-C left the direct helper child alive, requiring explicit cleanup; this is a process-cleanup limitation to address before future interruption-prone panels.

## Conclusion and archive

The tested package is not eligible: treatment was crushed, and its matched compute gate is unmeasured because control did not finish. The live strength signal is unfavorable, but this five-game result is exploratory and does not establish general strength. M-331's 34.4% fixed-state likelihood-generation speedup did not prevent high live root-generation latency (3,855 ms/decision); this suggests the full-turn cost bottleneck includes substantial legal root enumeration outside, or beyond, the posterior likelihood path. Treat this as a diagnostic clue, not a causal attribution, until instrumented.

Retire all screen seeds `20266249-20266253` as consumed; do not recycle partial games. No confirm/guardrail block was reserved or run. Next fresh strength seed is `20266254`. Preserve the treatment JSON/JSONL and incomplete control JSONL. No production defaults or champion changed; rung 13 remains blocked on the frozen EX-182 `significant_win` requirement.

## Reproduction and continuation

Treatment command: see `EX-281_wide_gaddag_posterior_preregistration.md` and the artifact metadata in `bench-external/EX-281_gaddag_treatment_20266249_5games.json`. The control invocation used the same panel arguments and seeds, with `--search-opponent-rack-model uniform`; it was interrupted and must not be rerun on these seeds.

Next research action: continue M-333's independent adaptive-posterior mechanism investigation. Before another strength panel, inspect the expensive Macondo endgame response and root-generation cost, and make interruption cleanup reliable; retain the bounded 1,200-second helper timeout and do not count incomplete control telemetry as a completed experiment.
