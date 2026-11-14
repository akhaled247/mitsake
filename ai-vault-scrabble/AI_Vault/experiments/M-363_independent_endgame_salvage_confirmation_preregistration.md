# M-363: independent endgame iteration-salvage diagnostic — preregistration

## Objective and hypothesis

M-362 showed that retaining a fully completed earlier PEG1 iteration raises usable candidate values from 74% to 99% on a reused, oracle-enriched development set. M-363 tests whether the availability and move-quality signal transfers to new live games, using a root candidate set that does not inject the exact-best action.

**H1:** On independently collected empty-bag positions with seven or eight combined rack tiles, last-completed-iteration salvage reduces exact minimax regret versus both depth-3-only PEG1 and immediate-score ranking at the same per-action deadline.

This is an offline algorithm diagnostic. It does not test full-game strength and cannot authorize a promotion or default change.

## Frozen collection and privacy

- Use exactly 40 fresh observation games on seeds `20266319-20266358`, unchanged M-357/M-310 baseline, balanced seats, serial run, four-hour cap, no retries/substitutions.
- Record public actions and only Mitsake's acting rack; never record opponent racks, hidden particles, or bag order. Apply M-310 integrity/privacy checks.
- Position set: every complete-trace search turn with bag count zero and combined rack tiles 7 or 8, validated by public unseen count equaling opponent rack size. If fewer than 8 eligible positions occur, report the study incomplete for inference; do not widen eligibility after seeing the data.
- Freeze a deterministic state key `(seed, game_index, turn_index)` and preserve all eligible positions. No training/tuning split is needed because no parameters are fit.

## Arms and candidate set

- **Control:** existing PEG1 bounded alpha-beta, iterative TT, greedy terminal completion, max depth 3, 250ms per action; only a completed depth-3 value is usable.
- **Treatment:** same algorithm and budget, but retain the last fully completed depth-1/2/3 value after timeout. Never use a partial deeper iteration.
- **Reference:** immediate move-score ranking, with frozen engine tie key.
- Candidate set is the immediate-score top 8 legal plays plus the observed move if it is outside the top 8, deduplicated by full oriented placement identity. **Do not append the exact-best move.** Report natural exact-best top-8 coverage separately.
- Evaluate the same candidate list in both search arms. An action with no usable value cannot be selected; a position with fewer than two valued actions in either arm is unavailable for the paired primary comparison but remains in completion reporting.

## Exact oracle and outcomes

- Solve each eligible root exactly using the native minimax solver with a maximum of 8 combined rack tiles. Require root values to be monotonic with every forced-action value.
- For observed, immediate-score-selected, control-selected, and treatment-selected actions, compute exact forced-action value by applying the move, solving from the opponent-to-move perspective, and negating the zero-sum score difference. Cache repeated oriented actions.
- Primary outcome: per-position exact regret `exact_best_root_value - forced_action_value` for treatment and control; paired difference treatment minus control.
- Game-cluster bootstrap: 10,000 resamples of eligible games with replacement, percentile 95% interval, deterministic RNG seed `3630001`. Freeze before exact results are read.
- Primary gate: at least 8 evaluable paired positions, treatment usable-action completion >=90%, mean paired regret reduction >=2 points, and game-cluster bootstrap 95% CI upper endpoint for treatment-minus-control below zero. No pooled turn-level CI.
- Secondary: treatment versus immediate-score regret, position win/tie/loss counts, exact-best top-8 coverage, completion/depth/nodes/time, regret by 7 versus 8 tiles, and all integrity failures.
- If primary gate fails, classify separately as no mechanism signal, incomplete compute, insufficient eligible positions, or oracle/integrity failure. No repeated inspection or threshold tuning on this cohort.

## Resource limits and promotion boundary

- Collection cap: four hours. Offline analysis cap: two hours. Exact solver per-position cap: 60 seconds; on timeout, preserve the state and mark it unevaluable without substituting another position.
- No strength seed panels, no Macondo ladder comparison, no change to champion/defaults or the exact threshold.
- M-362 is development-only and reused; M-363 is the independent position cohort. Any later integration or competitive strength test requires its own preregistration, frozen budget, and approved court.

## Reproduction

First run the frozen M-357 collection command with base seed `20266319`, `--games 40`, and M-363-specific trace/panel paths; then run the M-363 integrity and exact-salvage evaluator. The collection ledger entry precedes this preregistration. Preserve command lines, environment, hashes, partial output, and all per-position oracles.
