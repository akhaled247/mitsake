# Preregistration: Macondo/Mitsake root work under a fixed local decision budget (2026-11-27)

## Purpose and source basis

Measure root candidate support and completed root work for pinned Macondo v0.13.9 SIMMING and the registered Mitsake Rust depth-2 path at the same per-decision time budget. This is a local cost/profile audit, not a move-quality or strength experiment. Macondo source shows its elite bot asks for up to 100 static-equity root plays (`ai/bot/elite.go` -> `BotTurnPlayer.GenerateMoves(100)`), then `Simmer` visits its active roots per iteration and Stop99 can prune roots. `CandidateStats` exposes per-root ply sample counts, but the existing CGP helper only reports `ShortDetails(4)`, so it cannot report complete realized root work. A narrow telemetry-only helper extension is required.

## Inputs and exclusions

- Use the existing 45 public predecision rows in the M794 control `turns.jsonl` profile fixture, reading board, player, scores, bag count, and rack sizes only. Reconstruct the same deterministic inventory-valid synthetic rack used by `profile_klv2_bridge_decision.py`; opponent tiles remain hidden and are sampled from the unseen pool.
- No game outcomes, actual racks, M821 positions or outcomes, new game/competition seeds, cloud, or external match. Local configured NWL23 assets remain in their authorized environment.
- Macondo source is the pinned `github.com/domino14/macondo v0.13.9` dependency. Preserve its standard SIMMING candidate generation, 5-ply minimum, one-thread setting, and Stop99. Mitsake uses Rust, `equity_score_union`, 12 candidates, 8 trials, depth 2, `depth2_inner_eval=static_equity`, one thread, and its normal deadline guard.

## Frozen budget and procedure

- Give each engine 2,500ms of internal decision time per state. Macondo receives a 2.5-second decision context; Mitsake receives its total decision deadline. Record actual measured decision wall time, deadline/fallback status, and completed work.
- Run three paired repetitions on each state. Alternate engine order by repetition and state. Use fixed deterministic internal simulation RNG streams for reproducibility; these are not game seeds. Warm each engine's local lexicon/trie before timing, consistent with the existing profiling convention.
- Macondo support count is the returned root candidate count (expected at most 100). Realized root work is the sum of each candidate's first-ply `Iterations`, with counts by candidate and ignored/pruned status. Mitsake support is the distinct candidate roots entered; realized work is `depth2_trials_full`, with fallbacks reported separately.
- Report per-engine medians and totals for wall time, root count, completed root work, work per second, and deadline/fallback rates. Do not treat Macondo 5-ply root trajectories and Mitsake 2-ply trials as identical work units; fixed decision wall is the common budget, and each engine's root-work unit is separately named. Do not compare chosen actions for quality or use outcomes to tune.

## Stops and disposition

Stop without replacement if any position fails public-state/tile-inventory parity, local asset preflight, or telemetry completeness. A helper timeout above 5 seconds is a recorded cap miss; do not retry that position. Keep every search option and default unchanged. This profile may finish the root-work reconciliation and rank an exactness-preserving cost integration, but cannot establish strength, full-game time, or promotion eligibility. Artifact: `2026-11-27-root-support-fixed-decision-budget-all45-3rep.json` plus source freeze and runner log.

## Amendment 1: synthetic rack cycle correction (before primary profile)


The initial one-state smoke showed that the shared synthetic-rack builder used nested `while` loops that filled a rack with copies of the first available preferred letter (all A on the first fixture row). Though tile-inventory-valid, that rack is pathological. The primary run therefore uses the corrected builder, which cycles through `AEINRST?BCDFGHJKLMOPQUVWXYZ` and deals at most one copy of each letter per pass until the observed rack size is reached. All other inputs and limits remain frozen. The initial all-A smoke is retained as `2026-11-27-root-support-fixed-decision-budget-smoke.json` and is excluded from inference; the corrected-rack smoke is `2026-11-27-root-support-fixed-decision-budget-smoke-rack-cycling.json`. Existing M794 timing artifacts made with the old rack builder are descriptive all-A fixture diagnostics and are not representative rack-distribution evidence.

## Amendment 2: align Macondo context start to the measured decision boundary

The corrected-rack smoke found that the wrapper created Macondo's 2.5-second context before constructing `BotTurnPlayer`, while its printed `BestPlay` timer began after construction. Move the context creation to immediately after bot setup and board recalculation, immediately before `BestPlay`, matching Mitsake's timed `choose` call. The 2.5-second context and reported internal decision wall now cover the same operation. The previous smoke artifact remains preserved but is superseded for timing; the primary profile uses the rebuilt wrapper. The replacement eligibility smoke is `2026-11-27-root-support-fixed-decision-budget-smoke-final.json`.
