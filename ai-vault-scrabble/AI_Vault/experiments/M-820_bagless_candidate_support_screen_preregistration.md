# M820 preregistration: wider root support in bagless horizon search

**Primary family:** Root candidate generation and action support. **Secondary:** Search structure/endgame solving. **Status:** register before fresh position capture, Macondo calls, or treatment outcomes. This is a local action-reference diagnostic, not a full-game competitive screen or strength/promotion test.

## Evidence and falsifiable hypothesis

M819 audited eight cached M816 positions. Six Macondo SIMMING actions were present in Mitsake's `equity_score_union` top-12 set. The two absent actions occurred exactly in the two treatment disagreements; both were included by the width-24 union. Among the six supported actions, two further treatment decisions still disagreed. This suggests candidate support is a real but incomplete contributor; n=8 is not confirmatory.

**Hypothesis:** increasing the bagless SearchAgent root-candidate limit from 12 to 24, with all other settings and the 6,000 ms decision cap fixed, will improve agreement with Macondo SIMMING decisions by at least one position in a fresh eight-state cohort, without lowering median completed search depth or increasing the number of fallback decisions. This prediction is falsified if the agreement gain is <1/8, treatment median depth is lower, or treatment has more fallbacks.

## Frozen protocol

- Capture exactly eight new legal states from one-shot local Greedy self-play seeds 8200101-8200120, using the existing M816 late-bag depletion rule. Eligible states have empty bag and combined rack size 7-10. Capture stops at eight states or 300 seconds; do not widen the seed range. These are local diagnostic seeds, not official Macondo benchmark seeds.
- Treatment: M808/M809 bagless horizon route with 24 candidates. Control: same route with 12 candidates. Both use `equity_score_union`, one worker, 16 nominal trials, exact threshold 6, rollout depth 2, and the 6,000 ms route cap. Same state and SearchAgent seed within each pair; alternate arm order by index.
- Obtain one local pinned Macondo v0.13.9 SIMMING decision per position from the already installed helper using the M816 settings (15-second decision timeout, 20-second outer timeout). This is a per-position policy reference, not a full game. Report Macondo worker configuration and do not call it an exact oracle or compute-matched comparison.
- Record every arm's action, legality/tile invariant, reference agreement, decision wall and process CPU, completed depth, nodes, fallback and candidate count. Report paired per-position results; no significance test or interim tuning.
- Integrity gates: eight states, valid M816-style game/tile invariants, one successful Macondo action per state, and all four Mitsake/Macondo actions legal. Any failure retires the one-shot cohort; no retries or replacement. No game outcomes are examined because no games are played.
- Directional diagnostic passes only if treatment has >=1 more Macondo action agreement than control, median completed depth is not lower, and treatment fallback count is not higher. Report the pass as a small exploratory signal only; it cannot select the route or support strength claims.

## Resources, source, and promotion boundary

Local Windows only; at most 20 local capture seeds / 300 seconds, 16 Mitsake decisions x 6 seconds, eight Macondo decisions x 20 seconds, and a 600-second total runner deadline. No Colab/cloud, lexicon transfer, official seed, full match, or production/default/champion change. Reimplement no Macondo code; invoke only the existing pinned local helper and retain its source/version provenance. M816/M819 positions and outputs are not reused as M820 test states or outcomes.

Freeze implementation/runtime/local assets before timing and write once under `AI_Vault/external_runs/M820/`. If the diagnostic fails, close this candidate-width treatment without tuning on M820. If it passes, a competitive-strength evaluation still requires a separately registered full-game panel after the M796 execution-host constraint is resolved; cloud use remains barred until the M815 NWL23 rights question is resolved.

## Reproduction

From `mitsake/`, use `scripts/m820_bagless_candidate_support_screen.py --preflight`, then run the same script once without `--preflight`. The runner must refuse artifact overwrite and emit capture, source freeze, progress, result, and final hash manifest.
