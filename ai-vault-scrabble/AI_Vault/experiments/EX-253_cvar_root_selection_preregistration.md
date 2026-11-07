# EX-253 preregistration - lower-quartile CVaR root selection

**Status:** closed after preregistered panels; ambiguous exploration confirm, no promotion.  
**Survey:** [M-268 lower-tail rollout selection](M-268_cvar_root_selection_survey.md).  
**Policy:** owner-approved post-EX-239 exploration lane; formal promotion remains on EX-182.

## Hypothesis

The 6,000 ms depth-2 search produces many hidden-rack trial values, but selecting by their mean can hide candidates with a recurring severe reply loss in a minority of sampled worlds. Choosing by the empirical lower-quartile CVaR of complete trial values will favor candidate moves with stronger adverse-world performance, reduce high-loss Scrabble positions such as opponent bingo openings, and improve mean game spread against `macondo-simming`.

## Single primary intervention

For each root candidate, retain the completed depth-2 trial values already used to form the current mean. Candidates with at least 16 complete values are CVaR-eligible. Sort eligible values ascending and compute the exact empirical lower-tail CVaR at alpha `.25`, including fractional boundary weight as needed. Select the eligible candidate with highest CVaR. If fewer than two candidates are eligible in a decision, retain the current spread-mean selection for that decision. Exclude cap-fallback/incomplete trials from the CVaR samples. Keep the existing score-sacrifice guard.

No rack model, reply evaluator, search depth, movegen, transition, rollout utility, or probability calibration changes. The treatment objective is identified as `cvar25`; control remains `spread`.

## Correctness and implementation gates

1. Before code changes, run the required full pytest gate from `mitsake/` with the project venv.
2. Add Rust unit tests for empirical lower-tail CVaR: sorted and unsorted inputs, exact 25% boundary, fractional tail mass, equal values, and invalid/insufficient sample handling.
3. Track complete samples per candidate, number of CVaR-eligible candidates, number of CVaR-active decisions, and mean-fallback decisions. Verify fallback samples never enter the empirical tail.
4. Keep the score-sacrifice guard and EX-182 behavior unchanged. Rebuild Rust with the project venv and rerun Rust release tests plus the full pytest gate before panels.

## Frozen exploration court

Treatment and independent control: Rust, NWL23, `macondo-simming`, depth 2, 6,000 ms per decision, 12 candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, max-score reply, legacy utility and transition, spread-valued trials, exact endgame threshold 6, flat clock policy, and score-sacrifice guard enabled. Treatment uses the one `cvar25` root-selection intervention; control uses existing spread-mean root selection. All other optional flags are off. Guardrail uses the same treatment against `macondo-hasty-cgp` and is diagnostic only.

## Registered seeds and run gates

Registered in `docs/plan/benchmark-seeds.md` before this preregistration and implementation:

- Treatment screen: `20264901-20264905`, 5 games.
- Matched-budget control screen: `20264906-20264910`, 5 games.
- Conditional treatment exploration confirm: `20264911-20264920`, 10 games.
- Conditional control exploration confirm: `20264921-20264930`, 10 games.
- Hasty guardrail: `20264931-20264935`, 5 games, diagnostic only.

Run screens serially; each screen has a two-hour wall cap. Run the two registered 10-game exploration confirms only if the treatment is not crushed (mean spread greater than `-40` and score rate greater than `.15`) and at least half of treatment decisions activate CVaR with two or more eligible candidates. The combined exploration confirm has a four-hour wall cap. A timeout consumes the entire launched block, including seeds without completed games or JSON. No seeds may be reused.

The 5-game screens and 10+10-game exploration confirms are discovery evidence only. They cannot clear rung 13. Formal promotion still requires a separately preregistered fresh-seed EX-182 confirm with mean spread at least `+8` and 95% CI lower bound above `0`.

## Final disposition

Treatment confirm: mean spread `-29.9` (95% CI `-61.7..+1.9`), score rate `.40`, CVaR active on 115/119 decisions. Matched control confirm: `-30.5` (95% CI `-78.0..+17.0`), score rate `.40`; treatment-minus-control is `+0.6` (approximate 95% Welch CI `-61..+62`). The exploration confirm is ambiguous and does not clear rung 13. The treatment screen passed continuation gates; the hasty diagnostic guardrail was crushed at `-40.0` (95% CI `-82.6..+2.6`), score rate `.20`. See [`EX-253_cvar_root_selection_results.md`](EX-253_cvar_root_selection_results.md) and [session144](../session_checkpoints/2026-11-02-session144-ex253-cvar-ambiguous-ex254-routing.md).

## Analysis and reporting

For treatment and control, report mean spread and 95% CI, score rate, wall time, cap-hit fraction, full/fallback trials, per-decision CVaR activation, eligible candidate counts, sample-count distribution, and mean-fallback decisions. Replay completed panel games using mirrored kwargs and provide 3-5 replay-supported loss patterns with explicit nondeterminism caveats. Compare treatment and control at the same 6,000 ms exploration compute budget; also state the EX-182 compute budget and make no formal promotion claim from high-budget results.

Record exact CLI, JSON artifacts, seed blocks, git HEAD/worktree status, verification results, and known limitations. No pytest may run concurrently with a Macondo strength panel.
