# M692 initial Tier 1 result count audit

The immutable initial artifact `M-692_tier1_results.json` reports `observed_test_count: 2` with `status: FAIL`. The runner parsed the first integer from pytest's summary line `2 failed, 10 passed`; therefore the field is the failure count, not total tests run. The authoritative raw log `M-692_tier1_pytest.log` shows 10 passed and 2 failed. The retry runner corrected its parser and reports all 12 passing tests. No outcome or seed data were used in either test run.
