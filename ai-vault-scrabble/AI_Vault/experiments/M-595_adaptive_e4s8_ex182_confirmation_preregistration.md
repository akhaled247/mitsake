# M595 preregistration: adaptive E4+S8 on official EX-182 court

**Date:** 2026-11-14. **Class:** fresh official rung-13 confirmation package test.

## Hypothesis

The candidate-aware E4+S8 package (`equity4_score8_budget96`) may clear the official NWL23 Macondo simming rung-13 court after its absolute spread looked promising in M594?s exploration setup. M594 is discovery data only; no M595 seeds or outcomes have been inspected. The candidate is frozen before collection.

## Court and paired control

Run 20 games per arm on the fresh paired NWL23 seeds 20270233?20270252 against the pinned Macondo v0.13.9 SIMMING_BOT. Control is official EX-182 `equity_score_union`; treatment replaces only the root pool/allocation mechanism with adaptive E4+S8. Both use Rust depth 2, 1200ms rollout cap, 12 configured candidates, 8 base requested trials, max-score inner reply, legacy rollout utility/transition, uniform rack model/allocation, spread objective, exact-endgame threshold 6, existing score-sacrifice guard, warmup, one Macondo thread, and the same opponent/time settings. No total-decision cap, reserve, or cooperative-movegen override is added; this preserves the frozen EX-182 court. Treatment?s algorithm sets effective trials/root to ceil(96/N), bounded by the same 1200ms rollout cap.

The commands, all source/helper/lexicon/model hashes, and environments are frozen in `M-595_implementation_freeze.json`. Run control then treatment sequentially; 4-hour combined wall cap. No retries/replacements.

## Primary court gate

The treatment clears the official rung only if its 20-game panel has mean spread >=+8 and the panel artifact?s 95% spread-CI lower bound >0. The gate applies to this exact EX-182 court only. The paired treatment-minus-control spread and CI are reported as a comparative diagnostic, not substituted for or used to modify the official gate. Report W/D/L, score rate, actual depth-2 work, decision times, helper/timing integrity, and both arms? artifacts.

## Integrity and interpretation

Require 20 terminal games per arm, exact seed coverage, zero truncations/helper failures/illegal actions, matching frozen inputs and court settings, and total wall <=4h. The historical EX-182 court limits the rollout search to 1200ms; report observed full decision and root-generation times. If any run fails the preregistered integrity gate, do not make a promotion claim and retire the seed block. No tuning or source edits after freeze. A pass can establish rung-gate evidence; it does not automatically change production defaults or champion registry.

## Reproduction

Frozen commands and artifacts are listed in `M-595_implementation_freeze.json`; use the preregistered court analyzer only after both panels finish and hashes pass.
