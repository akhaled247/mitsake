# EX-257 preregistration: incremental contexts in serial depth-2 replies

**Primary family:** Runtime / representation. **Tier:** opt-in implementation and synthetic decision-work feasibility. **Status:** preregistered before EX-257 code edits. No NWL23, external word data, official seeds, Macondo calls, or strength claim.

## Hypothesis

EX-256 showed that deriving a post-placement `MovegenBoardContext` from the cached parent context is much cheaper than rebuilding it. Mitsake's serial depth-2 search constructs one post-root board per candidate, then generates replies on each child board across multiple sampled opponent racks. If the existing opt-in context cache is primed from the parent board and each root move before reply trials, it should preserve exact reply/action behavior while lowering complete synthetic candidate/reply decision work.

## Treatment and baseline

- **Baseline:** existing `search_depth2_movegen_context_cache=true` path. Each child context is constructed on the first reply call for that child.
- **Treatment:** when the same flag is enabled, derive/cache each child context from the cached parent context plus the root placements before the trial loop. No default change and no new public option.
- Keep rack samples, candidate set/order, cross masks, scores, deadlines and all other search behavior identical.

## Frozen correctness checks

1. For every fixture child, context anchors and lane indexes equal full reconstruction.
2. Across all candidate children and varied reply racks, `generate_plays_max_score` returns the same max score and count under baseline and treatment.
3. Run the existing Python/native opt-in cache regression after rebuilding the extension; compare selected action, completed/fallback trials, cap-hit and cache counters.
4. Stop on any mismatch or cache accounting anomaly; do not inspect speed output if correctness fails.

## Synthetic complete-work timing

Use a fixed miniature in-test trie and deterministic opening/midgame/crowded parent boards with connected candidate placements. For each arm, evaluate the same 12 child boards against the same 32 reply racks, with repeated board/rack calls. Time the cache setup plus all reply move generations. Alternate arm order across three repeats; no Python, external data, random seed, or licensed assets.

**Primary metric:** geometric mean of per-fixture median treatment/control wall ratios. **Prediction:** ratio <=0.90 with exact parity. **Falsifiers:** any move/value/trial/cap mismatch, invalid cache lifecycle, or aggregate ratio >0.90. This measures a synthetic reply-work schedule, not full game decision latency or strength.

## Resource and scope limits

- Maximum 60 seconds for the timing batch, excluding compile.
- No game seeds or match/panel execution.
- Keep the implementation opt-in and do not promote it from this result.
- A pass authorizes only a broader realistic timing preregistration after host and NWL23 rights gates clear.

## Prior result and source provenance

EX-256 independently passed context-level correctness and construction timing (aggregate ratio 0.1150); its result is not reused as EX-257 data. The current implementation and baseline flag are in `mitsake/scrabble_native/src/movegen.rs`, `search.rs`, and `mitsake/scrabble_engine/agents.py`. Macondo/MAGPIE WMP remains a distinct deferred candidate; see `EX-256_external_research_note.md`. No external source code is copied.

## Pre-outcome harness correction (2026-11-23)

Before running EX-257, source review found that the first ignored timing harness rebuilt the miniature trie inside every rack call and accumulated treatment/control outputs in arm-order-dependent vectors. The harness was corrected before any EX-257 timing or outcome inspection: it now constructs the trie once outside timed regions, evaluates all 12 candidate child boards under one cache lifecycle per phase fixture, compares corresponding outputs immediately for each repeat, and checks the expected context build/reuse accounting. The registered fixtures, 32 racks, three repeats, arm-order alternation, metric, thresholds, and resource limits are unchanged. This is a measurement-protocol repair; no outcomes were collected before correction.
