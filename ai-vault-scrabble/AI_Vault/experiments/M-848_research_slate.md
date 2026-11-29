# M848 divergent research slate after M847

**Date:** 2026-11-22. M847's main-diagonal transposition key passed exactness but found no reuse on eight naturally reachable bagless roots. The Search family is now at a two-experiment streak (M846/M847); the next substantive experiment must use another primary family. No new data or seeds are reserved by this slate.

## Sequential independent investigations

### A. First-principles theorist
A Scrabble move changes score margin and the distribution of terminal states. Expected spread is additive, while win probability is nonlinear in score margin and game phase. Rollout terminal utility can therefore change action ranking even with a perfect value estimate. First expose positions where exact terminal-spread and win/loss utility choose different moves, then test whether a practical estimator can identify them.

### B. Adversarial critic
M780 already changed the parallel rollout objective from spread to empirical W/D/L. It did not clear its advancement gate, treatment cost more within-engine compute, and its paired interval was wide. Repeating that whole-game comparison is not justified. Exact late-game study can isolate objective disagreement, but full-information bagless roots may overstate access to hidden racks and narrow results cannot imply general strength.

### C. Cross-domain researcher
Quackle documents a lookup indexed by score differential and tiles remaining, averaging estimated eventual win probabilities over simulated future positions. The table was fit from Quackle self-play; calibration may not transfer to Macondo. Information-set MCTS literature also studies strategy fusion, but that is a separate search-structure question and is not selected here.

### D. Algorithm inventor
Candidate A: late-game win/loss utility evaluated against exact terminal outcomes on legal low-bag states. Candidate B: policy-independent robust reply objective over a frozen opponent-model set, using a lower confidence bound on worst-model utility; this differs from M837 tail-ranked action support but risks overlap with existing robust-reply work. Candidate C: exchange-conditioned exact rack belief under a policy mixture; M836/M840 caution that weak behavior separation can erase Brier gains.

### E. Experimental scientist
Use legal low-bag positions where both racks are known to the diagnostic oracle and candidate moves solve to completion. Predeclare cases where spread and win/loss choose different actions, measure both objective regret and action agreement, and separately report states where the objectives agree. Zero flips falsifies practical relevance for the sampled regime; a flip is mechanism evidence only. Do not use M816 or M847 positions.

### F. Performance engineer
The Rust exact solver returns terminal utility and nodes on bagless states. Begin with small deterministic fixtures, then capture fresh reachable roots only after preregistration. Record state hashes, legal action sets, terminal outcomes per action, solver nodes, and runtime. Do not fit a win-probability table or sweep parameters.

## Candidate comparison

| Candidate | Primary family | Evidence and expected information | Potential | Cost and uncertainty |
|---|---|---|---|---|
| **A. Exact late-game objective-disagreement diagnostic** | Evaluation, utility, and learned value or policy models | M780's empirical W/D/L transfer was inconclusive and more expensive; exact subproblems can determine whether objective disagreement exists without noisy rollouts. Quackle uses score/tile-conditioned win-probability estimates. | Medium/high if spread proxy ranks risk-taking poorly when score position is decisive. | Moderate; narrow endgame regime and full-information oracle limit generalization. |
| **B. Opponent-independent robust reply policy** | Opponent action or reply policy | A different robust reply decision rule from M837 support, but possible overlap with M673 and uncertain model-set coverage. | Medium/high for policy mismatch resilience. | Moderate/high; model-set coverage and conservatism are uncertain. |
| **C. Exchange-conditioned rack inference under policy mixture** | Belief state, rack inference, and hidden-information modeling | M835 exact physical posterior is verified, but M836/M840 show weak policy separation and negligible Brier effect. | High if exchanges reveal useful tile information across opponent styles. | High; behavior-model separation, local data capture, and runtime costs remain open. |

## Selection

Select **A for M849**, primary family **Evaluation, utility, and learned value or policy models**. It has a deterministic oracle and bounded test that separates objective mismatch from search noise. M780 is not evidence of strength improvement, and its seeds/results will not be reused. M849 must first implement a seed-free exact objective-disagreement fixture and preregister move/action/value invariants before capturing fresh reachable roots. Diagnostic only; no production integration, default change, or competitive claim.

## External source transfer and provenance

- Quackle, ?How Quackle Plays Scrabble,? read 2026-11-22: averages a precomputed win-probability lookup indexed by score differential and remaining tiles over simulated futures. Transfer only the score/phase-conditioned terminal-utility idea; its self-play calibration does not automatically transfer. No code or data copied. https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html
- Cowling, Powley & Whitehouse, ?Information Set Monte Carlo Tree Search,? IEEE Transactions on Computational Intelligence and AI in Games, 2012: searches information sets to address hidden-state structure including strategy fusion. Competing future direction; it does not support this utility hypothesis. No code copied. https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf
- Macondo public repository is GPL-3.0; source/model assets require provenance review before reuse. No Macondo code or model is used here. https://github.com/domino14/macondo

No official seeds, Macondo game, cloud NWL23 processing, champion/default changes, or promotion criteria are authorized. Preserve M796 host and M815 rights boundaries.
