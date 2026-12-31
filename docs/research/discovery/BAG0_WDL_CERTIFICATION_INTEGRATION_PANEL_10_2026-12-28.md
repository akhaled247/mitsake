# Bag-empty exact WDL certification: opt-in integration and 10-cluster fresh-local Macondo development panel

**Stage:** exploration/mechanism development. No official seeds, default change,
promotion, or strength claim. The mechanism remains opt-in and default off.

## Integration

`SearchAgent` now supports an opt-in bag-empty WDL certification path:

- Enabled only with `bagless_wdl_certification=True` (default `False`).
- Activates at `bag_count == 0`, combined rack tiles `7 <= total <= 10`
  (`min_tiles`/`max_tiles` configurable), and
  `|score[player] - score[other]| <= 30`
  (`margin_limit` configurable).
- Candidate set is the top-6 equity-ranked moves plus the champion move if it
  lies outside that list.
- For each candidate child the path calls
  `native_prove_endgame_outcome_bounded` with at most
  `bagless_wdl_certification_candidate_budget_ms` (`3000 ms` default), further
  clamped to the remaining total decision deadline minus
  `search_decision_deadline_reserve_ms` and a `5 ms` guard. The native proof
  uses `max_rack_tiles=bagless_wdl_certification_max_tiles`.
- Conservative selection rule: keep a proven-winning champion; otherwise choose
  the first proven-winning candidate; otherwise, if the champion is a proven
  loss, choose the first proven-draw candidate; otherwise keep the champion.
- Terminal children are scored directly without calling the native prover.
- New per-decision and cumulative diagnostics were added to `SearchStats`,
  `search_diagnostics`, `run_bench_external`, and `ex043_macondo_panel.py`
  (`--search-bagless-wdl-certification*` flags). Defaults remain off.

Focused tests: `tests/test_rust_bagless_wdl_certification.py` covers default-off
configuration, validation, outside-window inactivity, actual activation/clock
cost, remaining-deadline budget clamping, skipping proofs when the clock is
exhausted, selection rules (proven win, proven draw only for a proven loss,
kept proven-winning champion), and deterministic same-seed selection with a
fixed proof oracle.

## Panel protocol and results

Fresh local seeds `970000001–970000010` (not official, not previously used),
paired seat-swap, 10 clusters = 20 games per arm, `macondo-zig-v1.0.8+NWL23`
with `macondo-tf`. Both arms were matched at **10,000 ms total decision deadline**
and **10,000 ms SIU movetime** (historical 2,000 ms panels are prior-scope only;
the high-budget clock is disclosed). The candidate additionally used the flags
above with `candidate_budget_ms=3000`. Batches were bounded and completed in
`82.5 s` (1 cluster), `248.2 s` (4 clusters), and `290.7 s` (5 clusters) per arm
task, all under 600 s.

| Metric | Control | Candidate |
|---|---:|---:|
| Pairs | 10 | 10 |
| Mean MP | 0.6000 | 0.6000 |
| Mean spread | +34.75 | +34.75 |
| Mean search ms/pair | 1,898.1 | 1,909.5 |
| WDL certification active decisions | 0 | 1 |
| Proof attempts / completions | 0 / 0 | 1 / 1 |
| Changed actions | 0 | 0 |
| Certification elapsed ms total | 0.0 | 12.1 |
| Max deadline overrun ms | 0.0 | 0.0 |

Paired ΔMP = `0.0` (95% CI `[0.0, 0.0]`), Δspread = `0.0` (95% CI `[0.0, 0.0]`);
the outcomes are identical because no action was changed. Total game wall was
`607.0 s` control and `606.9 s` candidate across the 20 games of each arm.

## Disposition

This 20-game panel had virtually no activation opportunity: one qualifying
decision across the entire candidate arm, one completed proof, zero changed
actions. It is therefore **uninformative about conditional mechanism strength**
and is not a negative test of the local close-root effect. More importantly,
the observed activation rate is about one qualifying decision per 20 games
(roughly 5% of games), while the 256-root close-margin local probe changed only
`15/256 = 5.86%` of qualifying decisions. Combined, the expected changed-action
frequency is only on the order of `0.3%` of full games; even the local point
effect cannot plausibly produce a competitively meaningful full-game MP gain.

Therefore this route is closed for external advancement and no official
confirmation or Macondo promotion panel is justified. The implementation stays
opt-in/default off as a diagnostic option and does not alter champion defaults.

## Artifacts

- `mitsake/scrabble_engine/agents.py`
- `mitsake/scrabble_engine/macondo_match.py`
- `mitsake/scrabble_engine/search_stats.py`
- `mitsake/scrabble_engine/search_diagnostics.py`
- `mitsake/scripts/ex043_macondo_panel.py`
- `mitsake/scripts/run_bench_external.py`
- `mitsake/tests/test_rust_bagless_wdl_certification.py`
- `docs/research/tools/bagless_wdl_panel_dev.py`
- `docs/research/discovery/BAG0_WDL_CERTIFICATION_PANEL_10_2026-12-28.json`
- `docs/research/discovery/BAG0_WDL_RETRY_256_2026-12-28.md`
