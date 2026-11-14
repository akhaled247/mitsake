# M600 divergence audit: preserve union roots while filling rollout time

**Date:** 2026-11-14. This is a pre-implementation hypothesis memo; M600 seeds are reserved but no panel outcomes exist.

## Evidence and unresolved split

M597 showed balanced deadline-fill can materially increase work over fixed E4+S8. M598's fresh 20-pair simming comparison was positive but inconclusive (+32.4, t95 [-39.57,+104.37]); M599's five-pair level5-prob screen was -17 descriptively. The compact E4+S8 set therefore has no established relative gain. A separate observation is that the current union arm often spends less than the configured rollout limit, though this varies by state and the cap-fill runs showed one accounted in-flight fallback per cap-hit decision.

## Independent sequential perspectives

### A. First-principles theorist

At the root, the candidate set defines which actions are considered; trial allocation defines how precisely their uncertain values are estimated. M598/M599 do not identify which component explains the inconsistent spread estimates. A useful minimal comparison keeps the current union root list and ordering fixed, changing only whether complete balanced trial rounds continue until the existing deadline.

### B. Adversarial critic

Cap-fill may reduce uncertainty in the wrong way: equal samples per root can spend most compute on weak actions, while current fixed trials may already resolve the best move. The treatment must demonstrate actual full-trial throughput, balanced visitation, and a lack of an obvious five-pair loss. A positive screen mean is not strength evidence.

### C. Cross-domain researcher

Anytime best-arm identification motivates deadline-driven work, but confidence-based elimination was not adopted because Scrabble reply values share hidden-rack/draw structure and the available confidence bounds are not calibrated. M600 transfers only the robust systems idea of completing balanced rounds while time remains; it does not borrow a best-arm guarantee.

### D. Algorithm inventor

Create `equity_score_union_capfill`: use exactly the existing union candidate ranker and return order, then perform one full trial per root per round until the same 1200ms rollout cap. Track actual counts, use them as the only equity denominators, preserve the final legal incumbent, and stop before starting another root after the deadline. The same one in-flight trial exception used in M597 applies.

### E. Experimental scientist

Use fresh five-pair seeds 20270303-20270307 with union as the paired control on exact EX-182 against pinned Macondo v0.13.9 simming. Verify identical Python/Rust root IDs and order on the same states before collection. Register throughput gates of at least +20% completed full trials/search decision, at least +15% mean rollout time, and median per-record visit-count range <=1. Outcomes are only a harmfulness screen; no significance or promotion claim.

### F. Performance engineer

The cap-fill loop already exists for the compact pool. Reuse its actual-visit accounting and native deadline checks, but generalize eligibility to the union alias without routing other experimental allocators through it. Record per-root counts, cap hits, full/fallback calls, native call time, rollout elapsed time, and full decision wall so extra compute is visible.

## Selection and disagreement

Selected candidate: union-root balanced cap-fill. It addresses the possible underused-time mechanism while retaining the root coverage associated with the current control. The critic's concern remains open: more trials may not improve move selection even with broader roots. M600 first tests whether the allocator actually spends additional work under this larger pool; only then can a separate fresh strength confirm be considered.

## Falsification

Stop the mechanism branch if any registered compute/balance gate fails. Stop for obvious harm if cap-fill loses all five paired games and its mean paired spread is <= -40. Passing these screens authorizes no default change and supplies no strength evidence.
