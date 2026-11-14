# M607 preregistration: context-bound low-budget rack information frontier

**Class:** opened-development-position mechanism/cost study; no playing-strength inference. **Date:** 2026-11-14.

## Independent perspectives and hypothesis

- **First-principles:** inference and move simulation compete for a fixed turn budget; a posterior that arrives after the deadline has no decision value. A usable inference stage must finish early enough to leave material time for move search.
- **Adversarial:** the M539 true-leave gains at budget 5 may be a narrow-position artifact and may require almost the entire clock. One mini-simulation was near-identical to the prior. Budget 3 may return neither useful information nor time for the decision.
- **Cross-domain transfer:** POMCP combines Monte Carlo belief updates and planning and can reuse samples across both, rather than running a standalone belief update before planning. This study first tests whether even a small standalone update has a useful time/value frontier; shared-sample planning remains a separate structural candidate.
- **Experimental hypothesis:** with context-bound inference, a fixed budget of 3 mini-simulations will produce positive true-leave log2 lift on at least 3/5 existing history fixtures while finishing inference within 2.25 seconds on every fixture under a 3-second decision deadline.

## Frozen procedure

- Use the five already-opened M539 CGP+GCG fixtures and exact known true leaves. They are development data; do not describe the results as independent confirmation.
- Use the isolated M540 context-bound v0.13.9 helper. Keep one thread, fixed helper seed `2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be`, tau 0.05, 200 mini-sim iterations, default enumeration threshold, and 3-second decision context.
- Evaluate budgets 2, 3, and 4 exactly once on each of the five fixtures (15 inference calls total). Run exact GCG history parity preflight before each measured call. No repeats, retries, or fixture replacement. Per-call process cap 8 seconds; combined cap 120 seconds.
- Primary arm is budget 3. Primary metrics: true-leave LiftBits by fixture, inference elapsed time, completed mini-sims, posterior size/completeness, context expiry, and exact history parity. Budgets 2 and 4 are prespecified neighboring dose-response descriptions.
- The budget-3 useful-frontier gate requires all five history preflights to pass, all five calls to complete 3/3 mini-sims, every inference duration <2.25s, and positive true-leave LiftBits in at least 3/5 fixtures. Meeting this gate only justifies a fresh held-out predictive study; it does not justify an engine strength panel.

## Falsification and limits

Fail the useful-frontier hypothesis if any of the above primary conditions fails. Preserve all 15 rows and do not tune a new budget on these same true leaves. Context expiration after inference due to the remainder of move search is reported but is not itself an inference-stage failure; the strict 2.25s inference bound is the requirement to leave at least 0.75s for the decision. No competitive seeds, promotion thresholds, defaults, or champion settings change.

## External source transfer

Silver and Veness, *Monte-Carlo Planning in Large POMDPs* (NeurIPS 2010), describe POMCP as using the same Monte Carlo simulations for belief updates and planning. Transferable mechanism: share generated worlds between hidden-rack belief refinement and move evaluation to avoid paying for a separate inference pass. Macondo's actual inference model and Mitsake's rollout semantics differ, so this is only a future architecture hypothesis until parity and value attribution are demonstrated. Source: https://papers.nips.cc/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf
