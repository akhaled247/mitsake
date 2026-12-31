# Critic Post-Halt Review: Phase 1 Manuscript/Repro and Phase 2 Options/O1 (2026-12-31)

**Reviewer role:** independent Critic (read-only on Development artifacts; this
file is Critic-owned). **Boundaries enforced:** Option H Phase 1 halted; no M2b
Steps 1-2, no M3, no Phase 2/RL, no old-tree execution, no paid inference/new
dependencies/GPU, Track A local-only policy. No execution of O1 occurred.

## 1. Phase 1 negative-results manuscript + reproducibility package

**Verdict: REVISE.**

Independent checks performed (read-only):

- Recomputed SHA-256 for all 15 artifacts listed in
  `reproducibility/README.md`: **15/15 match** (including
  `m1_labels.npz` `5d682a4b...`, `M1_MANIFEST.json` `ec1ddda4...`,
  `M2_RESULTS.json` `e5955f85...`, `M2B_D3.json` `99eb74d8...`).
- `M1_PANEL_POSTMORTEM.json`: 18 panels = 11 gated + 7 dev; MDE formula
  `2.80*SD/sqrt(n)` holds for every panel; control MP 0.3469-0.4469; 3 harm
  (A106, A107, E03) and 15 both-CI-crossing null panels confirmed.
- `m1_labels.npz`: shape/content audit previously verified (12,000 positions,
  K mean 15.905, one pass per position, exchange present in all 10,438
  bag>=7 positions, masks/grids/split-disjointness; 20,000 unique seeds).
- Recomputed M2 selected-model test metrics from saved weights + npz:
  MAE 20.05999, RMSE 25.90990, NDCG@5 0.7323488, top-1 0.1900338; tuned
  baseline 0.7301316 / 0.1942568; all four game-clustered CIs reproduce
  exactly; WH Brier 0.024195 vs 0.124743, slope 1.030627; latency 14.909 us
  batch-1 / 1.681 us batch-16; addendum classical-feature ridge weights and
  metrics verified (MAE 70.065, RMSE 95.762, NDCG 0.728693, top-1 0.195101).
- Recomputed M2b D3 from JSON rows: 33/150 split-half top-1 agreement = 0.22;
  mean regret gain +23.9775; position-bootstrap CI matches [20.09, 28.08];
  GO=false under both-required predeclared threshold.

Required fixes before PASS:

1. **Unit error in Abstract (blocking):** "observed minimum detectable effects
   of ~0.09 win-rate points" is wrong by 100x: 0.09 MP is ~9 percentage points
   of win rate. Use "~0.09 match-point (win-rate fraction; ~9 percentage
   points)".
2. **M2 baseline/scale transparency (blocking):** Abstract/Sec 3.3 present MAE
   70.1 -> 20.1 "vs a classical-feature ridge" without stating that the
   preregistered M2 MAE/RMSE comparator was the SPSA ranking score (scale
   caveat; MAE ~71 was train-mean scale), and that the 70.07 classical-feature
   ridge is a descriptive post-hoc addendum. State that M2 failed on NDCG@5,
   top-1, and batch-1 latency; the win head passes Brier/calibration but does
   not improve ranking.
3. **Restricted-derived-data disclosure (blocking):** `m1_labels.npz` includes
   KLV2-derived leave/equity features (`leave_value/20`, `leave_after/20`,
   `equity/50`) under Track A local use. The phrase "no restricted bytes are
   redistributed" is literally true for byte-file copies, but the package must
   state explicitly that the committed dataset contains KLV2-derived feature
   values and is local-only/not cleared for public release; do not imply the
   dataset contains no restricted-derived content.
4. **Reproducibility of the 18-panel post-mortem (blocking):**
   `reproducibility/README.md` and `tools/m1_panels.py` rely on local temp panel
   dirs (not in the repo) for the 7 dev panels even though repo copies exist in
   `docs/research/discovery/` (E01/E02/E03/O02/E04/S02/G01 artifacts).
   Make the post-mortem reproducible from committed repo artifacts (prefer repo
   copies; add `repo_copy` mappings), then regenerate `M1_PANEL_POSTMORTEM.json`
   and update README hashes. Document temp corpus provenance as secondary.

5. **Hardware wording (blocking claim accuracy):** Abstract says "low-end
   CPU"; the whitepaper §7.3 target is a mid-tier Ryzen 7 PRO 8840HS and
   explicitly says to test a named lower-end CPU before any low-end claim.
   Replace with "CPU-only mid-tier host (Ryzen 7 PRO 8840HS)" or equivalent;
   reserve "low-end/compact" for the tiny learned evaluator.
6. **Deeper-search description:** M0 pilot arm B differed in depth (1→2),
   candidates (6→12), and trials (4→8); call it deeper/wider classical search,
   not "search depth" alone.

Minor: clarify in Sec 3.1 that 6 tiered-era promotions = 5 completed + RECOVERY-112
aborted, plus 6 pre-tiered gated verdicts (M1 report wording); label the
+0.29/position rescue number as a positive-diff-only upper-bound estimate.

## 2. Phase 2 options memo and O1 preregistration

**Verdict: REVISE; O1-first ranking not accepted as stated.**

Required fixes:

1. **Prior-evidence contradiction:** Memo O1 says sequential halving/adaptive
   allocation "was never screened head-to-head at matched total simulations."
   Repo evidence contradicts this:
   - M-749: paired sequential halving at equal 192 evaluations on 240 synthetic
     cases; small favorable regret deltas but **advancement failed** practical
     threshold; no Scrabble inference.
   - M-758: parallel paired-allocation screen invalid compute match
     (descriptive only).
   - M-759: fixed-root parallel allocation, equal 12-root/96-eval support;
     mixed underpowered (+22 mean from +72/-28) and no promotion.
   - `docs/research/discovery/RECONSIDERATION_2026-12-27_M1479_M1483.md` item 4
     explicitly rejects adaptive/sequential-halving allocation with CRN as an
     immediate seed route (M1481 equal-work two-stage allocation selected worse
     held-out reference value -0.356 at 3/48 changes).
   Memo/prereg must cite this prior evidence and record the material difference
   (new court/utility/labels, full 12-candidate depth-2, etc.) before any retest.
   O2 posterior-racks likewise omits extensive prior negative/inconclusive
   posterior evidence (same reconsideration item 2; M478/M484, M1390/M1421,
   EX-243/244/257-259); add an evidence matrix for O1/O2/O3.
2. **Missing highest-EV candidate:** Memo "rules in" deeper classical search
   (M0 pilot: depth-2/cand12/trials8 vs depth-1: +10.83 spread, +0.15 MP,
   n=100, descriptive) but does not list direct powered confirmation of this
   deeper classical configuration as an option. Add and rank an option for a
   preregistered powered H2H confirmation (e.g., 249 clusters at 1s for +10
   spread from M0 SD, ~1.1 core-h estimate) versus O1-O3; justify its ranking.
3. **O1 screen power:** The 120-root x 16-world static-continuation screen
   reuses the M1-audited Tier-1 protocol whose +2.0 gate had ~20-25% null pass
   probability. Predeclare power/false-promotion calculation (or stronger
   design) and account for the known winner's-curse risk.
4. **Seed reuse:** O1 root seeds `1876000001-1876000300` are not fresh:
   `tools/m0_probes.py` used game seeds starting `1876000001` for the M0
   feature probe. Choose/record unused local seeds (and verify eval-world
   seeds unused).
5. Clarify gate labels ("MEME" -> minimum meaningful effect) and that panel
   sizing is recomputed from screen paired SD.

**Boundary note:** Options memo correctly proposes no execution while halted;
no M2b/M3/Phase 2/RL/old-tree execution was observed. O1 arms A/B/C instantiate
successfully (spot check: both A and B used 96 simulations on one root; skip
halving saved wall time). O1 prereg execution remains blocked pending REVISE.

## Final disposition (after Development commit beb019f6)

- **Phase 1 manuscript + reproducibility package: PASS.** All 15 README
  SHA-256 hashes verified; README now explicitly discloses that
  `m1_labels.npz` contains KLV2-derived leave/equity features (Track A
  local-only, not cleared for public release); `M1_PANEL_POSTMORTEM.json`
  regenerates byte-identically from the clean repo with
  `M1_PANEL_TEMP_ROOT` unset (chunk counts null; original temp counts
  preserved only in an unhashed README provenance note); all 18 panel
  summaries match committed discovery copies; all previous numeric,
  CI, budget, leakage, seed, and claim checks remain verified.
  Non-blocking doc note: README still says repo copies exist for the 11
  gated panels only; update later to say all 18 use committed discovery
  copies (no temp dependence for summary data).
- **Options memo + O1 allocation prereg: PASS** (O0 deeper-classical
  confirmation ranked first; O1 held behind O0; material difference and
  power/false-promotion rule verified). O1/O0 execution remains held:
  O0 preregistration has not yet been submitted for Critic PASS.

## O0 preregistration gate (Development commit dce202a7)

- **O0 deeper-classical confirmation preregistration: PASS.**
  Arms frozen (B depth-2/cand12/trials8 vs A champion depth-1/cand6/trials4,
  identical 1000 ms deadline/100 ms reserve/guard; flags/configs only, no
  engine changes); 250 clusters x 2 seat-swapped games, common-deal CRN-lite
  coupling documented; primary paired cluster spread with predeclared
  CI-lower>0 promotion rule and fixed sample (MDE ~+10 at pilot SD 56.3);
  MP secondary (not gated); overrun >1 ms fails clock gate; exclusions and
  stop rules predeclared; budget cap 2.0 core-h / 60 wall-min with metered
  process_time+wall; explicit post-PASS path (separate Macondo-anchor panel +
  adoption authority; no H2H strength claim) and FAIL closure.
- Seed allocation acceptable: official block 20304557-20304806 (250 seeds)
  reserved in docs/plan/benchmark-seeds.md under M1487 as
  RESERVED_NOT_INVOKED before invocation; next unused now 20304807; no
  collision with old-tree nodes or other reserved blocks; no reassignment
  needed. No M2b/M3/Phase2/RL or old-tree involvement.
- O0 execution is authorized only after the runner/flags implementation is
  written and submitted for Critic verification before invoking the reserved
  block; results/report then require Critic PASS. O1 remains held behind O0.

## O0 runner implementation gate (commit 64d54abc)

- **O0 panel runner implementation: PASS.** File
  `docs/research/architecture/tools/o0_panel.py` sha256
  `e34a2966c4cd7991e9aa0a18c113927dd304a860d8f5e18b797cc11b3e730d92`;
  arms/coupling/clock match prereg; 20,000 cluster bootstrap (seed
  1881100001); wave-25 stop rules (overrun>1ms, invalid>2%, CPU>2 core-h,
  wall>60min, projection, partial JSON with stopped_reason/cadence);
  official mode requires exactly `--seed-start 20304557 --clusters 250`;
  `--smoke` capped <=4 and rejects overlap with reserved block. Reserved
  block untouched; exact frozen invocation authorized. Results/report
  require Critic PASS before any promotion/default or O1 execution.

## O0 panel results gate (Development commit c1af1bfe)

- **O0 gate verdict: FAIL (confirmed). Report accuracy: PASS.** Independently
  recomputed from O0_RESULTS.json rows: 250/250 valid, seeds contiguous
  20304557-20304806, max overrun 0.0 ms, stopped_reason null; paired spread
  B-A mean +3.532, SD 55.168, clustered 20,000-resample CI [-3.352, +10.460]
  (reproduced exactly with seed 1881100001); MP mean +0.070, SD 0.6417,
  CI [-0.010, +0.150]; CPU worker sum 3881.59 s = 1.078 core-h (<2 cap);
  wall 563.25 s (<60 min). Primary promotion rule CI-lower>0 fails;
  no promotion/default/strength claim. Ledger row 20304557-20304806
  transitioned to INVOKED_RETIRED; next official seed 20304807.
- Deeper-classical direction closes per O0 prereg. O1 allocation screen
  prereg was already PASSed (material difference accepted); next permitted
  step is O1 runner implementation gate (<=1 core-h screen; no panel until
  screen promotes and a separate panel prereg/signed budget earns PASS).

## O1 screen runner implementation gate (commit 29b8b9b0)

- **O1 screen runner implementation: PASS.** File
  `docs/research/architecture/tools/o1_screen.py` sha256
  `bc4a2e2f58da97afd89435674efd8958ba2fd84395da3e58bb007be10544782a`.
  Arms A/B/C and flags match prereg; roots 1880000001-300 (first 240 valid,
  plies cycling 3..13, bag>=20, opp rack>0, >=2 guard-feasible top-six);
  16 common eval worlds 1880100001+idx*16+w; terminal static-continuation
  spread/MP; 20,000 cluster-bootstrap seed 1880200001; promotion/prune logic
  matches CI-lower>=+2.0, B-C>0, B-A MP>0; official guard requires roots==240;
  smoke caps <=4 and uses disjoint local bands; wave-40 stop on any
  overrun>0 (exact 0ms clock gate), 1 core-h cap/projection, partial JSON;
  clock_gate_pass recorded and forbids promotion; parent prefilter CPU
  metered separately. Exact frozen invocation authorized; no O1 panel
  without separate prereg + signed budget + Critic PASS.

## O1 screen attempt-1 pre-run halt + amendment 1 (commit 8a2ac012)

- **Attempt 1 halt confirmed; root-band amendment PASS.** Frozen invocation
  exited 1 in parent prefilter (154 valid roots in 1880000001-1880000300),
  before worker pool/any arm choice/eval world/result file; no outcomes
  observed, so not a negative screen result and no outcome-dependent reuse.
- Amendment accepted: extend root scan only to first 240 valid in
  1880000001-1880000600; all arms/eval communities/bootstrap/gates/clock
  (exact 0ms)/cap frozen. Independent runner-style prefilter scan of the
  extended band found **305 valid / 600 seeds** (feasible); extension range
  has no tracked usage. Before rerun: update runner root scan limit to 600
  (ROOT_MAX/max_seed) and commit Amendment 1 record; submit new runner sha
  for Critic implementation check; rerun exact frozen invocation only after
  PASS. Reduced-roots alternative rejected (preserves prereg power).

## O1 Amendment 1 runner implementation gate (commit d245bf18)

- **PASS.** `tools/o1_screen.py` sha256
  `aacae8bf6926f7a7f828c64c8e2ea41197c5ae07e23366d30fc5cb4b58fa2b76`.
  Diff vs prior PASSed runner is only Amendment 1: `ROOT_MAX`
  1880000300->1880000600, official root-scan limit 300->600, docstring;
  arms/eval/bootstrap/gates/0ms clock/cap unchanged. Prereg Amendment 1
  recorded. Smoke exit 0; O1_SCREEN_RESULTS absent; frozen invocation
  authorized exactly once.

## O1 screen results + report gate (Development commit 37fb257b; wording fix 0b8a14f0)

- **O1 screen results: PASS (inconclusive_stop; no panel); report accuracy:
  PASS after wording fix.** Independently recomputed from
  O1_SCREEN_RESULTS.json: 240/240 valid roots, root_index 0-239 contiguous,
  seeds 1880000003-1880000463 unique, max overrun 0.0 ms, clock_gate_pass
  true, stopped_reason null; spread B-A +0.64036 SD 17.7266 cluster-bootstrap
  20,000 CI [-1.59717,+2.89767]; B-C +1.60130 CI [-0.70391,+3.84897];
  MP B-A +0.004948 CI [-0.007031,+0.017318]; switch 44.58%/46.67%; worker
  CPU 1387.17s + parent 22.39s = 0.3915 core-h (<1); wall 223.54s.
  Decision inconclusive_stop matches prereg (CI lower<+2; upper>=+2 and
  mean>0 so prune not triggered); no panel, no default/strength claim, no
  retry/reuse.
- Critic caught and Development fixed (0b8a14f0) a false power sentence:
  realized SE 1.144 means CI-lower>=+2.0 requires observed mean>=+4.24, so
  true +2.0 power ~2.5%; report now states this and that CI upper +2.90
  excludes effects >~+2.9 at 95%. O1 allocation direction stops inconclusive
  with no panel; O2/O3 remain held absent new prereg/owner direction.
