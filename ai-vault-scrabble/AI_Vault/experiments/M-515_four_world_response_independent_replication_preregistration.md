# M515 preregistration: independent replication of fixed-four-world response selection

**Date:** 2026-11-13. **Class:** one final independent exploration replication; not an official ladder/promotion panel.

## Rationale and hypothesis

M513's five-pair screen favored `counter_search_expected4` with paired mean +88.4 and CI crossing zero. M514 used 20 fresh pairs: paired mean +42.5, 95% CI [-18.7,+103.7], with 12/20 positive pairs. The preregistered confirmation criterion was not met. Both cohorts point in the same direction, but neither independently establishes a benefit.

M515 is a single fresh, fixed-size replication of the same locked candidate. H515 predicts a positive paired treatment-minus-control spread; no code, parameter, opponent, compute, or analysis change is made. M515 is evaluated independently and will not be pooled with M513/M514. If its paired CI lower endpoint does not exceed zero, stop repeating this configuration and redirect research toward selective compute allocation.

## Frozen comparison

Use the identical frozen M514 protocol:

- Control: EX-182 Rust settings with `--search-depth2-inner-eval score`.
- Treatment: the already implemented opt-in `--search-depth2-inner-eval counter_search_expected4`.
- Both: NWL23; depth 2; eight trials; 12 root candidates; `equity_score_union`; max-score reply; legacy transition/utility; uniform rack model/allocation; spread objective; exact endgame threshold 6; 1,200ms rollout-depth cap and total decision deadline, 300ms reserve; warmed native search; keep last completed legal exact action; root order 0.
- Opponent: Macondo v0.13.9 `SIMMING_BOT`, explicit NWL23, one simulation thread, 3,000ms context; same pinned executable/data/helper, deterministic M515 helper seed stream.
- Twenty paired fresh seeds **20269613-20269632**, one game per arm and seed, identical search seat assignment within each pair. Forty games total. No retries, replacement, or pooling.
- 14,400-second combined wall cap. Any integrity failure invalidates paired inference and retires all seeds.

## Frozen analysis rule

Primary: paired treatment-minus-control spread, mean and two-sided paired t 95% CI (df=19), with sign counts. Report arm summaries, seat, timing, deadline, truncation, and depth-2 trial diagnostics.

M515 replicates the same criterion as M514: confirmation requires all games valid, positive paired mean, and paired CI lower endpoint above zero. Otherwise it is not confirmed or invalid, with no further replication of this unchanged package. Do not modify thresholds after outcomes. No pooling, significance shopping, or strength claim against other opponents.

Even a positive M515 replication is discovery evidence only. It cannot clear an official Macondo rung, meet the EX-182 promotion court, or authorize default/champion changes. Any adoption evaluation needs a locked candidate and separately registered fresh official-court seeds.

## Reproduction and freeze

Use the frozen M515 supervisor/analyzer and M514 source/binary configuration. Freeze code, helper/data, analysis, preregistration, and fresh seed ledger before collection. Run `mitsake/scripts/m515_four_world_response_independent_replication.py` with 20 games per arm and a 14,400-second combined cap. Refuse overwrite and retain both turn traces and logs.
