# EX-256 preregistration — implicit minimax heuristic backup

**Status:** preregistered after M-271 and fresh seed registration, before implementation.  
**Survey:** [M-271](M-271_implicit_minimax_backup_survey.md).  
**Policy:** owner-approved post-EX-239 exploration lane; official rung promotion remains frozen to EX-182.

## Hypothesis

EX-255's root sample mean had no second value channel to help distinguish moves that permit tactically strong opponent replies. The implicit-minimax backup will preserve the legacy sampled mean while mixing in a separate, shallow, opponent-response heuristic. It should reduce damaging reply exposure without allowing one heuristic reply to replace the sampled estimate.

## Primary intervention

Add opt-in `search_depth2_objective=imm_backup` in Rust. Preserve the legacy depth-2 scenario generation and return for the stochastic channel. In a separate heuristic channel, for each sampled opponent rack and each root candidate:

1. Evaluate the existing maximum-score legal opponent reply.
2. Evaluate the opponent's maximum static-equity legal reply.
3. For each distinct reply, apply it and evaluate the root player's best static-equity continuation using the same physical tile world.
4. Convert each line to root-player point spread and take the lower value as the opponent-node minimax backup.
5. Average these backups over sampled rack worlds (chance node); do not minimize across hidden racks.

Select the root candidate using `0.75 * legacy_sample_mean + 0.25 * heuristic_backup_mean`. The fixed alpha is 0.25, frozen before implementation and panels. Record both channels, the mixed value, evaluated-reply coverage, fallback, and cap status. If a heuristic response/continuation cannot be completed before the cap, exclude that incomplete world from the heuristic mean; require at least 16 completed heuristic worlds for each of two candidates, otherwise fall back to legacy mean selection for the decision.

This is one integrated implicit-minimax backup intervention. Do not enable DESPOT, bound guidance, CVaR, win-probability ranking, a reply-model change, a rack-belief change, endgame changes, or a clock allocator.

## Frozen exploration court

Rust, NWL23, `macondo-simming`, depth 2, 6,000 ms/decision, 12 candidates, 64 trials, `equity_score_union`, uniform opponent racks, max-score rollout reply, legacy rollout utility, exact-endgame threshold 6, flat clock, and score-sacrifice guard enabled. Treatment uses `imm_backup`; control uses `spread`. The hasty-cgp guardrail uses the treatment court.

## Correctness and fidelity gates

1. Pre-change suite recorded from EX-255: 471 passed, 1 skipped. Preserve the project quality floor; run full pytest after implementation. Do not run pytest concurrently with any Macondo panel.
2. Add tiny exhaustive fixtures verifying the heuristic reply set is legal, physical tiles are conserved, chance values average across worlds rather than minimize across racks, the opponent backup selects the lower root-player value, and alpha mixing matches the registered formula.
3. Test interruption between reply and continuation evaluations, duplicate max-score/equity replies, no legal reply, and the two-candidate/16-world fallback.
4. Build Rust release, pass Rust release tests, and pass the full pytest gate before panels. The screen is eligible to advance only if the heuristic channel is active on at least 90% of treatment decisions with valid ordered stochastic/heuristic/mixed values and meets two-candidate coverage. A 5-game screen cannot clear rung 13.

## Seeds and continuation gates

Registered in `docs/plan/benchmark-seeds.md` before this preregistration and implementation:

- Treatment screen: `20265011–20265015`, 5 games.
- Matched spread-control screen: `20265016–20265020`, 5 games.
- Conditional treatment exploration confirm: `20265021–20265030`, 10 games.
- Conditional control exploration confirm: `20265031–20265040`, 10 games.
- Hasty-cgp guardrail: `20265041–20265045`, 5 games, diagnostic only.

Run screens serially, each within two hours. Proceed to confirms only if treatment mean is greater than −40, score rate exceeds .15, and the heuristic activation/coverage gate passes. The two confirms share a four-hour wall cap. A timeout consumes the launched block. No seed reuse. Exploration panels cannot clear rung 13; formal promotion requires a fresh EX-182 court confirm with mean spread at least +8 and 95% CI lower bound above zero.

## Analysis

Report mean spread + 95% CI, score rate, cap hits, legacy/heuristic coverage, fallback count, per-channel means and their gaps, treatment-control difference with approximate Welch CI, replay timelines for every game, and 3–5 loss patterns. Include live/replay divergence caveats, exact CLI, JSON paths, traces, HEAD/dirty state, build and test results. Keep exploration evidence separate from the official EX-182 rung state.
