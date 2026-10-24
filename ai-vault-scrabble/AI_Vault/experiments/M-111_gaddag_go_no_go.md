# M-111 — GADDAG go/no-go (D-003 / D-008)

**Session:** S-ENGINE-CORE-V2 / M-111 (2026-10-23)  
**Git:** `4a22c28` (dirty tree)  
**Evidence:** `M-110_profile_bottleneck_memo.md`, `M-110_profile_union_cap_hits_stdout.json`, `M-110_profile_three_positions_ex182.json`  
**Frozen court:** EX-182-class (rust, depth-2, 1200 ms, k=12, trials=8, `equity_score_union`).

## Decision

| Verdict | **DEFER** — no GADDAG implementation in S-ENGINE-CORE-V2; **M-112** scopes to **Rust depth-2 rollout / cap utilization**, not a GADDAG spike. |
| --- | --- |
| Spike-only? | **No** for M-112. Revisit only under a **new** prereg if a crowded midgame profile shows **root gen** dominates ms-cap decision time *after* subtracting depth-2 trial work. |

## Decision thresholds (vault)

| ID | Standing rule | Revisit when |
| --- | --- | --- |
| **D-003** | Anchor-limited trie + enumerator tests; reject unchecked GADDAG | Simulations need **> ~10 replies/s** **and** profile says **the trie walk** is the cost |
| **D-008** | Profile-driven Python opts before GADDAG / Rust port | Still **< 50 opp reply gens/s**; then compiled generator or simulation caching |

**D-003 test (EX-182 court, 2026-10-23):** **FAIL go.** Self-play (seed 7, 24 decisions): **depth2_cap_hit_fraction 0.7083** (17/24); all decisions on **rust** `search_choose_depth2`. Fixture rows: **reply_fraction 0.0**, `opponent_reply_generations` 0 — opponent reply materialization is not the attributed cost center on this path. Binding label: **rollout under ms cap** (trials + cap-hit fallback), not root trie walk.

**D-008 test:** **FAIL go (stale for this phase).** The 50 replies/s gate predates **default `SCRABBLE_ENGINE=rust`** (D-R1-3). M-110 does not show sub-50 reply gens/s as the panel-scale limiter; EX-182 10g bench attributes **~5.9%** of wall to `search_rollout_elapsed_ms_total` vs **Macondo/CGP subprocess** (~94% of bench wall). A GADDAG port would not move formal ladder wall clocks materially.

## M-110 numbers (binding for this memo)

| Signal | Value | Implication for GADDAG |
| --- | --- | --- |
| Self-play cap-hit rate | **71%** (17/24) | Search budget burns on depth-2 scheduling, not opening trie scan alone |
| Opening fixture `opening_seed7` | `root_gen_seconds` **1.74** / `wall_seconds` **3.17** (~55%); `rollout_elapsed_ms` **3173**; cap hit | Gen is large on **one** root gen, but decision wall is **rollout-limited** (exceeds 1200 ms cap) |
| Mid-opening `after_one_greedy_opening` | `root_gen_seconds` **1.31** / `wall_seconds` **1.34**; **130** depth2 full trials; cap hit | Wall ≈ gen only because depth-2 finished inside cap — still **trial-heavy**, not “walk-bound” in the D-003 sense |
| Endgame fixture `empty_bag_8_rack_tiles` | `root_gen_seconds` **0.011** / wall **0.039** | Gen trivial; not a GADDAG motivator |
| EX-182 10g panel (cited, not re-run) | mean search ms/decision **1032.3**; rollout total **~120 s** vs bench wall **~2018 s** | External **opponent process** dominates throughput |

## Why not implement now

1. **Correctness / scope:** GADDAG is a **new dependency** (SPEC § Boundaries — ask first). D-003 explicitly preferred a **checked** trie until simulation proves the walk is the bottleneck. M-110 does not meet that revisit clause on the frozen court.
2. **ROI under caps:** Improving root `generate_plays` does not directly raise **effective trials per 1200 ms** when **cap-hit** drives `depth2_trials_fallback_depth1` (e.g. opening fixture **84** fallbacks, **92** full trials in three-position profile).
3. **Strength phase goal:** S-ENGINE-CORE-V2 targets **general search per millisecond** on EX-182-class kwargs. Owner throughput path in M-110 memo: **depth-2 efficiency first**; Macondo wall is a **bench** issue, not fixed by in-process GADDAG.
4. **Rust movegen already exists** for max-score replies (`scrabble_native`); full-list root gen remains Python trie. A GADDAG would be a **multi-sprint** port with enumerator parity (SPEC testing strategy) — disproportionate vs targeted Rust rollout fixes.

## M-112 scope (from this memo)

- **In scope:** One throughput slice on **depth-2 cap utilization** (trial scheduling, early exit under ms cap, candidate-side pruning safe for union pool) + pytest if code touched.
- **Out of scope:** GADDAG builder, kwg/GADDAG lexicon graph, default lexicon pipeline changes (`STRENGTH_CROSS_DISCIPLINE_NOTES.md` kwg export is orthogonal).

## Future revisit checklist (not M-112)

Preregister a **spike-only** `EX-###` if **all** hold on **crowded midgame** fixtures at EX-182 court:

- [ ] `root_gen_seconds` / `wall_seconds` **> 0.5** on **≥ 3** positions **without** depth-2 cap hit dominating `rollout_elapsed_ms`
- [ ] Measured **opp reply gens/s** (or equivalent) **< 50** on Python root gen path **and** depth-1-only control shows gen-bound profile
- [ ] Enumerator parity plan written before any fast generator lands

Until then, **D-003** and **D-008** remain in force; this memo does not supersede them (no new DEC id required — phase-local **defer** aligned with existing revisit clauses).

## Artifacts

| File | Role |
| --- | --- |
| `M-110_profile_bottleneck_memo.md` | Binding bottleneck declaration |
| `M-111_gaddag_go_no_go.md` | This decision |
