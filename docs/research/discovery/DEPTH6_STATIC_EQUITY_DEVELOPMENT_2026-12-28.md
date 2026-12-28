# Depth-6 static-equity rollout: engine integration and fresh-local Macondo development panels

**Stage:** mechanism development / exploration. No official seeds, default
change, promotion, or strength claim. Champion defaults remain unchanged.

## Integration and enabling fix

Rust search already implemented depth-4/6 legacy rollouts, but
`SearchAgent.choose` only routed `rollout_depth == 2` (or adaptive late depth)
to `native_search_choose_depth2`; an explicit `rollout_depth=4` silently fell
through to depth-1 `native_search_choose`. The engine now:

- accepts `rollout_depth in (1, 2, 4, 6)`;
- routes `rollout_depth in (2, 4, 6)` to the native depth rollout court;
- permits depth-6 only for the serial Rust `max_score` + `legacy` + uniform
  opponent-rack court with `depth2_inner_eval in ("score", "static_equity")`;
- allows `total_decision_deadline_ms` with depth 4/6 and permits
  `depth2_inner_eval` at depth 6.

New focused tests (`tests/test_rust_deep_rollout.py`) cover validation,
depth-6 routing/timing/no deadline overrun, and depth-4 routing. The full
`test_m220_depth2_inner_equity.py`, `test_rust_deep_rollout.py`, and
`test_agents.py` suites pass: **44 passed**.

## Development panels

Fresh local paired seat-swap panels against pinned
`macondo-zig-v1.0.8+NWL23` (`macondo-tf` SIU). Both arms used matched
**2,000 ms total decision deadline** and **2,000 ms SIU movetime**
(disclosed; historical 2 s clocks are used for comparability with M1372 /
M1471 / M1476). Control is the unchanged champion depth-1 6x4 legacy court.
Candidate routes to depth-6 `static_equity` with 1,800 ms native cap. All
batches completed in under 600 s per arm task.

### Panel 1: depth-6 6x4, 10 clusters (seeds `974000001–974000010`)

- Batches: 1 cluster `47.0/64.0 s`, 5 clusters `204.3/264.4 s`, 4 clusters
  `162.5/213.5 s` (control/candidate arm tasks).
- MP: control `0.3000`, candidate `0.3500`; **ΔMP `+0.0500`**, 95% cluster
  bootstrap CI **`[-0.2000, +0.3000]`**.
- Spread: control `-26.25`, candidate `-22.35`; **Δspread `+3.90`**, CI
  **`[-44.45, +49.45]`**.
- Search cost per pair: control `2,722 ms`, candidate `16,544 ms` (6.1x).
- Candidate completed 5,680 full trials + 8 fallbacks, 3 cap hits / 242
  decisions (1.2%); max deadline overrun `0.0 ms`. Control exact solves 13 vs
  candidate 5.

### Panel 2: depth-6 6x8, 10 clusters (seeds `976000001–976000010`)

- Batches: 5 clusters `187.9/312.9 s`, 5 clusters `195.5/300.7 s`.
- MP: control `0.5000`, candidate `0.4000`; **ΔMP `-0.1000`**, CI
  **`[-0.3500, +0.1500]`**.
- Spread: control `+0.15`, candidate `-0.50`; **Δspread `-0.65`**, CI
  **`[-57.25, +54.70]`**.
- Search cost per pair: control `1,879 ms`, candidate `25,138 ms` (13.4x).
- Candidate completed 10,632 full trials + 408 fallbacks, 44 cap hits / 244
  decisions (18.0%); max deadline overrun `0.0 ms`.

## Disposition

Depth-6 static-equity is substantially deeper and changes actual full-game
search behavior, but neither fresh-local development panel produced a clear
positive external interval: 6x4 was slightly positive (`+0.05` MP, CI crosses
zero widely) and doubling trials to 8x was negative (`-0.10` MP) with more cap
hits. The intervals overlap and do not support claiming a strength gain or
starting official confirmation. The 6x8 expansion is closed; the first-class
depth-4/6 routing and validation fix is retained as opt-in infrastructure and
default-off. No champion default change or official seed use occurred.

The next high-ceiling step should be a genuinely different late/midgame
mechanism rather than another depth/trial grid point.

## Artifacts

- `mitsake/scrabble_engine/agents.py`
- `mitsake/tests/test_rust_deep_rollout.py`
- `docs/research/tools/depth6_static_equity_panel_dev.py`
- `docs/research/discovery/DEPTH6_STATIC_EQUITY_6X4_PANEL_10_2026-12-28.json`
- `docs/research/discovery/DEPTH6_STATIC_EQUITY_6X8_PANEL_10_2026-12-28.json`
