# M602 divergence audit: response-model bias after cap-fill

**Date:** 2026-11-14. Preregistered before implementation and panel outcomes.

## A. First-principles theorist

Root trial allocation addresses estimator variance. M601 increased full trials/decision 2.79x yet did not establish comparative improvement. If more draws from the same rack/reply model fail to help, model bias is a competing explanation. Scrabble response choice is an action distribution over legal plays, not necessarily a deterministic argmax.

## B. Adversarial critic

Do not confuse action-likelihood prediction with strength. M565's model predicts Macondo SIMMING_BOT actions but the stochastic policy may weaken against opponents that choose different replies. A softmax can also overvalue low-probability tail plays. M602 is only a five-pair harm screen and will make no strength claim.

## C. Cross-domain researcher

Bayesian opponent modeling represents behavior as a probability distribution conditional on information, while Quackle documents a common simulation pattern of sampling an opponent rack and statically evaluating a reply. Translate this only into a testable response policy: full legal-play softmax at an independently confirmed fixed temperature. M570 rejects top-K as a faithful compression, so preserve the complete support.

## D. Algorithm inventor

Implement an opt-in `equity_softmax_all` response mode. For each sampled opponent rack and post-root board, enumerate every legal play, compute static equity, and sample with stable normalized weights `exp(equity/4)`. Use the same trial RNG; no top-K. Preserve the existing pass behavior when there are no legal plays. The choice distribution is conditional on playing; exchange modeling is explicitly outside this experiment.

## E. Experimental scientist

The smallest strategic screen is five paired fresh EX-182 games against the same Macondo simming policy that supplied M565's action data. Test legal support/transition parity and softmax normalization first. Compare only max-score control to the new sampler, report actual compute, and stop only for the preregistered all-five-loss/mean<=-40 harm rule. No inference from the screen.

## F. Performance engineer

Full legal move generation and leave evaluation may consume more of the fixed rollout cap than max-score's best-reply generator. Instrument generated legal-play counts and report realized trials, call time, and endgame work. Keep the 1200ms cap and all root behavior fixed; do not hide extra compute or add a total-decision deadline.

## Selection

Selected because it addresses a distinct assumption exposed by M601 and has independent predictive support (M565) plus a specific known failure of top-K compression (M570). The disagreement that action prediction may not transfer to strength remains the registered falsifier.
