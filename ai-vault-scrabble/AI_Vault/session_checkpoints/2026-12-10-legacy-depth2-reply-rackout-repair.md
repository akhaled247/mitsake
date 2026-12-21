# Legacy depth-two opponent rack-out repair (correctness closeout)

Date: 2026-12-10 (repair); 2026-12-11 (full-gate closeout). No commit. No games, Macondo, official seed, or `benchmark.py`. Not a strength/rung/paper result.

## Change

`mitsake/scrabble_native/src/search.rs` `depth2_trial_value_with_terminal_mode`: after applying a legal opponent placement, if `terminal_outplay_exact` and the in-trial opponent rack and bag are empty, return accumulated root-perspective value minus twice remaining root rack face value, `complete=true`. Existing deadline check before apply is unchanged. Root bagless-outplay branch unchanged.

Mode 1 (`counter_search`): included on this shared apply path. Empty-bag pre-draw is a no-op; settling after opponent rack-out is the same terminal rule. `counter_search_reply` itself still scores hypothesized own-responses for reply *selection* and was not edited.

## Tests

- `mitsake/tests/test_legacy_depth2_reply_rackout.py` — wrapper of frozen diagnostic (tmp output only) asserts **-22.0**; False path **-7.2**; bag-not-empty control; source-order mode-1/shared-branch check.
- `mitsake/tests/test_m943_legacy_terminal_diagnostic.py` and `test_m944_legacy_terminal_diagnostic.py` — root-outplay oracle kept; non-root True/False equality dropped when opponent can rack out.
- Frozen `mitsake/scripts/legacy_depth2_reply_rackout_diagnostic.py` and baseline JSON **not** edited.

Focused isolated-wheel pytest: **9 passed** (`reply_rackout or bagless_root_outplay or terminal_toggle`).

## Isolated site (venv `.pyd` not overwritten)

- Interpreter: `C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe`
- Isolated site: `C:\Users\abdul\AppData\Local\Temp\reply-rackout-20261210-191400\isolated_site`
- Candidate PYTHONPATH: `C:\Users\abdul\AppData\Local\Temp\reply-rackout-20261210-191400\isolated_site;C:\GitHub\scrabble\mitsake`
- Isolated native SHA-256: `c8da674ea8bbe2093b4e2e3771e8be624417d5829c2da524cf8e3ef39318959b`
- Venv `.pyd` SHA-256 (unchanged): `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`

Director next (superseded 2026-12-11): full gate completed; retention uses the CONSTRAINTS baseline-failure exception. Seed **20299175** unused.


## Director review

The reviewed branch checks the already-computed remaining tile list before testing the bag. M943 and M944 retain value assertions for all candidates via independently generated maximum-score replies and the settled-spread formula. The focused suite checks the oracle, historical false mode and a nonempty-bag control. It passed five tests on the final source build. Reviewed native extension SHA-256: 58c649bc13580d762ec21ab0cde0380252ead612a8e1303beb528f79dffe1507. The earlier nine-test run covered the initial candidate. Its source-text and duplicate hash assertions were removed. The original baseline artifact and venv extension were preserved.

Session 81450 ran the reviewed isolated extension for normal and native pytest. Retention is **not** blocked on a later clean-green native run; see 2026-12-11 closeout.


## Full gate first attempt and test isolation

Session 81450 normal pytest finished with 1696 passed, 3 skipped and one failure in M-961 validate-only. The same assertion failed on the frozen venv binary: it expected the real result JSONL to be absent after the diagnostic had already completed. Native parity in that session was interrupted after the failing normal run. The outplay repair's five focused checks had passed.

The M-961 validate-only test now directs both outputs to per-test temporary paths. It checks that validation creates no new outputs and leaves existing sentinel bytes intact in a second case. Both cases passed on the frozen venv extension. The real M-961 JSON and JSONL hashes still match their recorded terminal values. No condition was removed from the engine's correctness gate.

A fresh full correctness run started in detached PowerShell PID 16340 at 19:35:00 local. Its status.json, stdout.log and stderr.log live under %TEMP%/reply-rackout-20261210-191400/gate-reviewed. The reviewed extension and Rust source are unchanged from the focused results.

Reviewed rerun normal pytest passed: 1698 passed, 3 skipped in 809.87 s, exit 0. Native parity completed (see 2026-12-11 closeout). Retention is **not** pending a clean-green native suite.

## 2026-12-11 full-gate closeout (baseline-failure exception)

Correctness improvement only. Do not treat as Macondo strength, heuristic keep/revert, paper threshold, or strength-rung hurdle.

| Arm | Command | Result |
| --- | --- | --- |
| Reviewed normal pytest | full `mitsake` pytest | **1698 passed, 3 skipped**, exit 0, **809.87s** |
| Reviewed native pytest | full `SCRABBLE_NATIVE=1` pytest | **1697 passed, 3 skipped, 1 failed**, exit 1, **651.22s** |
| Reviewed cargo | exact full `cargo test` | **151 passed, 4 ignored**, exit 0, **393.43s** |
| Frozen native pytest | same test tree/command as reviewed native | **1691 passed, 4 skipped, 6 failed**, **39685.42s** |

Reviewed sole native failure: `tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening` — `depth2_trials_full=0`; reply **1.3471s** / wall **1.4797s** vs 1.2s cap.

Exact-node ABBA (that opening-cap test): frozen exit 1, reviewed exit 1; reply seconds frozen **1.3101** and **1.2924**, reviewed **1.3007** and **1.3151**; all four runs have zero full depth-two trials.

Frozen native failures (6): the common opening-cap node; rack-out regression wrapper expected **-22.0** got frozen **-7.2**; existing M664 trainer and M688 public-search budget assertions; M943 and M944 legacy terminal-value tests expected **-64** got **-38.8**. Reviewed has only the common opening-cap failure (eliminates the other five). New rack-out regression check passes.

Extension SHA-256: frozen `bc0d691b538131e40d6196a157f9746ee0f97d610f4560573089abcef17c3678`; reviewed `58c649bc13580d762ec21ab0cde0380252ead612a8e1303beb528f79dffe1507`.

`CONSTRAINTS.md` pre-existing baseline-failure exception: same node fails on frozen with the same command; candidate adds no new failures vs that run; targeted rack-out surface passes; failure named here and in TASK/`AGENT_CURRENT`. Retain allowed. Do **not** require clean-green native pytest. No commit. Seed **20299175** unused. No match/benchmark.

**Next:** `docs/plan/mitsake-integration-efficiency-gap-matrix.md` — distinct source-backed mechanism with evidence it can improve decision quality per unit of compute. **No candidate selected.** M-961 16-vs-4 closed. LOOP **ACTIVE**.
