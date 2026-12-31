# Evaluator decision: do not build a faster static-equity continuation proxy (2026-12-27)

**Context:** At the M1478 boundary the checkpoint asked whether a bounded local
fast static-equity continuation evaluator (using existing native
`native_best_play_static_equity` / `native_topk_static_equity`) would improve
development-screen power. **Decision: do not implement or rely on it for route
approval.**

## Why speed is not the bottleneck

- M1478 already evaluated 100 roots x 4 paired worlds x 2 arms (800 terminal
  `finish` continuations plus 100 native candidate searches) in **58.0 s**
  (`M1478_development_diagnostic.json`, `elapsed_seconds`). It is not
  wall-time-limited; a 10x larger static-continuation grid is affordable in
  minutes.
- The binding limitation is **proxy validity/transfer**, not continuation
  runtime. Making a biased continuation estimate cheaper or more numerous only
  narrows the confidence interval around a quantity that has not predicted
  external Macondo results.
- Concrete historical failures of the static-equity continuation screen:
  - M1382 local depth-2 static-suffix estimate was positive (+0.015625 MP/root,
    CI [-0.0078,+0.0417]) but the corresponding external depth-2 panels were
    negative: M1471 -0.0500 MP and M1476 -0.0775 MP against Macondo Zig v1.0.8.
  - M1424's margin-indexed gate passed its local static-suffix gate with a
    positive CI excluding zero (+0.02902 MP/root, CI [+0.01339,+0.04464]),
    then M1425 production-choice transfer gave -0.00744 MP/root
    (CI [-0.02418,+0.00893]) and M1426 -0.00409 MP/root; the model route was
    stopped.
  - M1429/M1430 legal-bingo proxy improvement also did not transfer to
    terminal outcomes (recorded in `RESEARCH_LOG.md`).
- These are the same pattern already documented in the 2026-12-27
  reconsideration: local proxies pass, then external panels fail or are
  neutral. A faster version of the same proxy does not change that pattern.

## What would change the decision

Only if a new mechanism's decision quality cannot be measured with the existing
native depth-1/depth-2 references and an independent validation on fresh
Macondo games is already justified. None exists under the current assets.

## Resource barrier

No official seed is reserved or consumed by this decision; the last block
`20304456-20304555` remains `CONSUMED` and smoke `20304556` remains
`INVOKED_RETIRED`; next unused official seed if ever justified is `20304557`.
Breaking the plateau requires a materially new source-backed mechanism with a
credible expected effect or an owner-authorized resource/data/evaluator
decision; another micro-tweak or faster static continuation screen would be
underpowered seed spending.
