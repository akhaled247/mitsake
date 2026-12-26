# M1295 results: E4+S8 budget96 vs champion

**Disposition: COMPLETE / BOTH INTEGRITY AUDITS PASSED / NO ADVANCE.** The exact budget96 package failed its prospectively registered screen against Macondo Zig v1.0.8 `go auto`; no default or champion change.

| Measure | Champion 6x4 | E4+S8 budget96 | Candidate minus control |
| --- | ---: | ---: | ---: |
| W-D-L (40 games) | 16-0-24 | 12-1-27 | — |
| Match points/game | 0.4000 | 0.3125 | -0.0875; paired cluster bootstrap 95% CI [-0.2250, +0.0500] |
| Mean spread | -14.95 | -10.20 | +4.75; paired cluster bootstrap 95% CI [-25.525, +34.650] |
| Mitsake game-total decision wall | 837.6 ms | 7,822.0 ms | 9.34x candidate/control |
| Macondo game-total decision wall | 18,054.1 ms | 17,485.6 ms | — |

Both arms used 20 fresh seat-swapped clusters, 40 games per arm, four workers, the same NWL23/WESPA rules and Macondo opponent, and requested 2,000 ms decision clocks. Each arm completed and passed the independent outcome-excluding audit: 40/40 terminal legal replays, matched initial deals, actor clock records within the 2,050 ms integrity limit, and no integrity errors. Official seed block 20302915-20302934 is consumed.

The candidate completed 43,261 depth-2 trials, recorded 1,716 depth-1 fallback trials and 70 depth-2 cap hits. It failed the registered no-cap/no-fallback bar as well as the match-point advancement bar (required delta >= +0.05 and 95% CI lower >0). Spread's positive point estimate is uncertain and cannot substitute for the primary outcome. This panel does not establish a candidate strength loss or a Macondo superiority claim; the paired interval includes zero and is broad.

The high game-total compute is material: budget96 spent about 7.0 additional seconds per Mitsake game on average while its observed match-point rate was lower. Close the exact package/current-opponent route; do not open another width/trial grid. The next development route should test fresh current-policy root alternatives using paired terminal worlds under two continuation policies before building a learner.

## Evidence

- Preregistration: `M1295_budget96_current_macondo_preregistration.md`
- Source freeze: `M1295_source_freeze.json`
- Control/candidate panel, progress, turn stream, exit and integrity audit JSON files with the `M1295_panel_control_` and `M1295_panel_budget96_` prefixes
- Paired aggregate and fixed-seed bootstrap: `M1295_summary.json`
- Independent auditor: `mitsake/scripts/m1295_panel_tools.py`, reusing the legal replay checks in `mitsake/scripts/m1247_view_generation_audit.py`
