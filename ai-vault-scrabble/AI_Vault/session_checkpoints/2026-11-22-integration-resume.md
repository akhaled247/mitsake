# 2026-11-22 integration resume checkpoint

## Authority and route

The 2026-11-22 owner reassertion stops M869/M873 discovery. Do not launch M874 or any further discovery experiment. Resume the 2026-11-19 established-method integration and lower-total-thinking-time pinned Macondo SIMMING mission in `docs/plan/mitsake-integration-efficiency-mission.md`. The research-diversity policy is retained as context; family rotation is suspended by the controlling owner directive.

## Reconciled execution and seed state

A live process census found only Python PIDs 29488 and 20904, both running `servers/colab_gpu_mcp.py` since Nov 19; no live Scrabble, Macondo, Quackle, or M871-M873 experiment process. Preserve the MCP services.

M871-v02 actually invoked retired local labels 8711001-8711160; the amended 8712001-8712160 block was not invoked. Retire both blocks and quarantine the emitted M871 result; no result fields were analyzed for inference. M872 and M873 used no game labels. M873's Tier 1 arithmetic passed 12/12 but has no Scrabble transfer evidence; stop there. M825's local cohort 8250101-8250108 and M826's 8260101-8260200 are retired as recorded in `docs/plan/benchmark-seeds.md`. No competitive seeds were used in this checkpoint. Official 20297485 is still unreserved; do not invoke it on this host while the M796 suspend/power event blocks full-match work and M815 NWL23 processing rights remain unresolved.

## M825 guard correction verification

`M-825_deadline_guard_freeze.json` records the pre-test source hashes, hypothesis and exact focused command. `cargo test --manifest-path mitsake/scrabble_native/Cargo.toml m825_nested_exhaustive_generation_restores_outer_deadline_guard -- --nocapture` passed 1/1 (105 filtered, 0.02s). The test exercises both exhaustive legal-action helpers under an expired outer movegen guard, verifies the nested helpers do not interrupt their complete action generation, and confirms direct generation observes the restored outer expiration. The test is local correctness evidence only. No Macondo invocation, seed, default, champion, or strength claim.

## Integration evidence carried forward

- M790/M791 confidence-stopping variants failed their practical work-saving gates (0.87% and 0.28% separated-root savings); do not repeat unchanged.
- M794 is the latest valid competitive screen and missed advancement. M795/M796 did not produce a valid six-ply comparison; M796's host interruption and M815 rights remain active blocks.
- M817/M818 parallel PVS did not show reproducible wall/CPU improvement. M821 width-24 root support was directionally better on a narrow bagless diagnostic but cost 1.256x CPU. M822 conservation leaves agreed on root choices but cost 1.468x CPU; no default change. M824 missed its CPU gate. M825 same-depth action/value parity was 8/8 with CPU ratio 0.8585 on a narrow bagless cohort; this remains runtime diagnostic evidence. M826 captured only five qualifying states out of 103 eligible and ran no comparison.
- Gap matrix refreshed with these closures. Stop99 is not the active candidate; no unchanged repeats of M790/M791 or M826.

## Exact continuation

1. Low-bag source comparison is closed for immediate work: EX-246's one-bag pre-endgame treatment was crushed and completed zero continuation worlds; M808 bagless horizon remains default-off with no strength evidence. Do not repeat those mechanisms unchanged.
2. Audit root support at the source level. Pinned v0.13.9 `ai/bot/elite.go` calls `GenerateMoves(100)` before SIMMING; `nonEndgameBest` submits those moves to `Simmer.PrepareSim` and installs `Stop99`. Mitsake defaults to six equity roots; the M752/M794 `equity_score_union` package requests 12. Its actual union contained 16-25 roots across M821 positions (mean 19.125); requested width 24 yielded 29-48 (mean 34.5). M821 agreement improved only 6/8 to 7/8 while geometric CPU ratio was 1.256. Source implementation: `mitsake/scrabble_native/src/search.rs::rank_search_candidates` unions top requested width by equity with top requested width by score; fixed root routes may truncate this union. Exact module provenance: local Go module v0.13.9, zip checksum `h1:zpTq7osjP3oau3C9Y4v3iP/oqaHpZHNqHBDpjJ/KCrU=`. Macondo is GPL-3.0; source is behavioral reference only, no copying.
3. Determine how root count and trial allocation interact under an equal total work budget. The useful distinct comparison is nominal 12x16 versus 24x9 (same nominal root-trial count), not another fixed-16 width screen; account for the union's per-position actual root count and completed trials. Do not use M821 positions/outcomes to tune or replay. First confirm this is materially distinct from existing allocator experiments and register it under the integration route; if not, close the candidate rather than relabeling prior work. Any new evaluation must follow existing preregistration and seed controls. Keep champion/defaults unchanged. Full competitive testing remains blocked by the M796 host event and M815 NWL23 rights boundary.

No commit or push. Existing dirty work is preserved. Reproduction of the completed guard check is the command recorded in `M-825_deadline_guard_freeze.json`.
