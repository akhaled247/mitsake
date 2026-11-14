# M525 preregistration: equal-3s Mitsake deadline feasibility

**Date:** 2026-11-13. **Class:** warmed fixed-state runtime feasibility; no strength or promotion inference.

## Hypothesis

M524's 1.2s EX-182 search had one deadline overrun in 236 decisions with a 300ms reserve. M470's 300ms reserve passed a separate 64-decision warmed cohort, but that did not cover M524's panel states. Before attempting an equal-3s game comparison, test whether a 750ms reserve keeps Mitsake below a 3,000ms total decision deadline on fresh opening/midgame trajectories.

## Frozen procedure

- Four fresh deterministic Greedy-vs-Greedy local trajectories, seeds **5071600-5071603**, eight search-seat public views per trajectory (32 states).
- Warm the Rust native bridge and NWL23 trie once before timed calls; report warmup separately.
- Paired control reserve 0ms vs treatment reserve 750ms; both use identical EX-182 search settings except total deadline=3,000ms, rollout cap=3,000ms, and reserve. Use 12 candidates, 8 trials, `equity_score_union`, max-score replies, legacy transition/utility, uniform racks/allocation, exact threshold 6, root order 0, and preserve completed exact actions.
- Two repetitions per state/arm (64 decisions per arm), identical SearchAgent RNG seed within each pair, alternating arm order.
- Record elapsed choice time, native search/cap timing, completed trials, cap hits, exact solves, overruns, selected move, and trajectory/seed provenance.
- Maximum wall time 900s. No Macondo games or external benchmark seeds.

## Feasibility gate

Pass only if all four trajectories and 32 states are present, at least four control decisions exceed 3,000ms (stress exposure), treatment has zero overruns, and treatment maximum is <=3,000ms. Any exception or missing state invalidates the gate. If controls produce fewer than four overruns, classify as insufficient stress exposure. Do not tune reserve on these states.

A pass authorizes only a separately preregistered equal-3s Macondo feasibility/game screen with fresh external seeds and helper safety monitoring. It does not establish that the engines have equal effective compute or that Mitsake is stronger. A failure requires investigating native search interruption/overhead before game collection. Keep official EX-182 settings, champion, and production defaults unchanged.
