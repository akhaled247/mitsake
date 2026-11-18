# M714 external and source-level audit

**Access date:** 2026-11-17. No external code or weights were copied.

## External sources

### Word Freak Agent-0

- Sources: [Word Freak site](https://www.wordfreak.ai/), [April 9, 2026 match note](https://www.wordfreak.ai/updates/word-freak-beats-bestbot), [public MIT engine repository](https://github.com/RoundsForSquares/wordfreak-engine).
- Version/provenance: public repository `main` HEAD at audit time `fd89757007a3e496a3e82842a0ca541b6ad9b21f` (one commit reported by GitHub). No repository code was imported.
- Mechanism reported: Rust GADDAG move generation with swappable greedy/neural/hybrid evaluators; the project site reports Agent-0 trained through self-play. The site lists 11.4K games, 961K positions, and 51 features. The repository README advertises simulation and neural inference, but the retrieved material does not expose a reproducible trained model, full training corpus, or competitive panel protocol.
- Original evaluation: the project site reports one April 2026 win over BestBot; the match note says details were forthcoming. This is a self-reported single match, not a verified strength comparison.
- Transfer: counterfactual self-play targets for multiple legal actions are a plausible way to avoid learning only the behavior of a logged chosen move. The reported claims themselves are not evidence that this method improves Mitsake.
- Smallest Mitsake test: create paired, common-future rollout labels for a small legal-root development set and verify that a compact value model ranks heldout action values better than the current static-equity baseline at equal label-generation compute.
- Falsifiable prediction: multi-policy, action-conditioned terminal-value labels reduce heldout simple regret against an independent fixed-budget reference; fail if the model merely predicts the generating policy's chosen action or if gains vanish under a second policy.
- License: repository declares MIT. Since no code is copied, this is provenance only.

### BestBot / Macondo engineering notes

- Source/version: Cesar Del Solar, [The Mathematics and Algorithms behind BestBot](https://blog.woogles.io/posts/2025-05-04-the-mathematics-and-algorithms-behind-bestbot/), dated 2025-05-04; author-maintained implementation account, not a pinned source commit.
- Mechanisms described: at least five Monte Carlo plies for most moves, Welch's t-test pruning of moves judged unlikely to win, leave values trained on hundreds of millions of self-play games, and a learned win-percentage model conditioned on score difference and bag size. The author reports this as the result of extensive testing; Mitsake did not reproduce the claims.
- Transfer: a learned value model should target the downstream return the search needs, while controlled pruning/compute must remain separate from the value-target experiment. M664's logged-action outcome model is insufficient for counterfactual move ranking.
- Smallest useful test: fixed legal roots with paired scenario seeds, a frozen multi-policy training split, and heldout exact or high-budget action values.
- License/provenance: no BestBot code or proprietary Macondo model assets are copied.

### Counterfactual action-value data and common random numbers

- M664 project evidence: terminal outcome supervision produced a real but subthreshold action-likelihood gain (+0.014116 nats/decision; required +0.02), and its disposition documents that observed labels belong only to the logging policy's chosen move. It does not provide alternate-move counterfactuals.
- M713 project evidence: on the registered low-bag move-identification diagnostic, common worlds descriptively reduced heldout regret relative to independent worlds (heldout mean regret 0.1030 vs 0.6894; mean pairwise difference-variance ratio 0.445). The covariance gate added no benefit over unconditional pairing. This supports using common random scenarios as a label-variance reduction candidate, not as proof of value-model quality.
- Candidate algorithm: from each frozen public root, evaluate a set of legal root actions under common future rack/draw scenarios using an independently frozen rollout policy; train a compact action-conditioned value estimator on multi-policy roots, preserving game-group splits and an independent holdout oracle. Separate the action-target quality test from any later search integration or strength claim.

## Local mechanism audit and slate correction

The proposed M714 root-support selector was rejected before preregistration. M704's selected models change only the positive temperature of the same static-equity utility. For any such softmax, action probabilities are strictly ordered by equity. Therefore, maximizing captured probability mass with a fixed K selects the top-K equity actions for both profiles; the HASTY/SIMMING max-min objective cannot create the hypothesized cross-profile support change. No code or seed was used for this selector.

The slate's persistent-rack compression candidate is also not novel as initially stated: `scrabble_engine/opponent_belief.py` already contains persistent rack/bag states, draw-conditioned updates, systematic resampling, and rack-swap Metropolis-Hastings rejuvenation. Any future belief candidate must specify a distinct mechanism and explain why those components plus M680/M697/M708 do not already test it.
