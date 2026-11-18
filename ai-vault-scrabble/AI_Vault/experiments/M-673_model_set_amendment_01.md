# M673 pre-data model-set amendment 01

**Date:** 2026-11-16, after source audit and before engine-adapter implementation, source freeze, position collection, or outcome access.

The initial M673 preregistration listed `max_equity` as a depth-2 opponent reply model. Source audit found it is rejected by the current `SearchAgent` depth-2 validator; the native `diagnostic_depth2_trial_value` also hardcodes the max-score path. Therefore the exact previously frozen engine semantics are unavailable for that model without a new Rust search branch. No data or seeds were accessed.

To keep this a bounded test of uncertainty across existing plausible reply policies, change the fixed model set to `{max_score, level5_mix, equity_softmax_all}`. These are the three supported `reply_eval` modes on the serial depth-2 legacy-spread path. `equity_softmax_all` is explicitly constrained to the serial EX-182-derived configuration in production; M673 uses it only inside its isolated research diagnostic with all root actions/worlds frozen. This changes the hypothesis's model set before implementation/data and is not a result-driven adjustment. All regret formulae, call counts, root support, positions, splits, thresholds, and stop criteria remain as preregistered.

Implementation caveat: the current native fixed-world diagnostic exposes only max-score and must not silently stand in for the amended models. Build a research-only adapter that dispatches these exact existing policy mechanisms, with parity checks against the current Python serial-depth2 path on frozen deterministic fixtures. If exact parity or the 3-hour cost gate fails, classify as infeasible before any position/seed collection.
