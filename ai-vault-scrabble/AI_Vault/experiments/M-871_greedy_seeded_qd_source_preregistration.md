# M871 preregistration: Greedy-seeded QD policy source search

**Registered:** 2026-11-22. **Primary family:** Root candidate generation/action support. **Secondary:** empirical policy behavior/runtime. **Family streak:** this is the second consecutive substantive Root-family experiment after M869; M872 must rotate to a different primary family.

## Hypothesis and mechanism

M869's eight phase-conditioned programs yielded no eligible roots in 32 games, while Greedy control yielded two. M871 tests whether explicitly seeding the QD policy archive with the exact viable Greedy rule, then applying a structural late-phase mutation to that rule, can produce broader held-out eligible descriptor coverage than Greedy alone at equal held-out game counts.

The causal change is protected source support: the exact Greedy decision rule becomes an archived parent, and each offspring preserves Greedy choices above a public bag threshold while switching to a frozen alternate move ranker below it. The archive cannot become empty when a Greedy bootstrap root is observed. M869 seeds/states/events are not reused.

This is a source-generation diagnostic. No move quality, regret, match strength, or production default is tested.

## Programs and operations

- `G`: exact current `GreedyAgent` behavior (maximum move score, then the existing leave-value/tie ordering and fallback). Tests must establish action parity with the production Greedy rule on fresh public views.
- Eight deterministic structural offspring: switch from exact Greedy to a weighted public-view ranker at each bag threshold in `(7,14,21,28)`, crossed with two frozen late policies: tile-throughput weights `(2,6,0,0)` or score/leave/defense weights `(4,0,3,-3)`. Four rank features and normalizations are exactly those frozen in M869 amendment02. The switch depends only on public bag count; the chooser receives `PublicView` and a program only.
- Bootstrap archive: one Greedy game on each of 64 fresh discovery seeds. Archive the first eligible root descriptor per game for G.
- Offspring phase: each of the eight programs receives four fresh discovery seeds. A Greedy control plays the same four initial shuffle seeds.
- For each `(program, descriptor)`, estimate descriptor-hit probability as the Jeffreys posterior mean `(hits + 0.5)/(assigned_seeds + 1)`, with one Bernoulli observation per game (first eligible root only). Store the program with the largest mean per cell; ties prefer G, then lexicographic program ID. Keep G as a protected source parent even where another policy wins the cell.
- Treatment held-out repertoire is the per-cell elite list sorted by descriptor, assigned round-robin to 64 held-out seed identities. The same Greedy control plays every held-out seed.

## Descriptor and endpoints

Use M869's corrected descriptor: bag 1/2, hidden-world band 2-8 or 9-32, legal-play band 12-32 / 33-64 / 65-120. Omit board occupancy, which is invariant. Derive a maximum support of nine cells; no gate can exceed nine.

Primary endpoint: parity-common descriptor cells on held-out seeds (identical initial shuffle seed for treatment/control).

**Advance gate:** treatment has at least 3 parity-common cells and at least 1 more than control. This is feasible under the nine-cell bound. If Greedy bootstrap yields no eligible descriptor in 64 seeds, stop with `BOOTSTRAP_EMPTY`; do not run offspring or held-out. If fewer than two distinct policy programs survive the discovery archive (including G), stop with `OFFSPRING_ARCHIVE_EMPTY`; do not run held-out. Otherwise execute the frozen held-out block once.

Falsification: a complete held-out comparison that fails the gate rejects this Greedy-seeded structural mutation/budget. Bootstrap-empty is a source-feasibility outcome and leaves the offspring hypothesis untested. No post-outcome retuning, additional seeds, or replay.

## Seeds, split, compute, and stop

- Bootstrap: 8711001-8711064 (64 Greedy games).
- Mutations and paired Greedy controls: 8711065-8711096 (32 paired seed identities / 64 games).
- Held-out: 8711097-8711160 (64 paired identities / 128 games).
- Total maximum: 256 full games. 900-second wall cap; one-shot, journal each arm immediately, no resume.
- Before execution, exact token and interval collision audit against `docs/plan/benchmark-seeds.md` and `EXPERIMENT_REGISTRY.md`. These are local NWL23 seeds, not official Macondo seeds. Any invoked seed retires the full registered range on stop.
- Set `SCRABBLE_ENGINE=python`, `SCRABBLE_NATIVE=0`. Freeze policy code, tests, imported implementation closure, lexicon, and commands before focused tests. Any test/hash failure stops; no repair/replay under these labels.
- Event rows may contain only seed, stage/policy ID, completion, eligibility, and descriptor. Persist the archive program metadata and hit counts in result JSON. Never persist boards, racks, histories, actions, values, or tile order.

## Tiered evaluation

1. Correctness: Greedy action parity, legal program outputs, tile conservation, deterministic replay, descriptor support and archive posterior/tie rules.
2. Mechanism: bootstrap nonempty and offspring add archived programs under the frozen discovery budget. Discovery data select candidates only.
3. Exploratory confirmation: one held-out equal-game comparison and frozen coverage gate.
4. No independent strength confirmation in M871. Any successor requires a new slate; because this reaches a two-Root streak, M872 must use another family.

## Known risks

Greedy produced only 2 hits in M869's 32 control games; the rate is uncertain. A 64-game bootstrap can still be empty. First-root descriptors are coarse and do not imply strategic value. Jeffreys mean handles unequal per-policy sample counts but does not make small samples precise. A treatment pass is only a source-coverage steppingstone and must be followed by a new exact decision-quality test before claiming usefulness.

## Reproduction and promotion

Exact hashes, run commands, runtime, source versions, and output schema will be in the source freeze. Archive/champion remains `champion-guarded-legacy-depth1`; defaults untouched. M872 must rotate family after any M871 disposition.

## Amendment 06 — v01 pretest stop and fresh-label correctness repair

**Registered before any v02 source edit, focused test, or game execution: 2026-11-22.** This is a protocol/correctness repair for the already registered M871 hypothesis, permitted under the Research Diversity Policy's correctness-repair exception. It does not change the primary family, source hypothesis, policy set, descriptor, scoring, archive rule, endpoints, gates, budgets, or analysis.

M871 source freeze v01 is preserved. Its focused suite stopped before any game seed because the deterministic replay fixture passed one excess positional argument to `_play_program`. The full old block **8711001-8711160 is retired**; zero game labels were invoked. The corrected test calls the helper with its frozen five-argument signature. No v01 labels, source, or results are reused.

Fresh block: bootstrap **8712001-8712064**; mutation/control **8712065-8712096**; held-out **8712097-8712160**. The exact-token and interval audit against `docs/plan/benchmark-seeds.md` and `ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md` returned zero overlaps for 8712001-8712160 (audit run before this amendment was appended). The original 900-second cap and maximum 256 games remain in force. v02 source hashes and exact commands must be frozen before tests. The same one-shot fail-closed sequence applies: focused tests once, then the runner once only if all tests and hashes pass. Any failure retires the entire fresh block; no repair/replay under these labels.

Classification of v01 remains test-harness invocation defect; no algorithm evidence. This repair does not reset or advance the substantive-family streak. M872 still must rotate away from Root if M871 reaches its algorithm test.
