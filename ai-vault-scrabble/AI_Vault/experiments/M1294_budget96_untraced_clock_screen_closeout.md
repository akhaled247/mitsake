# M1294 untraced E4+S8 budget96 clock screen

**Disposition: FEASIBILITY GATE PASSED / CURRENT-MACONDO GAME SCREEN JUSTIFIED.** Eight fresh public opening views were run through paired control/candidate SearchAgent decisions after the production native-trie warm-up, with tracing disabled. Independent audit replayed all selected moves and native ranked-root supports.

- Candidate mean decision wall: **511.1 ms**; maximum **680.7 ms**, under the 2,050 ms integrity ceiling on all eight views.
- Completed full depth-2 trials: **780** total (96 on five views, 100 on three due to ceiling-rounded adaptive allocation); zero depth-1 fallback trials and zero depth-2 cap hits.
- Actual native candidate support: 8-12 roots; all chosen actions were legal and inside the returned root support.
- Control mean: 46.3 ms; candidate used about **11.0x** the decision time on these opening views.

This resolves the M1293 harness stop: M1293 omitted the native-trie warm-up required by production panels and enabled decision tracing. M1294 included the warm-up and did not enable tracing. It is a new seedless decision-feasibility screen on seeds 12940001-12940008; no complete games, outcomes, official seeds, or strength inference. Passing supports only a separately registered 20-cluster comparison against current Macondo Zig v1.0.8 `go auto`.

Evidence: `M1293_budget96_clock_feasibility_closeout.md`, `M1294_budget96_untraced_clock_screen_preregistration.md`, runner, result, and independent audit.
