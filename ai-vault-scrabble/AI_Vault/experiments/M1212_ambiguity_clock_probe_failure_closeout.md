# M1212 ambiguity-probe failure recovery

**Disposition: retain as an opt-in clock-safety fix; no strength claim or default change.** `AmbiguityClockAllocator.choose()` ran its public top-two equity probe before entering the guarded search block. A probe exception therefore escaped without the allocator's legal fallback and prevented the turn from completing. The allocator now treats the probe as an optional hint: on failure it sets ambiguity priority to zero, continues with the base budget, and records the classification error. The search/timeout fallback remains responsible for returning a legal move.

## Validation

- Focused allocator suite: **4 passed** (`tests/test_ambiguity_clock_allocator.py`). This includes an injected probe exception followed by a legal applied move.
- Full Mitsake suite with the candidate: **1,991 passed, 10 skipped, 4 failed** in 1,331.65 s.
- The four failing nodes were replayed with the M1212 code hunks removed, then with the candidate restored. Both exact four-node runs failed on the same four nodes and messages: `test_m1011_validate_only_passes` (missing native activation-count API), `test_m1013_mechanism_activation_on_first_fixture` (same action digest), `test_seed_registry_file_is_strict_utf8` (registry encoding), and `test_lifecycle_section_does_not_name_next_fresh_seed` (historical seed remains in lifecycle text). Candidate and baseline replay had no difference in the failing-node set.

Commands:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
.\.venv\Scripts\python.exe -m pytest tests/test_m1011_depth2_spread_min_top4_screen.py::test_m1011_validate_only_passes tests/test_m1013_depth2_static_equity_screen.py::test_m1013_mechanism_activation_on_first_fixture tests/test_root_benchmark_harness.py::test_seed_registry_file_is_strict_utf8 tests/test_root_benchmark_harness.py::test_lifecycle_section_does_not_name_next_fresh_seed -q --override-ini addopts= --tb=line
```

M1105's registered held-out W/D gate remains failed; this fix only makes the experimental allocator survive a probe exception. No M1105 views, game seeds, or strength outcomes were used or re-evaluated.
