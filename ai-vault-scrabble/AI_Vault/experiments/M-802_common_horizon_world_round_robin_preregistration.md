# M802 preregistration: common-horizon round-robin PEG world search

**Status:** hypothesis registered before implementation and new position generation. Local correctness/feasibility study only; no strength claim.

## Evidence and failure mechanism

M800 completed zero full finalist/world sets under a 6s cap. M801's grouped exact evaluator also completed no full sets and yielded no extra world mass. Source inspection found two coupled issues: `bounded_peg_iterative_tt` returns `None` on timeout at a later depth instead of preserving its last completed depth, and PEG evaluates each hidden world to maximum depth before moving to the next world. The search may spend its entire stage budget on incomplete deeper work for early worlds, leaving no common estimate across the chance distribution.

## Hypothesis

**H-M802 (search scheduling / anytime evaluation):** Round-robin iterative deepening across every one of the four frozen root finalists and every physical final-draw world can complete a common shallow horizon for the whole finalist set before spending effort on a deeper horizon. At every returned point, all candidate values use the same completed depth for all chance worlds; therefore root comparisons are horizon-consistent. Under the same 6s decision cap, treatment will produce a complete common-horizon value vector on at least six of eight states where current world-major search falls back without completing all finalists.

This changes the scheduling unit from one candidate/world subtree to the complete finalist × world matrix. It does not approximate chance probabilities, mix depths, use a learned evaluator, or change root candidate selection.

## Frozen design

1. Add the route behind an opt-in flag; keep physical world expansion, cross-world TT sharing disabled, and duplicate grouping disabled in both arms to isolate scheduling.
2. Tier 1: deterministic native fixtures compare all candidate values at each completed common horizon with the existing full-depth per-world evaluator when both reach depth three. Include duplicate faces and a blank. Inject an interruption after a completed horizon and verify the returned vector remains exactly the last common-horizon vector; reject partial-round values or mixed-depth candidates. Check legality and tile conservation.
3. Tier 2: capture eight fresh legal NWL23 one-bag states with the sustained single-tile policy on local seeds 8020001-8020008; freeze all before search, no selection or replacement.
4. Tier 3: paired current world-major control and round-robin treatment with identical 12-candidate/64-trial `equity_score_union` root stage, depth-three PEG, no sharing/grouping, same per-position RNG seed, alternating order, and 6,000ms decision cap. At most 16 calls.

## Metrics and gates

Record source/environment hashes, candidate support, common completed depth, per-candidate physical worlds and nodes, fallback/cap, wall/CPU, selected action, legality, tile conservation, and whether every reported candidate used the same depth and world set.

- Any mixed-depth candidate vector, incomplete-world mean, value parity failure, tile/legality defect, or source/environment mismatch stops the experiment.
- **Common-horizon feasibility gate:** treatment completes depth one across all four finalists and every physical draw in at least six of eight positions under the frozen cap.
- **No regressions gate:** on any pair where control and treatment both complete all candidates/worlds at depth three, exact candidate values and selected action must match; no action comparison is interpreted if horizons differ.
- A feasibility pass only authorizes a separate fresh competitive development screen. It is not a strength result. Failure to complete the common depth-one matrix means this schedule does not solve the fixed-budget bottleneck; do not raise the cap or tune on these states.

## Resource and contamination controls

Cap generation at eight games/600 seconds and evaluation at sixteen 6,000ms decisions. No Macondo, official seeds, seed replacement, reruns, outcome-driven filtering, strength analysis, or production default/champion change. Keep M797-M801 cohorts retired. Use only Mitsake source and NWL23; the source transfer is informed by state aggregation and explicit chance-outcome probability APIs, but no external code is copied.

## Reproduction

Implementation, focused Rust parity/interruption tests, source freeze, preflight, and runner commands will be recorded in the M802 disposition. Source context: `AI_Vault/experiments/M-790_confidence_stopping_source_audit.md`, M801 disposition, and `AI_Vault/references/peg1_exchangeable_draw_aggregation_2026-11-22.md`.
