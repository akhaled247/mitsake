# M732 preregistration: fresh profile-conditioned reply-policy panel

**Date:** 2026-11-17. **Primary family:** Opponent action or reply policy (family streak 1 after M731 Search). **Class:** independent exploratory competitive evaluation; not champion confirmation.

## Question and hypothesis

Does sampling the frozen M704 profile-conditioned depth-2 opponent reply distribution improve Mitsake's paired score spread against the matching Macondo profile relative to deterministic max-score replies, with identical root support, requested native trials, decision cap, panel setup, and seed schedule?

M729 is formally incomplete and supplies no strength evidence. Its treatment map and all target data are excluded from M732. The map is the already frozen M704 development selection (HASTY T2/T2; SIMMING T6/T6); M704 confirmation labels/outcomes and M729 visible or archived game lines are not used to select or alter this test. M732's hypothesis is the M729 preregistered mechanism tested on an independent fresh cohort and a newly frozen current implementation snapshot. The M704 map artifact must still match SHA-256 `044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177`.

## Treatment arms and fixed conditions

For each profile, run these four arms:

1. `max-score`: deterministic max-score reply control.
2. `shared-t4`: `equity_softmax_stream`, T4.
3. `hasty-t2`: `equity_softmax_hasty_stream`, frozen HASTY T2/T2 map.
4. `simming-t6`: `equity_softmax_simming_stream`, frozen SIMMING T6/T6 map.

Use the M729/M728 panel conditions without policy changes: NWL23, Macondo v0.13.9 with pinned CGP helper, Rust search, `equity_score_union`, 12 candidates, eight depth-2 trials, legacy rollout utility, and 6,000ms per-decision rollout cap. Preserve all remaining EX043 options, seat alternation, root policy, Macondo/helper settings, and original thresholds. Permitted changes are only the new experiment identity/paths, fresh seeds, a no-live-manifest-read sequential runner, append-only status logging, unbuffered child output, bounded resource reporting, and failure diagnostics. Source audit must establish current code paths implement the same four declared reply choices and that the M704 map artifact is unchanged. If any policy, panel, or analysis discrepancy is found, stop before reservation and amend this preregistration before data.

The repository's benchmark-opponent summary names v0.13.8, while M704/M729 freezes pin the available v0.13.9 binary. M732 follows the experiment-specific v0.13.9 pin and records that version explicitly; it does not alter the general ladder definition.

## Seeds and cohort

Proposed fresh, disjoint target ranges are HASTY **20296878-20296907** and SIMMING **20296908-20296937**, 30 seeds per profile, each seed used in all four arms. The previous M729 ranges 20296818-20296847 and 20296848-20296877 are retired and prohibited. Repository-wide seed collision audit found no use of the proposed M732 ranges; the benchmark-seeds ledger has no M729/M732 entry yet, so append the M729 retirement and M732 reservation there before any seed invocation. These M732 ranges remain unreserved pending all preregistered gates and a source/runtime freeze.

Alternate Mitsake seat by game index identically across arms, as in M729. No replacement seeds. If any launched profile block is incomplete or any integrity gate fails, stop, retire every M732 target seed, and do not run paired strength analysis.

## Tiered gates

**Tier 1:** repeat focused reply-policy/profile-map tests, Rust streaming-softmax tests, exact arm CLI validation, supervisor state/hash tests, deterministic legal-move checks, and fake-child supervisor error-path checks. Require child exit code and bounded output-tail preservation for success, nonzero empty-output failure, timeout, and stale-worker reconciliation. No target seed or outcome data.

**Tier 2:** use a fresh seed-free 20-root by four-arm runtime fixture; require 80/80 legal actions, zero 6,000ms overruns, and treatment median full-trial throughput at least 0.80 of max-score. Report complete trials, cap hits, latency, and supervisor state. Any failure stops M732 before target seed reservation. The fixture is feasibility-only and cannot enter the strength analysis.

**Freeze and reservation:** freeze all code, loaded native extension, Macondo/runtime/helper, lexicon, M704 map, runner, and analysis inputs; verify exact hashes and current-source behavior. The collection process must not poll or read a live replace-on-write manifest. Preferred design: sequentially run each arm synchronously, append status events to an append-only journal, write immutable per-arm state/log artifacts, and create the final manifest only after all children have exited. Validate the runner with fake commands and injected failures. Reserve target seeds only after Tier1/Tier2 and source/runtime freeze pass. No observer may inspect live panel logs or status files for game outcomes during target collection.

**Tier 3:** collect four arms by two profiles by 30 games in one one-shot run under the unchanged 7,200-second total wall cap. Every child is supervised and terminally recorded. Require at least 29 complete paired seeds per profile, zero legality/replay failures, zero helper failures, no treatment-specific missing games, pinned profile/lexicon identity, matching seed/seat schedules, and no decision-cap violation. Any failed launched profile block ends collection; no replacement.

## Primary metric and advancement rule

Use the M729 frozen analysis procedure and its final analysis amendments, particularly the 20,000 paired within-profile seed bootstrap replicates using PCG64 seed `72820261117`, equal HASTY/SIMMING profile weight, and per-arm full-trial/fallback/cap-hit/latency reporting. The primary treatment contrast is frozen profile-conditioned arms versus max-score; `shared-t4` remains diagnostic-only for advancement labels. Report each treatment's profile effects, equal-profile aggregate, all resource metrics, and worker states.

An advancement signal requires full collection integrity, at least 29/30 complete paired seeds/profile, aggregate mean at least +8 spread points, aggregate 95% lower endpoint above zero, neither profile interval wholly below zero, zero decisions over 6,000ms, and treatment median full-trial throughput at least 0.80 of max-score. This is exploratory evidence only; official champion promotion still requires the independent EX-182 court. Evidence against requires an integrity-passing adequately powered aggregate 95% upper endpoint at or below zero, with resource gates passed. Other results are inconclusive or infeasible as specified by the applicable gate.

## Falsification and stop rules

An integrity-passing, adequately powered result with the aggregate upper endpoint at or below zero falsifies the tested profile-conditioned reply package for this target. A source/runtime discrepancy, invalid panel, insufficient cohort, overrun, or collection failure is infrastructure/feasibility evidence and does not falsify playing strength. Do not refit maps, change sample size, modify thresholds, pool M729/M704 outcomes, reuse retired seeds, inspect the M732 cohort repeatedly, or alter production defaults, champion, ladder rung, or EX-182 status.

The four arm definitions and statistical gates are retained from M729. M732 is a new experiment with a fresh source snapshot and cohort because M729 did not finish. No external code is copied. Historical M729 outputs remain archived but are barred from M732 analysis, tuning, and selection.

## Reproduction record

Before reservation, record the source/runtime freeze, Tier1/Tier2 results, seed collision audit, runner fake-command fault tests, exact one-shot command, and child commands. Do not invoke any proposed target seed until preregistration, freeze, and reservation artifacts cross-reference one another.
