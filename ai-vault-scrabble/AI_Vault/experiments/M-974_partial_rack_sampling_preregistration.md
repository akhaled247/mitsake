# M-974: partial opponent-rack sampling (prospective)

Source: `mitsake/scrabble_engine/search_sampling.py::sample_opponent_rack` shuffles every unseen tile before taking at most seven; Python `random.Random.sample(population, k)` implements uniform without-replacement selection of only `k` items. Macondo v0.13.9 `montecarlo/montecarlo.go::simSingleIteration` samples hidden racks per simulation; this is a behavioral motivation, not copied code. Python SearchAgent uses this helper for paired and isolated depth-2 trials. Distinct from closed MAGPIE bag-cycle (correlated worlds), EX-239, and M-957 sampling-policy changes: preserve independent rack law and per-trial seed derivation; RNG sequence need not remain identical.

Change **only** full `rng.shuffle(pool); pool[:size]` to `rng.sample(pool, size)` in the Python rack sampler; no Rust, native default, root policy, opponent or harness change. Expect fewer draw operations and lower wall per draw when unseen pool is much larger than rack size; abandon if changed-surface correctness fails or direct draw benchmark treatment/control median ratio exceeds **1.05**. Existing fixed-input sampling tests plus a new independent multiset-law/edge-case test must pass. This is exploratory measurement, not keep/retain/promotion.

Allowed direct diagnostic: use fixed synthetic unseen counts (100 tiles, 7-tile rack), `random.Random(974)` per arm, 3 alternating control/treatment timed batches of 10,000 calls each, `perf_counter` wall; control is original full shuffle; treatment partial sample, both build tiles. Record three batch ratios and their median, interpreter and exact command. No games, Macondo, official seeds, frozen-position results, or external strength claim. Do not equate faster draws to improved whole-decision time or strength. Follow-up if supported: independent end-to-end Python decision-level comparison with matched work and separately frozen inputs; later external-strength route requires its own prereg, exact unused-block reservation, and matched time.

## Exploratory result (after freeze)

Main checkout HEAD `cf6cd80f` (dirty); Windows `mitsake/.venv/Scripts/python.exe`. Focused command from `mitsake/`: `.\.venv\Scripts\python.exe -m pytest tests/test_isolated_trial_sampling.py -q` → **20 passed**, exit 0. New multiset-law test also passed against pre-change sampler (both implement the same without-replacement law). Direct command from `mitsake/`: `$env:PYTHONPATH='C:\GitHub\scrabble\mitsake'; .\.venv\Scripts\python.exe scripts/m974_partial_rack_draw_bench.py` → exit 0. Initial invocation without `PYTHONPATH` exited 1 (`ModuleNotFoundError`), no timings; no data substituted. Fixed synthetic unseen: ten letters A–J each count 10, rack size 7, three batches of 10,000 each, alternating AB/BA:

Additional focused command `.\.venv\Scripts\python.exe -m pytest tests/test_paired_trial_samples.py tests/test_isolated_trial_sampling.py -q -ra` → **23 passed, 1 pre-existing skip** (`fixture too small` in `test_paired_trial_samples.py:33`), exit 0. No skips added or deleted.

| Batch | Full shuffle (s) | Partial draw (s) | Ratio |
| --- | ---: | ---: | ---: |
| 1 | 0.341042 | 0.110672 | 0.324513 |
| 2 | 0.330143 | 0.109892 | 0.332861 |
| 3 | 0.328711 | 0.109270 | 0.332420 |

Median ratio **0.332420**, under prereg **1.05** abandonment bar. Three timing pairs do not support a confidence interval or any whole-decision/strength claim. Candidate left in source for further independent evaluation, **not retained/promoted**; no full suite, game, Macondo, seed invocation, commit, or default change. Existing Python random stream changes; sampled-rack distribution and deterministic same-seed reproducibility are checked, but fixed historical per-seed action parity is not implied. Native search does not call this helper.
