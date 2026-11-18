# M726 disposition: fill-to-12 support on fresh public roots

**Date:** 2026-11-17. **Status:** Integrity passed; primary diagnostic inconclusive. No strength claim, production change, or champion promotion.

## Registered claim and outcome

M726 tested whether `equity4_score8_fill12` selects a better action than the `equity_score_union` SearchAgent support at equal depth-2 compute: 192 discovery calls per arm and 128 paired independent validation worlds per selected action. The target cohort had 20 fresh public SearchAgent roots from 23 source games, balanced SearchAgent seats 10/10. All 20 roots received exactly 640 native calls (12,800 total), with 12 unique candidates in each arm, Python/Rust legal-set parity, legal support membership, finite recomputed values, immutable boards, and disjoint world/evaluator identifiers within and across roots.

Treatment-minus-control selected-action validation value was **0.000 points/root** (root bootstrap 95% CI **[0.000, 0.000]**). The selected action was identical in all 20 roots. Support overlap averaged 80%; the ordered support lists were identical on 2/20 roots. The 95th-percentile root runtime was 16.79 seconds. The frozen advancement and evidence-against criteria were both unmet, so disposition is **INCONCLUSIVE**. This is a fixed-support shallow value diagnostic, not a match-strength result.

## What the result says about the mechanism

The proposed “restore a missing twelfth candidate” mechanism was not activated: the control support contained 12 actions on all 20 eligible roots. For any root with at least 12 legal actions, both top-12 equity and top-12 score lists are individually 12 unique actions, so their union cannot contain fewer than 12. The Rust function returns that union (up to 24), after which SearchAgent applies the 12-candidate cap. M726's tested control correctly applies that cap. M724's 11-action observation came from a different root/protocol and cannot support a missing-candidate claim for M726's eligible roots.

Although treatment often changed two or more support members, the discovery winner stayed the same on every target root; independent validation therefore produced exact zero deltas. This suggests the tested fill policy adds no decision value under these roots and this depth-2 evaluator, but 20 roots do not establish that the policies are generally equivalent. Do not repeat the fill-to-12 hypothesis unchanged. A future candidate-generation experiment needs a distinct causal mechanism and a test distribution where its support change can alter the chosen action.

## Protocol correction and one-shot provenance

The first seed-free fixture frame, 7260001-7260020, was retired after the implementation incorrectly treated the raw score/equity union as already capped to 12. It failed before any native value call. Amendment 01 documented the return-width/cap contract and retired that entire frame. The corrected implementation passed on a fresh fixture root from 7260101-7260120: seed 7260102, 219 legal actions, exact 640 calls, 10.69 seconds, 11.3 MiB peak worker RSS, no persisted values. Tier1 passed 8 focused tests. Source freeze SHA-256: `80626d47a86e2b0d8a2d1bb5c70517d304bf1ac9c4585459a29c806789b4add6`.

Target frame 7260201-7260500 was reserved only after runtime/Tier1/freeze. The collector captured 20 roots from seeds 7260201-7260223. Every seed in the target frame is now retired: 7260201-7260223 used; 7260224-7260500 unused and retired. No replacements, extensions, or re-use are allowed.

## Reproduction and artifact map

Run from `mitsake/` with the frozen `.venv` Python executable:

```powershell
.venv\Scripts\python.exe -m pytest tests\test_m726_fill12_support.py -q
.venv\Scripts\python.exe scripts\m726_tier1.py
.venv\Scripts\python.exe scripts\m726_runtime_probe.py
.venv\Scripts\python.exe scripts\m726_freeze.py
.venv\Scripts\python.exe scripts\m726_reserve_seeds.py
.venv\Scripts\python.exe scripts\m726_collect_roots.py
.venv\Scripts\python.exe scripts\m726_run.py
.venv\Scripts\python.exe scripts\m726_analyze.py
```

The above commands are historical reproduction order; the existing one-shot artifacts must not be overwritten or rerun. See `M-726_retry1_runtime_probe.json`, `M-726_tier1_validation.json`, `M-726_implementation_freeze.json`, `M-726_seed_reservation.json`, `M-726_target_cohort.json`, `M-726_target_results.json`, `M-726_target_rows.jsonl`, and `M-726_target_analysis.json`. The pre-value failure is preserved as `M-726_runtime_probe.json`; amendment 01 and the seed disposition record its retirement. No M724/M725 data, roots, or target seeds were reused.

No default, champion, or EX-182 setting changed. M727 must use a different primary family from Root candidate generation/action support.
