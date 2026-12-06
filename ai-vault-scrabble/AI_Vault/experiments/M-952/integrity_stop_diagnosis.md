# M952 integrity stop diagnosis

M952 stopped on its first reserved seed, 20298111, under the preregistered first-fault rule. The independent-sampling arm's panel process exited 1 before producing a panel, turns, or any Macondo helper calls. The stderr fault was:

```text
TypeError: play_search_vs_macondo() got an unexpected keyword argument 'search_depth2_symmetric_root_support'
```

This is a panel plumbing failure: the new option was exposed by `ex043_macondo_panel.py` but had not been added to `macondo_match.play_search_vs_macondo` and its `_search_agent` forwarding call. The failed process ran for 4.81 seconds with 4.59 seconds panel CPU; it started no game. No spread, winner, rack draw, turn record, or opponent-helper result exists for this seed. The M952 block 20298111-20298150 is retired in full; outcomes were not analyzed. Do not retry or replace any M952 seed.

The forwarding path is now added in `scrabble_engine/macondo_match.py`, with focused tests in `tests/test_bench_external.py`. Both the CLI/agent forwarding tests and the symmetry-focused tests pass. This fix is not M952 data and cannot revive its retired reservation. Any competitive screen must use a new preregistration, freeze, and fresh seed range.
