# M784 integration-gap rerank

**Status:** source/archive audit complete; no code or seeds used. Active follow-up: M785 game-level time-bank allocation. **Date:** 2026-11-20.

## Authority and scope

The 2026-11-19 owner directive in `docs/plan/mitsake-integration-efficiency-mission.md` controls this phase. It supersedes the earlier open-ended/QD/family-rotation plan. The target remains a supported competitive advantage over pinned Macondo v0.13.9 SIMMING with lower total game thinking time, without altering the champion or formal promotion court before its gate passes.

The proposed M783 RangeFinder predictive-only route was closed before preregistration. This audit extends the rerank by checking adjacent archived experiments and current source, so previously explored mechanisms are not reintroduced as “new” integrations.

## Candidate slate

| Candidate | Evidence and mechanism status | Decision |
|---|---|---|
| Re-run rack inference / RangeFinder | M539-M553 already tested predictive lift, inference budget sensitivity, stability, and tactical value. M739 failed its held-out action-choice score gate; later posterior screens also missed compute matching (EX-267, EX-279). | Do not repeat a predictive-only or same-likelihood panel. A future proposal needs a new decision-value mechanism and whole-decision cost solution. |
| Improve terminal rollout semantics / use complete-game rollout | EX-225 legal-state transition was ambiguous and did not clear Macondo; EX-240 terminal-spread rollouts were also ambiguous and cost about 499.5 seconds of Mitsake search over ten treatment games. | Do not repeat terminal settlement or full-game horizon unchanged. Correctness is useful, but it is not a demonstrated strength route. |
| Bingo-stratified rack sampling / variance control | EX-226 was crushed; EX-234 was ambiguous and mostly fell back under the clock; EX-270 was crushed and severely missed deadlines; EX-271's control variate increased observed variance 3.2%. | Close these forms unchanged. |
| Wider-root/adaptive arm allocation | EX-214 Stop99 wide-root was negative under clock stress; EX-272 WU-UCT was harmful after correction; EX-273 top-two Thompson failed the compute-match gate. EX-275 empirical W/D/L was ambiguous and its confirm used 12.85% more compute; M780 likewise did not support W/D/L ranking. | Do not repeat these allocators or objectives unchanged. |
| Search-state/runtime integration | EX-245 board-context caching failed its strength/fidelity gate; EX-238 independent four-worker rollouts were ambiguous despite completing the work; M752's worker override is the one validated throughput gain, but M776's strength gate failed and M782 did not select a trial budget. | Preserve opt-in M752; no basis to promote it or repeat a worker-count/budget sweep. |
| Per-decision adaptive clock | EX-227 branch-complexity cap saturated at its upper bound and was crushed. EX-277 move-stability early stopping used 27.28% less compute than flat and did not match compute. | The single-decision policies do not yet test transferring saved computation to a later difficult decision. |
| **Game-level time-bank transfer (M785)** | Directly tests the owner directive's adaptive-thinking requirement. Carry unused budget from a decision that meets the registered move-stability stop into later unstable decisions. EX-227/277 are informative components but did not conserve or transfer a fixed game-level budget. | **Select for preregistration and an opt-in feasibility implementation.** Primary mechanism: cross-decision budget transfer; stability criterion stays frozen. |

## Hypothesis and falsification

At a fixed per-game Mitsake search-time ceiling, a bank that moves unused time from already-separated root decisions to later unstable root decisions will produce better root decisions and at least non-inferior general play versus flat per-decision search. The proposed cause is reduced waste on obvious choices and more evidence on ambiguous choices, not additional total compute.

The hypothesis is falsified if (a) legal anytime behavior or the fixed game budget cannot be maintained, (b) banked and flat policies allocate essentially identical search work, (c) high-uncertainty positions do not receive additional completed trials, or (d) the fresh compute-accounted screen shows harm / fails the preregistered advancement criteria. A successful timing/mechanism gate is not a strength result.

## Next step

Before implementation, freeze the algorithm, lifecycle/reset contract, source version, correctness and budget-accounting tests, a seedless runtime pilot, and competitive decision criteria in `M-785_game_time_bank_preregistration.md`. Do not reserve or consume seeds until the opt-in implementation passes focused checks and its budget accountant has deterministic tests. Champion/defaults remain unchanged.
