# M713 prior-work source audit

**Date:** 2026-11-17. Source-level audit completed before seed invocation.

M376 reported positive common-world return covariance in a 40-root bag-positive diagnostic. M377's executable sampler evaluated 36 roots and reported paired-sequential minus independent-uniform holdout regret of -2.068 points (95% interval [-3.629, -0.635]). These results establish that paired worlds and sequential allocation have already been investigated; M713 does not retest either broad claim.

M713 isolates whether an eight-world leader/runner-up sample-covariance sign gate should select common versus independent continuation worlds, compared with unconditional paired uniform, at exactly 64 evaluator calls per candidate. It uses fresh low-bag roots, new streams, and an independent 256-world reference. No M376/M377 roots, values, samples, labels, or code outputs are inputs. The implementation borrows only the existing public-state reconstruction and native evaluator interfaces; no external code is copied.

The original precollection freeze `M-713_implementation_freeze.json` was invalidated before any seed or data use after a frozen reference document changed during a source-audit annotation. Retry1 was also invalidated before use when an audit found it omitted registered elapsed-time and pairwise covariance/variance reporting. Both are preserved as history and must not be used. Retry2 freezes the final complete diagnostics, and both split collectors/evaluators require that artifact. No M713 seed had been invoked at either invalidation.
