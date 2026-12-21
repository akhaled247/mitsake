# M-1033 source selection analysis (2026-12-13)

## Mandate

After **M-1032** (`NO_DISTINCT_ALLOCATOR`), select one **source-backed** engine lever distinct from closed **M-1022–M-1031** inner/reply/admission families and from **M-1032** nomination of **`spread_min_top4`** (already executed on fresh cohort **102210xxx** — **1/12** action change, reverted). Prioritize **late-game / pre-endgame** or **search-model** weakness where root action can move under matched compute.

## Closed / excluded (this cycle)

| Route | Rationale |
| --- | --- |
| `spread_min_top4` and top-4 inner extremum family | **M-1022** fresh cohort failed; **M-1011** integrity fail; user correction: do **not** repeat |
| Root trial allocators (halving, UCB-V, PUCT, rebalance, BAI, near-score admission) | **M-1032** audit + **M-1030/1031** screens |
| `adaptive_late_game_depth` / Macondo `simPliesFor` 9–14 **ply extension** | TASK + gap matrix: **M794/M916** closed; not credible integration retune |
| EX-246 `depth2_peg1_preendgame`, unseen≤7 bag-transfer exact dispatch | EX-246 crushed; gap matrix **no new PEG** |
| Exact-endgame knob screens (PVS, MTD(f), streaming, generator-order, pruned-trie) | 2026-12-07 **NO_CANDIDATE** bag-empty cohort |
| `reply_eval=max_equity` vs max_score | **M-1029** closed (**1/12** action) |
| EX-215/216 `reply_topk` overlays | Closed Macondo reply-distribution family |
| Belief / exchange posterior | **M-1027/1028** G4 fail |

## Remaining distinct, already-implemented lever

**Macondo v0.13.9 SIMMING** uses a **public-bag-phase-conditioned** static-equity softmax opponent reply (T6 when projected bag ≥10 after our root move, else T4). Mitsake ships this as opt-in **`reply_eval=equity_softmax_phase_stream`** (**M-633** bridge correctness; **`streamed_reply_temperature`** in Rust).

| Prior test | Court | Verdict |
| --- | --- | --- |
| **M-649** | Macondo SIMMING, EX-182 **1200 ms**, midgame seeds | External strength screen (not local root-action court) |
| **M-1029** | Local, `max_equity` deterministic reply | Closed; different mechanism |

**Hypothesis (M-1033):** On **late-bag** decisions (**9 ≤ unseen ≤ 14**, Macondo pre-endgame band), stochastic phase-conditioned replies change depth-2 **root** selection vs `max_score` replies under **matched 12×64 @ 6000 ms**, with held-out spread-regret improvement.

**Not** a ply-depth change; **not** a retune of **M-649** seeds or Macondo panel; **no** official seeds.

## M-1033 route

Prospective local screen: fixtures **103310007–103310117** (greedy warm-up until unseen in **[9, 14]**); control `reply_eval=max_score`; treatment `reply_eval=equity_softmax_phase_stream`; shared serial spread court; root action + **32**-rack held-out regret proxy; wall/CPU + equal-work integrity.