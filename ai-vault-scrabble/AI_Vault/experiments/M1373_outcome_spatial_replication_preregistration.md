# M1373 — outcome-conditioned spatial value supervision

Registered before generating data or fitting either model. This is a local predictive development screen, not an engine-strength or adoption test.

## Rationale and question

M1243's small 2-layer spatial transformer showed a positive 1.163% held-out WDL log-loss point improvement from next-action square supervision, but its 400-game cluster interval crossed zero. M1360's linear TD screen used only 120 training games and a sparse position target and is not evidence against a dense spatial model. Recent independent Macondo research reports a large gain after adding per-square next-action heads, including heads conditioned on eventual winner, in a much larger transformer and corpus. M1373 tests the specific outcome-conditioned supervision package on Mitsake's compact CPU model and fresh local self-play. No Macondo code, model weights, or restricted data are used.

Question: do two additional per-square heads, predicting next-opponent action squares only in games ultimately won by that opponent and next-self action squares only in games ultimately won by the actor, improve held-out WDL prediction over the same model trained with only unconditional action-square heads?

## Frozen procedure

- Use the existing local NWL23 M1122 native top-2/top-4/top-8 self-play generator and its deterministic per-game mixture. The M1373 implementation, generator, generator core, evaluator, test, and local lexicon hashes must be recorded before generating the smoke or any partition.
- Dataset seed blocks are disjoint and reserved for this experiment only: smoke `137399999`; train `137310000–137317999` (8,000 games); validation `137320000–137320999` (1,000); heldout `137330000–137330999` (1,000). Keep every game and all its positions in one partition. NWL23 and all rack/board traces remain local.
- Three arms use the same 2-layer, width-64, 4-head square/tile transformer, initialization seed `137300001`, 12 epochs, AdamW `3e-4`, batch 128, CPU, and WDL cross-entropy: WDL-only control; unconditional two-head baseline (M1243's supervision); and four-head candidate. The candidate adds next-opponent/next-self square heads conditioned on which side ultimately wins. The unconditional baseline weights each square-BCE loss by 0.15. The candidate weights each of four losses by 0.075, keeping total auxiliary weight 0.30. Conditional masks use only actor-relative final WDL and whether the corresponding next action exists. Primary comparison is candidate vs unconditional baseline; WDL-only is secondary. No architecture or threshold tuning on validation or heldout.
- Freeze both model hashes and validation metrics before the heldout file is opened. Heldout comparison is paired by independent game seed, with a 20,000-replicate percentile bootstrap and seed `137300002`.

## Advance rule and limits

The primary metric is heldout per-game mean WDL log-loss reduction (unconditional baseline minus candidate). Advance only if relative improvement is at least 1% and the paired game-bootstrap 95% CI lower bound is greater than zero. Report accuracy, classes, cluster count, per-game differences, CPU latency, model size, and actual training/data-generation time. Any missing/incomplete game, seed overlap, illegal transition, non-finite value, model hash mismatch, or incomplete heldout row stops inference.

A pass permits a new, separately registered root-action transfer test. It does not establish stronger play and does not authorize production integration or champion promotion. A miss closes this candidate package. No official benchmark seeds or external match games are used.

## Primary research

Del Solar, “From 52% to 58%: A Transformer Static Evaluator That Plays Like a 2-Ply Sim” (2026-10-18), https://www.cesardelsolar.com/posts/2026-10-18-transformer-scrabble/ . The reported spatial-head results and failure modes motivate the target; the published model and weights are not reused.
