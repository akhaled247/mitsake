# M807 preregistration: anytime bagless horizon endgame search

**Status:** registered before implementation and fresh position collection. **Class:** correctness/feasibility diagnostic; no strength claim. **Primary family:** search structure and endgame solving. **Secondary:** candidate generation and runtime.

## M806 harness repair

M806 captured eight legal bag-empty states but stopped on the first treatment call because its runner expected seven values from a native broad-screen API that returns six. The native call executed, but the runner failed while unpacking and did not persist its result. M806's partial run and retired local seed block are recorded in `M-806_disposition.md`. M807 changes the API-result unpacking only and uses fresh seeds; it will not rerun or reuse M806 positions.

## Hypothesis and source transfer

M805's full bounded exact solver completed only 1/8 bag-empty positions with 7-14 total rack tiles in six seconds. Pinned Macondo v0.13.9 `ai/bot/elite.go` chooses a phase-specific endgame horizon and notes that greedy leaf playout makes deeper iterations cheaper. Mitsake already has native alpha-beta with greedy terminal completion and common-root screening in `endgame.rs`; its M797-M803 studies applied that evaluator to nonempty one-tile-bag chance worlds. M807 tests a deterministic zero-bag root search with no chance worlds: screen the frozen root candidates at a common shallow depth, then deepen only the best four and preserve the last fully completed root choice. Macondo is GPL-3.0; no source or assets are copied. Source reference: <https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go#L41-L67. This is an Elite mechanism reference, not proof that the pinned `SIMMING_BOT` target uses that path.

The treatment ranks legal plays with Mitsake's NWL23 equity-score-union ranking at width 12 and searches that resulting support under a single 6,000 ms evaluator budget, deep width four, maximum depth six. The pass action remains outside this play-only candidate support when legal plays exist; report this limitation. When no legal play exists, the pass is the legal fallback.

## Falsifiable prediction

On reachable bag-empty positions with 7-14 total rack tiles, common-depth screening followed by bounded alpha-beta and greedy terminal completion will return a completed depth-one-or-better root decision on at least 6/8 frozen positions within 6,000 ms, and at least 4/8 will reach depth two. It is falsified if the depth-one completion count is below 6/8, a selected play is illegal, rack/public-tile invariants fail, a deterministic same-horizon reference differs, an interruption exposes an incomplete mixed-depth result, or any full call exceeds 7,200 ms.

## Frozen protocol

1. Capture the first reachable nonterminal bag-empty positions in rack-total bands 7-10 and 11-14, four in each, from local games seeded `8070101`-`8070116`. Start sustained single-tile play at bag counts 2-20; otherwise use Greedy. Stop after 16 games or 600 seconds. Freeze positions before search; require four in each band. No substitution or reuse of M804-M806 states.
2. Treatment: reconstruct the opponent rack from public tile conservation, rank with the existing `equity_score_union` candidate ranking at width 12, and invoke the native broad-screen evaluator with `total_budget_ms=6000`, `deep_width=4`, `max_depth=6`. All candidate keys must validate. Only a complete common horizon can replace the static top-ranked fallback.
3. Control: current Mitsake default `SearchAgent` on the same view and cap. Alternate arm order by position. Action agreement and CPU are descriptive; no strength or equal-compute claim.
4. Record legal candidate support, common completed depth, chosen move, node count, evaluator and full decision wall, process CPU, fallback, legality, and tile invariants. Rust's deterministic interruption seam must return the same action/value as the depth-one reference when stopped after that completed horizon.

## Gates

- **Correctness:** the existing focused Rust common-root search test passes, including full-depth parity and forced interruption after depth one; every candidate validates; public rack multiset and tile invariants pass; returned action applies legally.
- **Feasibility:** at least six of eight calls complete depth one, at least four reach depth two, all return within 7,200 ms, and all eight paired rows persist without schema/loader errors.
- A pass authorizes a separate opt-in agent integration and a fresh competitive development design only. It does not establish playing strength, compute matching, superiority, or authorize a default/champion change. Failure closes this frozen 6-second package without tuning on its cohort.

## Resource and provenance

At most 16 local games/600 seconds and 16 arm calls capped at 6,000 ms each. No Macondo invocation, official seed reservation, background job, outcome-based replacement, or reuse of prior cohorts. Freeze runner, preregistration, Python/native sources, lexicon, and runtime before capture. Preserve artifacts under `M-807_*`. Macondo is GPL-3.0 and is an attributed algorithmic reference only.

Reproduction commands will be recorded in the disposition.
