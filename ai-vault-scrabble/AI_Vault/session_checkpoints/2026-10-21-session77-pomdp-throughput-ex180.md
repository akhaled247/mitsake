# Session 77 — S-POMDP-THROUGHPUT close + EX-180 SC-RUN

**git:** `d55ce37` (dirty)  
**Phase:** M-71–M-78 landed; **M-79** in progress; **EX-180** SC-RUN running on `20263391+`.

## Engineering

| Item | Result |
| --- | --- |
| M-71 diagnostics | `search_diagnostics` on EX-043 JSON; `bench-external-protocol.md` |
| M-75 micro-bench | **2.78×** rust vs python median ms/decision — OQ-T1 micro **PASS** |
| OQ-T1 whole-game | **FAIL** (EX-178 SC-RUN median wall **850 s/game** vs EX-171 **109 s** median; Macondo variance) |
| Rust perf | Precomputed cross masks per root candidate in `search_choose_depth2` |
| pytest | **355 passed**, 1 skipped |

## Strength panels (mean spread, 95% CI)

| EX | Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- | --- |
| EX-180 | SC-RUN 4g | **−23.5** (**−49.7** to **+2.7**) | ambiguous |
| EX-181 | SC-RUN 4g (ms **1800**) | **−5.25** (**−132.0** to **+121.5**) | ambiguous |

**Ladder:** still **BLOCKED** — no **`significant_win`**; best post-rust confirm remains **EX-178** **+21.9** (10g).

```text
DONE|session77|throughput=M71-M79|micro=11.9x|rung13=BLOCKED|best_scrun=EX-181-5.25|best_confirm=EX-178+21.9
```
