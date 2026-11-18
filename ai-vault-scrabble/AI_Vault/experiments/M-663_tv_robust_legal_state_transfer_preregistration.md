# M663 preregistration: TV-robust opponent-policy choice on fresh legal states

**Date:** 2026-11-15. **Primary family:** Opponent action/reply policy. **Secondary:** Evaluation/utility. **Family sequence:** M662 substantive family streak 1; M663 continues this mechanism family to streak 2. Following disposition, the next substantive hypothesis must use a different primary family and be selected from a three-family slate. **Class:** local legal-state decision-value transfer diagnostic; no competitive strength claim.

## Hypothesis

On legal Scrabble midgame roots, selecting among the frozen E4+S8 candidate set by a fixed-prior TV-robust estimate (`delta=0.10`) will improve held-out robust decision value over selecting by nominal expected value under the same fixed opponent-policy model set. This tests whether M662's bounded-uncertainty mechanism produces useful, generalizing decisions after integrating actual board/rack-dependent reply values.

This is not a game-strength test. The opponent-policy models are deterministic max-score, deterministic max-static-equity, and stochastic softmax(static-equity/4). Their equal prior is a diagnostic convention, not an empirically calibrated Macondo mixture. The root payoff is a frozen one-reply approximation: root score + leave value of the unrefilled own rack - policy-expected opponent reply score. No rack refill, game outcome, training label, or external Macondo data enters the evaluation.

## Cohort and randomization

- Generate one local NWL23 self-play state per seed for seeds `66310001-66310032`; choose actions uniformly among the top eight by static equity using `Random(seed ^ 0x663A11)`.
- Select the first state at/after ply 8 with bag count >=10, own rack size 7, and >=40 legal plays. Preserve public board/rack/unseen information only. Require >=24 states from distinct games before scoring; otherwise retire the whole block and classify feasibility failure.
- For each state, candidate actions are the unique union of top 4 static-equity and top 8 immediate-score legal moves, capped at 12 and ordered by static equity with stable tie breaks.
- Draw 3 training and 6 held-out opponent racks per state from the public unseen multiset, without replacement within a rack. For state seed `s`, define `i=s-66310001` (zero-based ordinal in the reserved block) and use independent RNG seeds `66320001 ^ (s << 8) ^ i` for training and `66330001 ^ (s << 8) ^ i` for held-out. Reuse each rack world across all root candidates and all policy models. Do not inspect held-out rows before the frozen decision choices are serialized.
- No external Macondo seeds are consumed. Local state/world roots and bootstrap seed `66350001` are reserved in the seed ledger before collection.

## Treatment and baseline

For each legal root candidate and each sampled opponent rack, generate the complete legal reply set on the post-root board. Score reply policies as follows:

1. `max_score`: score of the legal reply with maximum immediate points, stable tie break.
2. `max_equity`: score of the legal reply maximizing static equity on the post-root board and sampled opponent rack, stable tie break.
3. `softmax_equity_t4`: expected immediate reply score under normalized `exp((equity-max_equity)/4)` over every legal reply.

The root payoff is `root_move.score + leave_value(current own remainder) - expected_reply_score`. If there is no legal reply, reply score is zero. Average each action/model payoff over the 3 training worlds. Control chooses the action with maximum equal-prior expected payoff. Treatment chooses the action with maximum lower expected payoff over the equal-prior TV ball of radius 0.10. Freeze all computation before the held-out rack worlds are scored.

## Primary outcome and gates

On the 6 held-out rack worlds, recompute each candidate's mean payoff under each of the three reply models. The **primary paired outcome** is, per game, the TV-robust value of the treatment-selected action minus the TV-robust value of the control-selected action, both evaluated on the same held-out payoff matrix with `delta=0.10`. Aggregate equally by game and compute a 20,000-resample game-cluster bootstrap 95% percentile CI using seed `66350001`; use nearest-rank endpoints `ceil(0.025*B)-1` and `ceil(0.975*B)-1` in the sorted replicate vector.

Proceed to a separately preregistered strength test only if all gates pass:

- At least 24 distinct games have complete training and held-out matrices; exact legal-move generation succeeds for every scored reply state; all selected roots are in the frozen legal candidate set.
- Treatment-control primary mean is >=+1.0 point and the game-bootstrap 95% lower endpoint is >0.
- Robust and nominal choices differ on at least 10% of eligible roots (the mechanism is active).
- On the held-out nominal equal-prior objective, treatment mean loss is >-2.0 points; this is a non-crushing guardrail, not a superiority claim.
- Total scoring/analyzing wall time <=1,800 seconds, checked against a monotonic deadline between root/world evaluations. Public state collection has a separate 600-second cap. No retry, replacement, seed filtering, or threshold changes.

If a gate fails, do not gather a competitive panel for this candidate. Report intervals and costs; no SearchAgent/default/champion/EX-182 change.

## Falsification and limits

The useful-transfer hypothesis is falsified for this frozen local regime if the primary CI upper endpoint is <=0, or the mechanism-change floor fails. Results are inconclusive if the interval crosses zero or cohort/compute feasibility fails. A positive pass is only a local decision-value signal under the stated one-reply proxy and model portfolio. It cannot establish that the prior/radius matches Macondo, that the replies are calibrated, or that general game strength improves.

## Correctness and reproduction

Before any collection, freeze the collector/evaluator/analyzer and tests. Unit-fixture game seeds `66390101-66390103` are reserved for legality, reply-policy finiteness, sampling, and bootstrap determinism checks; they are separate from the 32 state-generation seeds and are not analyzed as study states. Validate tile conservation, candidate legality/uniqueness, public-state serialization parity, stable tie-breaking, no hidden rack leakage into root selection, independent world streams, and no held-out access before the decision file is hashed. Use the Rust legal-move enumerator for root sets and opponent replies. Record per-game inputs and outputs with hashes. No labels or outcomes are loaded.

## Selection rationale and provenance

M662 passed the exact TV optimizer gate but had no Scrabble data; M649's reply screen was inconclusive. This is the smallest next test that adds legal boards, actual rack-dependent complete reply sets, and a disjoint held-out world check while keeping model support and the risk radius frozen. No code or data is copied from external engines. The robust ambiguity-set motivation is Iyengar, [Robust Dynamic Programming](https://pubsonline.informs.org/doi/pdf/10.1287/moor.1040.0129) (2005), transferred only as finite one-step bounded-distribution optimization.
