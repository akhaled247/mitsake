# EX-250 preregistration: principal-variation search in bounded PEG

**Status:** preregistered before implementation; amended before the replacement screen. **Lane:** exploration only; no rung promotion.

## Hypothesis and intervention

With existing deterministic TT/history move ordering, PVS zero-window scouts for later actions in each bounded one-bag PEG alpha-beta node will preserve exact completed minimax values and reduce continuation nodes/time enough to increase physical finalist-world completion under the 6,000 ms decision cap.

One integrated intervention: current iterative TT PEG plus PVS scout/re-search. EX-248 LMR and EX-249 aspiration are off. Control is EX-182 policy without PEG, run at the matched 6,000 ms cap. Treatment/control use independent seeds and unpaired analysis.

## Registered seeds

- Treatment screen: `20264776`–`20264780` (5 games), `EX-250_treatment_screen_20264776_5games.json`.
- Independent matched-budget control screen: `20264781`–`20264785` (5 games), `EX-250_control_screen_20264781_5games.json`.
- Treatment exploration confirm: `20264786`–`20264795` (10 games), only if treatment screen is not crushed and PVS fidelity gates pass.
- Control exploration confirm: `20264796`–`20264805` (10 games), same condition; combined confirm wall time cap 4 hours.
- Guardrail: `20264806`–`20264810` (5 games) vs `macondo-hasty-cgp`, after implementation and screen; diagnostic only.

All blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration. Arms are independent; all launched or aborted blocks are consumed, including failures without JSON. Unused blocks are not recyclable.

### Amendment 1: treatment screen recovery

The treatment panel command using `20264776`–`20264780` was launched and later interrupted by the owner before any completed-game line or JSON was produced. Under the preregistered no-reuse rule, all five seeds are consumed. Replace only the treatment screen with `20264811`–`20264815`; all other seeds, hypotheses, gates, and analysis remain unchanged. This amendment is recorded before rerunning a panel.

## Correctness and fidelity gates

1. On deterministic fixtures at depth 1–3, PVS and full-window alpha-beta return identical exact values. Include maximizing and minimizing positions, zero-window fail-low/high cases, scout-triggered re-search, TT bound reuse, and deadline abort behavior.
2. PVS scout/re-search counters satisfy `scouts >= re-searches`; no partial PEG world or finalist may alter move selection. Preserve atomic fallback.
3. Release build and focused Rust/Python parity and report-schema tests pass. No test floors change.
4. Treatment screen stops as crushed if mean spread ≤−40 or score rate ≤.15. A five-game screen cannot clear a rung.
5. Run the exploration confirm only if treatment has at least one PEG refinement, at least one PVS scout, at least one physical finalist world completed, and zero PEG fallbacks. Otherwise classify as activation/fidelity-inconclusive and stop EX-250 after the screens.
6. If confirm runs, report treatment/control mean spreads and 95% CIs, score rate, cap-hit, PVS scouts and re-searches, PEG activations/finalists/worlds/fallbacks, node counts, search time, and unpaired treatment-minus-control Welch 95% CI. No positive exploration result alone is a rung clear.
7. Formal promotion remains frozen at EX-182: confirm mean spread ≥+8 and 95% CI lower bound >0.

## Compute and analysis limits

Maximum 8 hours effort for the hypothesis. Each five-game screen is capped at 2 hours; the two-arm 20-game exploration confirm is capped at 4 hours combined. Both arms use 6,000 ms per Mitsake decision. Record actual compute and any reporting caveats. If a cap interrupts a panel, record it incomplete and draw no strength inference.

## Mechanism source

Independent adaptation of principal-variation / null-window alpha-beta search as implemented by official Stockfish: [`src/search.cpp`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp) and [`src/search.h`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.h). No source code or tuning data is copied.
