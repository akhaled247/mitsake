# M630 preregistration: score-state-conditioned tail direction

**Status:** preregistered before implementation and seed reservation. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after M629 Belief). **Class:** exploratory strength comparison; no automatic default, champion, or official-rung change.

**Precollection amendment:** [`M-630_activation_gate_amendment.md`](M-630_activation_gate_amendment.md) specifies that activation is measured over every clear lead/deficit state, with insufficient-sample fallbacks counted inactive, and that a compute-mismatched screen does not advance.

## Prior-work boundary

The prior-work audit is recorded in [`M-630_tail_utility_prior_work_audit.md`](M-630_tail_utility_prior_work_audit.md). EX-253 tested unconditional lower-quartile CVaR and was inconclusive; EX-223 tested a normal-CDF win-probability objective and its 20-game confirm was ambiguous; EX-198's linear margin bias was falsified; M626's independent empirical W/D/L comparison was inconclusive. No outcomes are pooled or used to tune M630.

M630 tests one specific structural change: the **direction of tail preference changes with a frozen public score-state classification**. It is not a first test of CVaR or win-probability selection. If implementation cannot preserve this exact rule without tuning prior outcomes, cancel the experiment before collecting games and prepare a new three-family slate.

## Hypothesis and causal mechanism

At a clear public lead, a move that limits adverse sampled returns can preserve the lead. At a clear public deficit, selecting for favorable sampled returns can retain winning paths that mean-spread selection may discard. Near parity, risk direction is ambiguous and expected spread remains the objective.

The treatment will therefore select the eligible root candidate by empirical lower-quartile CVaR while clearly ahead, empirical upper-quartile CVaR while clearly behind, and mean spread near parity. The prediction is a higher paired mean game spread than spread-only root selection under the same depth-2 sample and time budget. Win/draw/loss score rate, state-band activation, and realized search work are secondary diagnostics.

## Frozen treatment rule

Use only public root state and the completed legacy depth-2 trial values already produced by the search:

1. `unseen = bag_count + opponent_rack_size`.
2. `sigma = max(12, 18 + 8 * sqrt(unseen))`, reusing the frozen scale from EX-223 without refitting.
3. `z = (initial_spread - 8) / sigma`, where the 8-point adjustment is the existing opponent-to-move tempo term.
4. If `z >= +1`, select by empirical **lower-tail CVaR at alpha=.25**.
5. If `z <= -1`, select by empirical **upper-tail CVaR at alpha=.25**.
6. If `-1 < z < +1`, select by the current mean-spread objective.

For either tail, sort the completed candidate samples, average exactly the worst or best 25% of probability mass, and include fractional boundary-sample mass. A candidate is tail-eligible with at least 16 complete samples. In a tail state, if fewer than two candidates are eligible, use mean-spread selection for that decision. Incomplete cap-fallback trials never enter either tail estimate. Keep the existing score-sacrifice guard and tie-break behavior. No learned model, extra rollout, rack/reply/transition change, or threshold tuning is included.

The state band depends on initial public score margin and unseen-tile count, not sampled outcome values, private racks, Macondo action, or post-game result. This prevents selecting the treatment direction from the same candidate samples used to rank moves.

## Arms and court

Use Rust, NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread, and the same paired seed in both arms. Control is current spread-mean selection. Treatment changes only the root objective above.

Both arms use depth 2, 6,000 ms rollout cap per decision, 12 candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, max-score replies, legacy transition and utility, exact-endgame threshold 6, flat clock, and the existing score-sacrifice guard. All other optional mechanisms remain off. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`; use the existing output-isolated collector and frozen court configuration. The 6,000 ms exploration court is not the formal EX-182 court (1,200 ms, 12 candidates, 8 trials), so M630 cannot clear the official rung.

## Primary endpoint and evidence rules

For each paired seed, define `d_i = treatment spread - control spread`; report the paired mean and two-sided paired t 95% interval with df equal to the number of complete pairs minus one. Exploration support requires mean `>= +8` and lower endpoint `> 0`. Upper endpoint `< 0` is evidence against this treatment on the tested court; all other outcomes are inconclusive. This gate does not replace the official EX-182 promotion rule.

Report each arm's mean spread/interval, W-D-L and score rate, paired differences, full/fallback trials, cap hits, mean Mitsake decision time, completed trial counts, and per-decision state band, eligible-candidate count, tail-active/fallback counts, and arm integrity. Do not present a favorable secondary metric as primary evidence. No default or champion change follows from M630.

## Sequential collection gates and budgets

### Screen

After implementation correctness and frozen inputs pass, run 5 paired NWL23 seeds (5 games per arm) with a two-hour combined cap. The screen is descriptive. Stop without confirmation if the treatment has mean spread `<= -40`, score rate `<= .15`, or the tail chooser is active on fewer than half of its clearly non-parity decisions that have at least two eligible candidates. A screen timeout, integrity failure, helper failure, or court mismatch retires the launched block without inference or replacement.

### Conditional exploration confirmation

Only if all screen continuation gates pass, run 10 fresh paired seeds (10 games per arm) with a four-hour combined cap. Do not change source, formula, thresholds, sample floor, test distribution, or opponent after viewing the screen. Any timeout, incomplete game, hash mismatch, or court failure retires the entire launched block; no replacement or pooling.

The two blocks use disjoint seed ranges. Pairing by seed is a blocking device; it does not assert common-random-number coupling because search paths and wall-clock stopping differ. Report actual trial counts and search time to reveal any compute imbalance. If treatment/control mean completed depth-2 trials per decision or mean Mitsake search time differs by more than 5%, classify the strength comparison as compute-mismatched and inconclusive regardless of outcome.

## Falsification, limitations, and reproducibility

The strength hypothesis is falsified for this court if the confirmation paired 95% interval's upper endpoint is below zero. Failure of tail activation, correctness, or the 5% compute-matching gate is a mechanism or experiment-feasibility failure, not evidence about the direction preference. A wide interval crossing zero is inconclusive, not support.

The utility is a static tail summary of a truncated approximate return distribution and may be time-inconsistent as the engine replans. Risk-sensitive MDP theory does not guarantee this heuristic. Record exact source/runtime/opponent/data hashes, commands, git/worktree status, panel JSONs/logs, analysis output, and reproduction instructions before disposition. No source code or external datasets are copied.

External primary-source context: Chow et al., [Risk-Sensitive and Robust Decision-Making: a CVaR Optimization Approach](https://proceedings.neurips.cc/paper/2015/hash/64223ccf70bbb65a3a4aceac37e21016-Abstract.html); [Quantile Markov Decision Processes](https://pmc.ncbi.nlm.nih.gov/articles/PMC9401554/). Their theoretical settings differ from Mitsake's truncated depth-2 sample objective; they motivate the risk measure but provide no Scrabble strength evidence.
