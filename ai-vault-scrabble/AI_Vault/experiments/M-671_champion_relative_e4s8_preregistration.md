# M671 preregistration: adaptive E4+S8 versus production champion

**Status:** preregistered before M671 seed reservation, implementation freeze, panels, or outcome access. No production code/default change is authorized.

**Primary family:** Root candidate generation and action support (family streak 1 after M670 Search/endgame). **Secondary family:** Compute allocation. The treatment's candidate support and trial-allocation settings form one previously rung-cleared package; this test does not tune or ablate it.

## Hypothesis and scope

At a common 1,200ms maximum Mitsake decision budget against NWL23 Macondo v0.13.9 `SIMMING_BOT`, the E4+S8 settings (`equity4_score8_budget96`) as implemented in the current checkout improve game spread over the registered production champion settings (`equity`, 6 candidates, 4 trials, depth 1). The primary claim is relative to this exact champion configuration and frozen current implementation only.

This is an exploration-lane champion-relative adoption diagnostic. It is **not** formal EX-182 because the control differs from frozen `equity_score_union`. M595's absolute EX-182 rung-clear record and M596's inconclusive comparison to `equity_score_union` remain separate and will not be pooled. A pass permits documented adoption review only; it does not automatically change defaults/champion or claim a new official EX-182 result.

## Source-history limitation

The `agents.py` and Macondo panel-runner hashes in the M595/M596 freezes do not match the current checkout, and Git contains no historical blob matching those hashes. M671 therefore freezes and audits the current source before execution. The candidate settings and relevant current mechanism are:

- Root pool: merge the top four equity plays with the top eight score plays, deduplicate by stable candidate identity, then rank by equity.
- Treatment: 12 configured candidates, 8 base trials, `rollout_depth=2`, 1,200ms rollout cap, pool `equity4_score8_budget96`; the adaptive rule targets 96 requested root trials across the resulting pool.
- Control: production champion settings, 6 candidates, 4 trials, `rollout_depth=1`, pool `equity`; defaults otherwise as recorded in `CHAMPION_REGISTRY.md`.

Both arms use Rust, NWL23, Macondo v0.13.9 `SIMMING_BOT`, score-based reply (`max_score`), legacy rollout utility, uniform rack model, spread objective where applicable, exact empty-bag threshold 6, and the existing score-sacrifice guard. Both receive the same maximum 1,200ms per-decision rollout budget and identical opponent/helper settings. Do not alter either arm after freeze. Report actual elapsed/search work and any overruns; a common maximum clock does not imply identical realized compute.

## Staged procedure and fresh seeds

1. Freeze current implementation, runner, dependencies, lexicon, Macondo runtime/helper/model, configs, outputs, and analyzer. Audit both arm constructors/configs against this preregistration. Pass the registered focused correctness/parity and native release-build gates before panel execution.
2. Reserve five fresh paired NWL23 seeds **20296128-20296132** for a screen. Run five games per arm, same seed and seat assignment within each pair; control then treatment, sequentially, with outputs withheld from the scorer until both finish. Two-hour combined wall cap.
3. The screen is a futility check, not a significance or strength test. Stop and retire the cohort if all five paired treatment games lose and mean treatment-minus-control spread is <= -40. Otherwise proceed to the conditional confirmation. Do not inspect intermediate scores or adapt the candidate/configuration.
4. Conditionally reserve **20296133-20296152** before collection for 20 fresh paired confirmation games per arm. The confirmation may start only if the screen integrity gate passes and its registered futility condition does not fire. Four-hour combined wall cap. No retries, replacements, pooling, or seed reuse.

These are fresh competitive seed groups following M667's retired block 20296048-20296127. Do not use any M595/M596/M598/M599 games or outcomes as M671 inputs. Seed IDs are shared between arms by pair; all seeds retire after any collection attempt, including a launch failure.

## Integrity, metrics, and decision gates

Require complete terminal coverage for every assigned seed in both arms, exact seed and config match, no illegal moves, no helper/process errors, no unexplained truncation, frozen-hash match, and all output files closed before analysis. Any failure invalidates paired inference and retires the block. The screen is analyzed only for integrity, per-pair differences, the preregistered futility rule, actual compute, and whether to continue.

The sole confirmation primary is paired game spread `E4S8 - champion` over 20 seed pairs, with two-sided paired t 95% CI (df=19). Relative adoption evidence requires mean >= **+8 spread points** and CI lower endpoint **> 0**. If the CI upper endpoint is <0, record evidence against the tested implementation. All other outcomes are inconclusive. No pooling with prior tests; no subgroup or opponent-policy claim from this one Macondo configuration.

The unchanged formal rung-13 gate remains the EX-182 `equity_score_union` court. M671's champion control cannot substitute for that court. No default/champion change without the repository's adoption review and applicable promotion gate.

## Resource and stop limits

Five-game screen <=2 hours; conditional 20-game confirmation <=4 hours; total M671 effort <=8 hours. The first cap hit stops that stage as incomplete with no partial-strength inference. Keep control/treatment sequential and do not run simultaneous searches. Preserve full logs, per-game outcomes, per-decision runtime/search counters, and hashes. No post-hoc clock, seed, sample, threshold, or candidate changes.

## External research and transfer

This is a measured adoption comparison, so no algorithm is imported. Prior source-level study of imperfect-information search is recorded in `M-670_post_disposition_three_family_slate.md`; ISMCTS evidence is not used to justify this candidate's strength. No Macondo/Quackle code or data are copied into Mitsake.

## Source artifacts and activation

Before seed reservation, add `M-671_implementation_freeze.json` with current source/runtime hashes and the exact two arm configurations, followed by `M-671_seed_reservation.md` and the append-only shared seed-ledger entry. Freeze screen/confirmation commands and analyzer. Do not launch until the freeze verifies and focused correctness/release gates pass.
