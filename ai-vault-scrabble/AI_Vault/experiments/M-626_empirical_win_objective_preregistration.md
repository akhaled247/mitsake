# M626 preregistration: independent 100-pair empirical W/D/L objective test

**Status:** preregistered before seed reservation, runner changes, source freeze, or outcomes. **Primary family:** Evaluation / utility. It follows two Compute-family experiments and satisfies the diversity route. **Class:** independent research replication; no automatic champion/default change.

## Hypothesis

For the same root candidate pool and fixed-budget depth-2 rollouts, selecting moves by empirical win/draw/loss probability will improve paired game spread against Macondo relative to selecting by expected spread. The treatment is the existing `empirical_win_prob` objective; no new formula or threshold is introduced.

## Fresh data and frozen arms

Run **100 games per arm** on paired NWL23 seeds **20270573-20270672** against pinned Macondo v0.13.9 `SIMMING_BOT`.

- A control: current EX-182 `equity_score_union` root pool ranked by expected spread.
- B treatment: identical package with only `depth2_objective=empirical_win_prob`.
- Both: Rust depth 2; 1,200ms rollout cap; 12 configured candidates; 8 base requested trials; max-score replies; legacy rollout utility and transition; uniform rack model and independent uniform trial allocation; exact-endgame threshold 6; existing score-sacrifice guard; warm native search; one Macondo helper thread and 12-second helper context. No total-decision cap, reserve, cooperative-movegen override, or paired trial samples.
- Preserve the existing win=1, draw=0.5, loss=0 mapping, tie-break, and all other behavior. No source or threshold tuning based on M616/M623 outcomes.

## Primary endpoint and adjusted evidence rule

For the 100 paired seeds define `d_i = B_i - A_i`. Primary summary is the paired mean and a two-sided paired t **99% CI with df=99**. Research support requires mean >=+8 points and the 99% lower endpoint >0. An upper 99% endpoint below zero is evidence against this objective; otherwise the result is inconclusive. The 99% interval is a stricter independent-replication rule after the prior M623 95% look; it does not change the repository's official EX-182 absolute court or champion-promotion criteria. Also report the ordinary two-sided 95% interval for compatibility, but do not use it to override the preregistered 99% research gate.

M616 was non-confirmatory due early outcome exposure; M623 was a clean but inconclusive 20-pair result. Neither block will be pooled with M626. M623 is not an input to the M626 paired analysis. This experiment makes no aggregate family-wise claim across prior tests.

## Secondary reporting

Report all 100 paired differences, W/D/L and score rate by arm, absolute spread intervals, full rollout trials, cap hits, timing, and integrity. Secondary outcomes cannot replace the paired 99% interval.

## Integrity, blinding, and resource cap

Require exact identical seed coverage, 100 terminal games per arm, zero truncations/helper failures/illegal moves/court mismatches, and all frozen source/runtime/data hashes matching. The collector must capture each arm's stdout/stderr to separate log files and emit only stage/status until both arms finish. The analyzer must require a complete two-arm manifest and verify source, panel, turns, and log hashes before opening either panel outcome.

Combined wall cap: **4 hours**. M623 completed 20 pairs in 2,218.995 seconds; linear projection for 100 pairs is about 11,095 seconds, below the cap with roughly 3,300 seconds reserve. The exact frozen timeout remains controlling. No replacements, retries, seed changes, partial pooling, or changes to arm counts/thresholds if time is tight. If the cap expires or integrity fails, retire the entire block without paired inference.

## Reproduction and limitations

Freeze this preregistration, slate, seed ledger, Python/Rust sources, native extension, Macondo/helper/data, lexicon, runner/analyzer, environment, and exact commands before launch. Run both arms through the output-isolated collector, then run the frozen analyzer. This remains one opponent/configuration comparison and does not establish general strength or authorize promotion/default changes.
