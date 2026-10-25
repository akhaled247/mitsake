# M-151 — `pair_trial_samples` rust parity (EX-182 class)

**Court default:** EX-182 leaves `pair_trial_samples=False`; this task documents eligibility when the knob is enabled for diagnostics.

## `_rust_rollout_eligible`

From `scrabble_engine/agents.py`: `pair_trial_samples=True` is rust-eligible **only** when `rollout_depth == 2` (with other champion kwargs: `max_score` reply, `legacy` utility, union/equity pool, no isolated trials / equity flip / trace).

## Tests (existing + EX-182 explicit)

| Test | Role |
| --- | --- |
| `tests/test_rust_depth2_parity.py::test_depth2_pair_trial_samples_matches_python` | Move parity python vs rust depth-2 |
| `tests/test_rust_search_kwargs_matrix.py::test_pair_trial_samples_depth2_uses_rust` | Eligibility matrix |
| `tests/test_m151_ex182_pair_trial.py` | EX-182 kwargs + `pair_trial_samples=True` → eligible |

**No** change to frozen EX-182 panel defaults.
