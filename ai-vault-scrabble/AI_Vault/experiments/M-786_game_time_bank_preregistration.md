# M786 preregistration: game-level time-bank transfer

**Status:** fresh-seed replication preregistered; no M786 seed invoked. **Date:** 2026-11-20.


> **M786 fresh-seed replication.** M785 stopped at its first startup integrity failure before any game began. Both panel children rejected the explicitly enabled cooperative movegen option because a constructor guard accidentally prohibited it, although the M785 protocol required and the policy enables it by default. The failure is an implementation/configuration defect, not evidence about the time-bank hypothesis. This replication preserves the M785 treatment, control, metrics, and gates; only the guard correction and seed block differ. M785's entire reserved block is retired after the one attempted cluster; M786 uses five fresh clusters 20297441-20297445. The corrected guard is unit tested, and exact preflight now explicitly constructs each arm with cooperative movegen enabled.

## Hypothesis

Within a fixed game-level search-time allowance, carrying unused per-decision allowance forward and converting it into a larger trial horizon on later unresolved roots will improve move selection and general playing strength relative to fixed per-decision depth-2 search, without increasing Mitsake's total search time per game. Time can become unused when legal movegen avoids rollouts, the frozen stability rule stops early, or the fixed trial horizon completes below its clock cap; the treatment must use that credit to complete extra trials on later roots that remain unresolved.

The mechanism is cross-decision metareasoning. EX-227's branch-complexity cap saturated at the maximum on nearly all states; EX-277's move-stability stop spent 27.28% less time than flat and therefore failed its compute-match gate. Neither banked early savings for later hard positions. This tests that missing mechanism. It does not retune the EX-277 stability boundary or infer that move stability alone is beneficial.

## Frozen treatment design

- Treatment policy: new opt-in `game_time_bank` clock policy. It runs the EX-277 root stability rounds and stopping rule unchanged, while assigning a per-decision cap and trial horizon from transferred time. The existing `move_stability` policy remains unchanged.
- Per-game allowance in both arms: **72,000 ms** of Mitsake search time, reset once for each new game and never shared across games or seats. A separate transfer credit starts at zero. Control mode `game_time_fixed` enforces the same game allowance without credit transfer, isolating the allocation mechanism.
- Each decision receives a 6,000ms base allowance plus accumulated transfer credit, capped at 12,000ms and remaining game allowance: `cap = min(12,000, 6,000 + credit, remaining_game_allowance)`. Decrement game allowance by measured end-to-end SearchAgent decision time, including native setup, Python/native bridge, and enabled preprocessing. After the call, set `credit = max(0, credit + min(6,000, allowance_before) - elapsed)`; clear credit if the game allowance is exhausted. Thus the first decision can use only the flat 6s, and extra time becomes available only after an earlier decision finishes below its base allowance. No negative balance. At exhaustion, return the best legal move already available and retain the engine's legal depth-1 fallback contract. Root stability rounds remain unchanged; they may terminate before the assigned cap.
- The game-bank treatment converts its assigned cap into a bounded depth-2 trial horizon: `trials = min(128, 4 * max(1, ceil(16 * cap / 6,000)))`. This is 64 trials at the base 6s and scales to 128 at 12s; Rust's existing 4-trial-per-root round unit is preserved. `game_time_fixed` remains fixed at 64 trials and at most 6s per decision. Additional trials occur only when accumulated credit buys the higher cap; the per-game allowance and cap limit are shared by both arms.
- No alternate evaluator, rack model, root set, or rollout utility is added. The treatment-only trial increase is exactly the cap-derived horizon above.
- Both Mitsake arms use one serial search worker and the Macondo v0.13.9 SIMMING helper is frozen to one simulation thread, matching worker count on the same machine. Both use NWL23, depth 2, 12 `equity_score_union` candidates, spread objective, max-score reply, uniform unseen-rack model, legacy transition/utility, exact-endgame threshold 6, score-sacrifice guard, cooperative movegen deadline and the registered 250ms legal-finalization reserve. The EX-277 stability rounds/stopping rule runs in both arms. Control (`game_time_fixed`) uses 64 trials and at most 6,000ms per decision. Treatment (`game_time_bank`) uses the preregistered cap-to-trial formula above, transfers unused base allowance and permits up to 12,000ms on a later call. The sole treatment difference is credit transfer plus the proportional trial horizon it enables. This is a one-worker Macondo configuration; it does not claim superiority to Macondo's wider-thread configuration.
- The treatment's 72-second/game ceiling is set prospectively from 59/5 = 11.8 SearchAgent decisions observed in EX-277's flat arm, rounded to 12 baseline decisions. This is an equal planned allowance, not a guarantee of equal realized work because game lengths differ; actual total wall and process CPU are primary resource outcomes. Per-game overrun is an integrity failure, not silently clipped accounting.

## Tier 1: correctness and feasibility gates

Before any seed reservation:

1. Implement the bank in the per-game `SearchAgent` lifecycle. Confirm each game gets a fresh bank and both seat swaps use the same initial budget.
2. Deterministic unit tests cover accrual/reset, early-stop savings, bank debit, zero/negative prevention, cap-to-trial mapping through 12 seconds, exhaustion, exception/fallback accounting, and identical outcomes under a fixed mocked clock.
3. Assert every treatment decision returns a legal move, including exact-endgame dispatch, no-move/exchange paths, budget exhaustion and cooperative movegen interruption. Neither arm may exceed its end-to-end per-decision cap.
4. Run focused Python/native integration tests and release native build. Do not weaken existing quality gates.
5. A seedless fixed-position pilot verifies nonnegative bank, exact accounting within timer resolution, positive transfer after an early stop or completion of the base trial horizon, increased completed trials on a later unresolved fixture when credit raises its cap, and bounded 12-second calls. Stop if lifecycle, fallback, or timing semantics are ambiguous.

## Competitive screen and decision rules

Only after Tier 1 and preregistered implementation freeze, reserve five fresh paired cluster seeds, run treatment and control on each common seed with seat swaps, serially, against pinned Macondo v0.13.9 SIMMING. Freeze executable/configuration, worker count, source hashes, machine, and collector first. Each seed cluster contains two seat-swapped games per arm (20 total games); alternate arm order by seed. Record wall time and whole-tree CPU separately for each game and arm, search-decision times, time bank trajectory, stability stops, trials completed per decision, legal fallback, overruns and terminal integrity.

Primary strength outcome is paired per-seed mean spread (treatment minus control), with a cluster-aware 95% interval. Advancement to an independently registered confirmation requires the interval's lower bound above zero and point estimate at least +8, no crushed treatment game-level rule under the current approved screen policy, and no correctness/integrity failure. Otherwise stop or classify inconclusive; no threshold edits after collection. A screen never promotes. Any confirm requires new untouched seeds and the existing owner/champion authorization process. The runner enforces a 900-second arm watchdog, 1,900-second cluster bound, and eight-hour collection limit; it stops at the first integrity failure and records uninvoked seeds. Both one-worker arms and Macondo helper CPU are measured separately; helper traces must cover every Macondo decision. No unregistered retries or replacements.

Primary resource outcomes are paired total Mitsake decision wall seconds per game and process CPU seconds per game. Report ratios and cluster intervals. Because the preset 72-second bank and 6-second flat per-decision cap do not guarantee equal realized work when games have different turn counts, strength inference is explicitly conditional on observed total-work ratios; do not call this compute matched if the treatment uses more CPU or wall. The target objective is no higher total Mitsake time with supported noninferior/greater strength, with uncertainty stated.

## Falsification and stop conditions

- The source or treatment configuration differs beyond the single registered mechanism.
- A game instance is reused across games or seat swaps, or budget accounting crosses games.
- Any illegal action, missing legal fallback, negative bank, over-budget accounting, deadline watchdog failure, incomplete game, wrong binary/version, or seed/provenance mismatch.
- The stable-to-unstable fixture does not transfer measurable time or later unstable positions do not receive extra completed trials.
- The treatment is crushed under the preregistered rule or its search-time cost is higher without meeting the strength gate.

No confirm seed block is reserved. The screen block 20297441-20297445 is reserved and remains uninvoked. No champion/default change is authorized.

## Related prior evidence and sources

- Local prior art: EX-227 branch-complexity clock; EX-277 move-instability clock; M782 fixed 8/16-budget screen. See `M-784_integration_gap_rerank.md` and the cited dispositions. Do not repeat their treatments unchanged.
- Transfer mechanism: chess game-clock time management as surveyed in `M-308_chess_move_instability_clock_survey.md`; Winands et al., [Time Management for Monte-Carlo Tree Search](https://dke.maastrichtuniversity.nl/m.winands/documents/time_management_for_monte_carlo_tree_search.pdf), treats time as an allocation decision over expected remaining moves. This experiment instead carries savings across decisions and converts available milliseconds into a bounded trial horizon. Macondo v0.13.9 [`montecarlo/stopping_condition.go`](https://github.com/domino14/macondo/blob/v0.13.9/montecarlo/stopping_condition.go) supplies per-position statistical stopping, not this game-level transfer. Macondo is GPL-3.0; use behavioral reimplementation only and copy no code.

## Preregistration amendment 01 (before any official seed or competitive data)

Code inspection after the first opt-in implementation showed that changing only `cap_ms` cannot let the treatment use more simulation evidence: the frozen EX-277 loop derives its round count from `trials`, which was fixed at 64. That implementation could bank time but could not spend it on an unstable position. To keep the proposed causal mechanism testable, amendment 01 adds the deterministic, cap-derived treatment trial horizon above, with a 128-trial / 12-second ceiling. The control remains 64 trials per decision. This is a mechanism correction made before any M786 seed reservation or strength evaluation; it is not a response to comparative outcomes. Tier 1 must demonstrate increased completed trials on a fixed unstable fixture before seed reservation. All strength/resource criteria and seed policy remain unchanged.

## Preregistration amendment 02 (before any official seed or competitive data)

The first seedless Rust fixture completed all 64 trials in about 261ms but did **not** trigger `move_stability_early_stop`. A second distinct opening-rack fixture received the resulting credit and completed 512 trials over four legal roots (128 per root), versus the 256-trial 64-per-root horizon; it also did not stability-stop. This shows that credit can arise from finishing the frozen trial horizon below its assigned cap, not only from a statistical early stop. Amendment 02 therefore names both preregistered sources of unused base allowance in the primary hypothesis and pilot gate. The mechanism stays cross-decision transfer into later unresolved roots, and no strength outcomes, official seeds, or promotion criteria have been inspected or changed.

## Preregistration amendment 03 (before any official seed or competitive data)

The first NWL23 legality/timing diagnostic recorded a 14.4ms end-to-end overrun in one fixed-control call. A temporary proposal to increase the reserve to 500ms was superseded before freeze: code inspection found `_choose_impl` recalculated the remaining deadline without reapplying the registered 250ms reserve, defeating it on the native path. It also found the bank path's remaining-cap recomputation used the base 6,000ms cap and clipped transferred caps. Both paths now preserve the reserve and use the assigned cap; retain the original 250ms reserve in both arms. The reproducible pilot now demonstrates the transferred cap on the NWL23 root pair with no overrun. Any further per-decision or game-level overrun still fails integrity. This is a code-path correction made before seed reservation; no strength data or seed outcomes were collected.

## Preregistration amendment 04 (before any official seed or competitive data)

The NWL23 root pair showed that the first call's nearly six seconds of credit came from a legal no-play/exchange fallback that required zero simulations, not an early stability stop or a completed 64-trial horizon. Amendment 04 explicitly includes cheap legal fallback/no-search decisions as a valid source of unused base allowance. On a second legal root, the treatment received the credit and completed more samples. The game-level allocation hypothesis is unchanged; the pilot fixtures are independent fixed roots used only to isolate the transfer mechanism, not a natural game trajectory or strength evidence.

## Preregistration amendment 05 (before any official seed or competitive data)

M782's competitive court used 16 Macondo simulation threads, while M786's frozen search is serial. To satisfy the owner mission's same-worker-count condition, both Mitsake arms and the pinned Macondo SIMMING helper will use one worker/thread. This one-worker benchmark is explicitly scoped and must not be described as beating Macondo's wider-thread configuration. Hardware, helper/executable, lexicon, simulation policy, and thread count are frozen in the source manifest.

## Reproduction (after implementation freeze)

Reproduction and collection (from `mitsake/`): `& .\.venv\Scripts\python.exe .\scripts\m786_run_all.py --execute`. The collector verifies `M-786_source_freeze.json`, validates the reservation, runs an exact-command zero-game preflight, then executes the five clusters in ascending seed order. Arm commands, environment digests, source/assets hashes, helper process traces, panel JSON, turn JSONL, and integrity-only progress are stored under `ai-vault-scrabble/AI_Vault/experiments/M-786_*`. Do not aggregate until collection ends or the frozen stop rule fires; aggregate at most once.

## Preregistered one-shot analysis procedure

`mitsake/scripts/m786_aggregate.py` is frozen with the collector before panel preflight. It requires all five seeds to have an integrity-passed cluster record and both arms to contain the two seat-swapped completed games. The primary strength statistic is each seed's mean spread in each arm, then the five paired bank-minus-fixed cluster differences; report the two-sided Student-t 95% interval over those five independent seed clusters. Also report the treatment's ten-game absolute mean spread and flag crushed at mean spread less than or equal to -40, consistent with the established NWL23 screen stop rule. Resource outcomes are paired per-seed bank/fixed ratios of summed Mitsake game decision-wall seconds and whole Mitsake process CPU seconds, each with two-sided cluster-t intervals. This is exploratory screening evidence; even if the +8 and positive-lower-bound strength rule passes, M786 cannot establish the owner mission's efficiency criterion or promote. Any confirmation requires new seeds and a separately frozen efficiency criterion, analysis, and owner/champion process. Aggregate once, only after full collection or the registered integrity stop; on an integrity stop do not run this complete-panel analyzer.

Aggregate command, only after a complete five-cluster integrity-passed collection: `& .\.venv\Scripts\python.exe .\scripts\m786_aggregate.py --execute`. The output is `M-786_aggregate.json`; do not rerun or alter it.
