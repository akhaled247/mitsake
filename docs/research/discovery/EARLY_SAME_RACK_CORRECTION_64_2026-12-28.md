# Early/midgame same-rack board-change correction: 64-cluster matched-5s Macondo development panel (E02)

**Stage:** mechanism development / exploration. Fresh local nonofficial seeds;
no official seeds, default change, promotion, or strength claim. Closed for
external advancement after predeclared gate failure.

## Estimator (fixed before the 64-cluster panel)

Default-off `SearchAgent` option `early_rack_board_same_rack_correction=True`
with fixed `early_rack_board_correction_shrink=0.5`, `min_bag=20`, `worlds=4`.

The native depth-1 champion search is left intact (base scores, KLV leave,
max-score opponent reply, score-sacrifice guard, shortlist, and RNG stream).
Only a small additive correction is applied to the native candidate means:

1. For each of 4 paired deterministic public worlds (uniform opponent rack +
   shuffled residual bag), apply each top-6 candidate play and refill our rack
   from the residual bag.
2. Simulate the unchanged max-score opponent reply on that candidate board.
3. Compute `E_after`: best static-equity play (score + KLV leave) on the board
   after our move and simulated reply using our **same refilled next rack**.
4. Compute `E_original`: best static-equity play on the **original public
   board** using that same refilled rack.
5. `raw(c,w) = E_after - E_original`; center across the six candidate actions
   within each paired world; average over worlds; multiply by fixed shrink
   `0.5`; add to native baseline candidate mean.
6. Preserve score guard; keep native move if correction deadline guard aborts
   (`<80 ms` remaining).

Zero-correction parity is tested through `shrink=0.0`, which routes exactly
through the unchanged native path. A one-cluster engineering smoke at
shrink `0.25` (seed `992500002`) showed only `1/17` shadow switches and was
excluded from evidence; estimator shrink was then frozen at `0.5` before any
main-panel seeds were run. Post-panel code hardening added a per-candidate
deadline check after one 3.627 ms overrun was observed; the panel itself ran
the fixed configuration throughout.

## Panel protocol and result

Fresh local nonofficial seeds `994000001–994000064`, 64 paired seat-swap
clusters (128 games per arm), eight 8-cluster chunks. Both arms used matched
**5,000 ms decision deadline** and **5,000 ms SIU movetime** against pinned
Macondo Zig v1.0.8 (`macondo-tf` SIU). All arm tasks completed in
`392.3–506.4 s`.

| Metric | Control | Candidate | Paired result |
|---|---:|---:|---|
| Match points | 0.3750 | 0.38672 | **ΔMP +0.01172**, 95% CI `[-0.05469,+0.08203]` |
| Mean spread | -17.8125 | -20.7031 | **ΔSpread -2.8906**, 95% CI `[-15.3125,+9.4141]` |
| Search ms / pair | 1,777.3 | 7,774.7 | — |
| Total game wall / 128 games | 3,293.2 s | 3,768.2 s | — |
| Cluster ΔMP SD / SE | — | — | SD **0.2797**, SE **0.03496** |
| Approx. 80%-power MDE (2.8·SE) | — | — | **0.0979 MP** |
| Max decision overrun | — | — | **3.627 ms** (one candidate decision, seed 994000019 game 4) |

### Activation and switch accounting

- **All eligible shadow switches:** `92 / 1,025 = 8.98%` (correction eligible
  decisions; 1,023 active + 2 deadline-aborted; 4,092 worlds, 6,138 candidate
  evaluations, 406 score-guard overrides, 215 non-equity-top selections).
- **Aligned-prefix switches:** `66 / 709 = 9.31%` eligible Search turns across
  128 paired games; 70/128 games diverged (prefix comparison stops at first
  divergence).
- Target activation was `>=10%` eligible switches; both measures fell just
  below that target.

### Gate outcome

Predeclared all-cluster pass required ΔMP `>= +0.02`, 95% CI lower `> 0`,
Δspread `>= 0`, clean clocks, and activation met. Result:

- ΔMP `+0.01172` **< +0.02**
- 95% CI lower `-0.05469` **not > 0**
- Δspread `-2.8906` **< 0**
- Max overrun `3.627 ms` **not strictly zero**
- Activation shadow `8.98%` and aligned-prefix `9.31%` **< 10%**

**Gate FAILED.** Route is **CLOSED for external advancement**; code remains
opt-in/default off. No official seeds, default change, promotion, or official
confirmation were used.

## Artifacts

- `mitsake/scrabble_engine/agents.py`
- `mitsake/scrabble_engine/macondo_match.py`
- `mitsake/scrabble_engine/search_stats.py`
- `mitsake/scrabble_engine/search_diagnostics.py`
- `mitsake/scripts/ex043_macondo_panel.py`
- `mitsake/scripts/run_bench_external.py`
- `mitsake/tests/test_rust_early_same_rack_correction.py`
- `docs/research/tools/early_rack_board_panel_dev.py`
- `docs/research/tools/early_rack_board_prefix_compare.py`
- `docs/research/discovery/EARLY_SAME_RACK_CORRECTION_64_2026-12-28.json`
- `docs/research/discovery/EARLY_SAME_RACK_PREFIX_COMPARISON_64_2026-12-28.json`
