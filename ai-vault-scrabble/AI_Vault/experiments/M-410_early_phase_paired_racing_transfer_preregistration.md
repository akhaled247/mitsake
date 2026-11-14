# M-410 preregistration — paired racing transfer to early-game states

## Motivation and falsifiable hypothesis

M-386 found lower independent-holdout regret for paired sequential allocation than independent uniform allocation on 40 late/pre-endgame roots (mean difference -3.196 points, 95% root-bootstrap CI [-4.957,-1.534]). M-380's five-game online paired-sequential screen stopped at a no-go (paired spread -57.6) and did not match elapsed compute. M-409 now supplies five early-game public states and confirms that fixed 48-trial search usually reaches its native cap.

**H1:** at equal 96 native diagnostic evaluations per selector, paired sequential allocation will have lower independent-holdout regret than independent uniform on these five early-game states. Paired uniform is an ablation to separate common-world coupling from adaptive elimination. This is a development-only phase-transfer diagnostic; it does not estimate win rate or validate online strength.

## Frozen states and methods

- Reuse all five M-407 control public states already selected by the M-409 rule: earliest reconstructable `search` turn with index >=2 in each game. Do not select by panel score, decision time, hidden rack, or any M-409 result. Verify the M-407 control M-310 audit and public unseen-tile accounting.
- Use the first 12 moves from the same Rust `equity_score_union` ranking; verify exact Rust/Python candidate order and legality with the existing M-377/M-386 root-context helper.
- Compare three methods, each with exactly 96 depth-two diagnostic candidate-world evaluations: (1) independent uniform, (2) paired uniform, and (3) paired sequential using the frozen M-386 schedule (active roots 12/6/3/2; rounds 2/4/8/12). The only method differences are world coupling and allocation order.
- Use independent deterministic discovery streams per method/state. Evaluate each selected move against the same 128 independently seeded holdout rack worlds per state; discovery and holdout streams must not overlap.
- Maximum 180 seconds per state and 900 seconds whole run. No retries or state substitutions. Do not use game outcomes, panel summaries, or hidden racks.

## Metrics and falsification

Primary descriptive quantity: per-state paired holdout-regret difference, paired sequential minus independent uniform; negative favors paired sequential. Also report paired-uniform minus independent-uniform and sequential minus paired-uniform, exact evaluation counts, regret and oracle-match by state, and runtime.

No promotion or statistical advancement gate is applied to five development states. H1 is not supported on this sample if paired sequential has nonnegative mean regret difference or if it is descriptively worse than paired uniform on at least four states. A favorable result only justifies a fresh preregistered replication on another public-position cohort, followed separately by an elapsed-compute-matched online screen under unchanged M-402 gates. Do not reuse M-410 positions to tune method constants.

## Provenance and interpretation limits

Freeze runner, M-386 evaluator/helper code, current native extension, M-407 trace/audit, lexicon and this preregistration before analysis. Persist candidate hashes rather than placement notation. This experiment measures fixed-evaluator move identification, not general competitive strength. Preserve M-380 no-go and M-407 no-go; no champion/default/EX-182 changes.
