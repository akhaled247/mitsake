# EX-249 preregistration: aspiration windows in bounded PEG

**Status:** preregistered before implementation; amended before replacement screen. **Lane:** exploration only; no rung promotion.

## Hypothesis and intervention

In the existing depth-1..3 one-bag known-rack PEG continuation, using the previous completed iteration's score as a depth-2/3 aspiration-window center (initial half-width 12 spread points; geometric widening on fail-low/high) will preserve exact completed-search values while reducing node/time cost enough to complete more finalist worlds within the 6,000 ms decision budget. The package includes the existing iterative TT and full-window depth 1. EX-248 LMR is off.

One integrated intervention: iterative TT PEG plus score-centered aspiration windows. The control is the EX-182 search policy without PEG refinement, at the same 6,000 ms per-decision budget. Arms use independent seed blocks and are compared as unpaired.

## Registered seeds

- Treatment screen: `20264736`–`20264740` (5 games), `EX-249_treatment_screen_20264736_5games.json`.
- Matched-budget control screen: `20264741`–`20264745` (5 games), `EX-249_control_screen_20264741_5games.json`.
- Treatment exploration confirm: `20264746`–`20264755` (10 games), only if screen is not crushed and fidelity gates pass.
- Control exploration confirm: `20264756`–`20264765` (10 games), same condition; combined confirm wall time cap 4 hours.
- Guardrail: `20264766`–`20264770` (5 games) vs `macondo-hasty-cgp`, after substantive implementation; diagnostic non-collapse only.

### Amendment 1: treatment screen recovery

The initial treatment command using `20264736`–`20264740` was launched but stopped before game 1 because `play_search_vs_macondo` forwarded the new option to `_search_agent`, whose signature lacked the argument. No JSON or game was produced. Under the preregistered no-reuse rule, that block is consumed. Replace only the treatment screen with `20264771`–`20264775`; all analysis and other registered blocks remain unchanged. This amendment was recorded before rerunning a panel.

### Amendment 2: interrupted control screen

The registered control screen on `20264741`–`20264745` was started after the treatment completed, then interrupted by the owner before any completed-game line or JSON was produced. Mark all five seeds consumed. Treatment diagnostics show zero completed finalist worlds and one fallback, failing the preregistered fidelity gate; therefore no replacement control or exploration confirm is warranted. Continue to close EX-249 with the treatment screen and interruption record, then move to a new mechanism.

All blocks are independent and are consumed if launched, including an aborted panel. Unused blocks remain unavailable for recycling.

## Gates and analysis

1. Correctness: deterministic synthetic fixtures must show aspiration and full-window alpha-beta return identical exact values. Fail-low/high must widen and terminate safely; deadline interruption must preserve existing atomic fallback.
2. Release build and focused parity tests pass; no quality floor changes.
3. Treatment screen stops as crushed under the exploration policy if mean spread ≤−40 or score rate ≤.15. Do not promote from a screen.
4. Continue to the exploration confirm only if the treatment has at least **2 eligible one-bag activations**, at least **one finalist completing all physical worlds**, and no value-equivalence or fallback correctness failure. If these fail, classify the result as activation/fidelity-inconclusive and stop EX-249 after the screen.
5. If confirm runs, report treatment and control mean spread with 95% CIs, score rate, cap-hit, eligible PEG decisions, worlds/finalists/fallbacks, nodes, aspiration fail-low/high and re-search counts, search time, and unpaired treatment-minus-control Welch 95% CI. A positive exploration result is not a rung clear.
6. Official promotion remains frozen at EX-182: mean spread ≥+8 and 95% CI lower bound >0 on its registered confirm.

## Compute and stop bounds

Maximum 8 hours agent effort for the hypothesis. Each screen is capped at 2 hours wall time; the two-arm 20-game exploration confirm is capped at 4 hours combined. Treatment and control both receive the 6,000 ms per-Mitsake-decision exploration budget. Record actual reported compute and note reporting caveats. If a cap interrupts a panel, report incomplete and infer no strength result.

## Mechanism source

Independent adaptation of iterative-deepening aspiration windows described in official Stockfish `src/search.cpp`: https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp . No Stockfish code or tuning data is copied.
