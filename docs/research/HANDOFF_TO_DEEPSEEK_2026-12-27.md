# DeepSeek research handoff · 2026-12-27

> **Historical record — superseded.** The owner resumed development; this pause
> instruction is not current policy. Current authority is `AGENTS.md`,
> `CONSTRAINTS.md`, `TASK.md`, and `AGENT_CURRENT.md`; `USER_CONTROL.json` is
> active for rev2 Mitsake Development.

**Original status: paused by owner.** This transfers context only. Leave development,
controllers, agents, experiments and seed reservations paused until the
owner authorizes resumption. No engine source, champion, clock, deployment,
policy or registration changed. Preserve unrelated dirty files. The
analysis used develop `32e3287f`, engine tree `0461373c`. No M1472 or
M1467 outcomes were consulted.

Read the [scientific checkpoint](discovery/PLATEAU_2026-12-27.md)
and its opening section as needed. The main session checkpoint still
owns operational state.

* Four qualifying external screens had gains consistent with selection
  under a paired sign-symmetry model. This does not establish no effect.
  Compare against the live selector and retain whole paired deals.
* More precision improves the current proxy on the released M1476
  controls. On 213 late plays, 4→16 trials moved only 4.4% of probability
  mass per decision on average. Search had only one eligible action on
  843/1,918 earlier plays. A blanket increase in trials has weak support.
* Macondo left one tile more often in five controls. On M1476, only 18
  unchosen alternatives were close on both score and equity, 15 already
  eligible. Do not add an automatic leave-one bonus. The compressed
  continuation reference still needs many evaluations for proof.
* The strongest cheap lead is opening placement. Holding score and
  leave fixed, alternative placements reduced immediate maximum reply
  by 0.76 points per Search opener on held-out donor racks. The next
  turn may erase this. No competitive gain has been established.

**First task if authorized.** Run only the checkpoint's pending
`opening_geometry.py --horizon` diagnostic. The code is present, the
archived two-turn run has not started. Keep the locked selection and
denominators. Report missing plays and mean opponent equity saved, own
next equity change and net. If the advantage disappears, stop defense-only
work. If it survives, independently test a different continuation on
untouched deals before considering a deployment design. No official
match follows automatically.

**Verification.** The 36 discovery tests passed. Five bounded independent
requests are filed in the existing [support queue](support/handoff/README.md).
Check for replies on resumption. Delivery and independent verification
are unconfirmed. No new agent session was started.

### Engine baseline at pause

The full unfiltered gate from `mitsake` ran on unchanged committed engine
tree `0461373c` at `32e3287f` with approved local test wheels. The command
was `python -m pytest --tb=line --override-ini addopts= -q`. **2,148 passed,
13 failed, 10 skipped**. Local JUnit files under
`.tools/foundation-51e5c7cd/` are `scientific-guarded-baseline.xml` and
the earlier `handoff-full.xml`. The sets of failing and skipped node IDs
match exactly. The earlier run has fewer passing tests. The current
committed engine is itself the baseline for this research-only change.
No test was suppressed or changed. The engine suite remains red.

```text
tests/test_m1011_depth2_spread_min_top4_screen.py::test_m1011_validate_only_passes
tests/test_m1016_depth2_parallel_inner_movegen.py::test_parallel_inner_movegen_rust_unit
tests/test_m1026_move_stability_screen.py::test_m1026_move_stability_court_on_first_fixture
tests/test_m395_bounded_panel_probe.py::test_bounded_game_kills_and_reaps_timeout
tests/test_m396_watchdog.py::test_multi_game_watchdog_kills_descendant_tree
tests/test_m683_runtime.py::test_m683_parent_deadline_kills_worker_tree_and_persists_timeout
tests/test_m958_symmetric_root_support_screen.py::test_command_toggles_only_symmetric_root_support
tests/test_m958_symmetric_root_support_screen.py::test_command_passes_preregistered_search_settings_explicitly
tests/test_m959_symmetric_root_support_screen.py::test_command_toggles_only_symmetric_root_support
tests/test_m959_symmetric_root_support_screen.py::test_command_passes_preregistered_search_settings_explicitly
tests/test_ops_dashboard_state.py::test_parse_tasks_active_loop_phase
tests/test_root_benchmark_harness.py::test_seed_registry_file_is_strict_utf8
tests/test_root_benchmark_harness.py::test_lifecycle_section_does_not_name_next_fresh_seed
```
