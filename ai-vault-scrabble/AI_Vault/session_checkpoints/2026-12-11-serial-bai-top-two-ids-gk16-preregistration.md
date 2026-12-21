---
title: Serial top-two IDS + GK16 BAI frozen-position evaluation preregistration
audience: agent
agent_load: default
date: 2026-12-11
---

# 2026-12-11 Serial BAI (top-two IDS + GK16) frozen-position evaluation

Written **before** any timed arm, result file, `benchmark.py`, match, or official-seed reservation. The opt-in allocator may be implemented and focused correctness tests may run. **No data collection in the implementation session.** **This named prereg is not executable until math/validation review of the independent BAI review findings passes.** LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` / `M958_M959_RETIRED_STOP` stays **ACTIVE**. Official seed **20299175** unused (not reserved).

**Not a strength claim. Not champion/default promotion. Not a Macondo win-rate or Moves/Sec court.** Passing cannot change SearchAgent defaults. This is a **development screen only**. A later **fresh matched Macondo panel** is required before any strength inference.

**ID:** date-named checkpoint only. Do **not** assign `M-###` / `EX-###` until a later execute session that actually runs the arms.

## Sources (behavioral; GPL-3.0; do not copy)

| Pin | What was inspected |
| --- | --- |
| MAGPIE `39ac9b1bb0818aa910f2323bdcfbead1b8607223` | `src/def/bai_defs.h`, `src/impl/bai.h` comments/symbols: `BAI_SAMPLING_RULE_TOP_TWO_IDS`, `BAI_THRESHOLD_GK16`, round size 32, initial round-robin `sample_minimum`, paired ordinals, GK16 `log((log N + 1)/δ)`, IDS share, fold-before-commit. Paired GLR: prefix moments on the first `m=min(n_a,n_b,1024)` common ordinals; variance of the mean difference `v_a/n_a + v_b/n_b - 2·cov·m/(n_a·n_b)`; numerator uses full-arm means; non-positive/nonfinite paired variance falls back to unpaired Z. |
| Macondo **v0.14.0** tag `38d54a2` | Release notes: PR **#574** “Sims: best-arm identification (ported from MAGPIE), now the default.” `DefaultBAIMinSamples` **128**. Later 0.14/1.0 speed percentages (including any **28%** changelog note) are **upstream marketing/engineering notes, not Mitsake evidence**. Do **not** claim them as a gain. |
| Papers | Garivier & Kaufmann 2016 (arXiv:1602.04589); Jourdan, Degenne & Kaufmann 2023 (arXiv:2210.00974); You et al. 2023 (arXiv:2205.12086). |

Mitsake reimplements serial BAI independently in `mitsake/scrabble_native/src/bai.rs` + an opt-in `search_depth2_allocator="serial_top_two_ids_gk16"` path. Champion kwargs stay `uniform`. Sources are independently written; record GPL **behavioral** provenance only.

**δ / GK16:** `δ = 0.01` is the **configured statistical threshold** in `β = ln((ln N + 1)/δ)`. It is **not** a guaranteed real-world error rate. Reports must **not** claim PAC coverage, Type I error control, or empirical misidentification rate from this δ.

## Why this is not closed Stop99 / CS / fixed halving

| Closed family | What it was | Why BAI is distinct |
| --- | --- | --- |
| EX-214 `depth2_stop99` | One independent trial per root, keep top 12, dump remaining budget; **not** Macondo Stop99. | BAI reallocates **within** the live set using top-two IDS; stopping is a GLR threshold, not a one-shot screen. |
| Macondo v0.13.9 `Stop99` | Time-uniform-style win% UCB/LCB every 128 iterations on **win probability**. | BAI targets **best-arm identification** of expected mapped spread, not win% pruning. Objective stays Mitsake **spread** (affine-mapped only for the GLR). |
| M790/M791 CS | Hoeffding-mixture / empirical-Bernstein elimination; missed work-saving gates. | Different statistic (Gaussian GLR + GK16 β); not a retune of those sequences. |
| EX-283–286 / paired sequential halving | Fixed ceil-halving stages, equal or wide schedules, survivors truncated. | No stage-wise killing of half the field; IDS keeps two active arms and may stop early under GK16. |

Do **not** retune closed Stop99-lite, M790/M791, or halving knobs. Do **not** enable bag-cycle, parallel BAI, or worker-count changes in this evaluation. Do **not** change default uniform or promote this allocator.

## Frozen knobs (implementation + later diagnostic)

| Knob | Frozen value | Source justification |
| --- | --- | --- |
| Allocator | `serial_top_two_ids_gk16` opt-in | This candidate only. Champion and every other allocator unchanged. |
| Control | `search_depth2_allocator="uniform"` | Equal requested work `12 × 256`. |
| Court | serial; **12 candidates; 256 trials**; depth 2; `equity_score_union`; `depth2_inner_eval="score"`; `depth2_objective="spread"`; `depth2_transition="legacy"`; `reply_eval="max_score"`; **`rollout_depth_ms_cap=120000`** (operational ceiling); no Stop99/halving/parallel/bag-cycle/bingo-extension/lead-flip/threat/margin-bias/opponent-inference | This opt-in’s own frozen **12×256** spread court. The 12×8 court cannot satisfy `sample_minimum=128`. 120000 ms is a **generous operational ceiling** so 128×12 folded samples (and uniform 3072) can finish without a forced cap-hit INVALID; it is **not** a result-dependent retune of δ/`sample_minimum`/gates. |
| Per-decision cap | **120000 ms** (`rollout_depth_ms_cap=120000`) | **Operational ceiling** only. Treatment cannot reach a GK16 check until 128 folded samples × 12 arms (**1536** complete depth-2 trials); control requests **3072**. A 6000 ms cap would force INVALID cap-hits before the minimum phase. Not a matched-thinking-time claim. Do not retune after seeing times. |
| Execute-session wall | **6 hours (21600 s)** | **Operational ceiling** for the whole later execute session (construction, oracle, warmup, timed arms). Hit → stop incomplete; do not peek remaining positions; do not retune. |
| `sample_limit` / arm budget | **3072** (`12 × 256`) | Maximum-work match to uniform 12×256. |
| `sample_minimum` | **128** | Macondo v0.14.0 `DefaultBAIMinSamples`. GK16 stop is impossible until **every** arm has ≥128 completed (folded) samples. |
| Round size | 32 | MAGPIE `BAI_SCHEDULE_ROUND_SIZE` (thread-independent). |
| Serial lag | 0 | No in-flight rounds; schedule the next round only after the previous round **folds**. |
| δ | 0.01 | Configured GK16 threshold parameter only; **not** a coverage claim; **not** MAGPIE bot `delta=1.0`. |
| Threshold | `β = ln((ln N + 1)/δ)` | GK16 / MAGPIE formula on **folded** sample count N. |
| Estimator (GLR) | Paired Gaussian GLR as above; unpaired Z if paired variance is not strictly positive or is nonfinite. **No** paired `1e-10` variance floor. | MAGPIE/Macondo paired semantics. |
| Reward | Affine map of **legacy depth-2 spread** into `[0,1]` using a proven bound from `score.rs` play accounting + terminal `2 ×` face value + leave abs-bound. Out-of-bound or nonfinite values **fail closed** (no fold, no ranking-changing clip). Selection uses original spread means (ranking-equivalent). | Does not switch to win%. |
| Worlds | **Treatment only:** ordinal `t` is the t-th sample index of a BAI arm. World `t` is sampled once (opponent rack + shuffled residual `draw_order`) and reused across **treatment** arms at that ordinal. Two treatment arms at the same ordinal receive **one identical** sampled world. Different ordinals are not reused. Paired Z uses prefix ordinals both treatment arms have (capped at 1024). **Uniform control currently samples independently per candidate/trial** (no common-random-numbers / matched ordinal worlds). This evaluation does **not** alter the uniform allocator to force CRN. Equal **requested** work (`12 × 256`) remains the matched-work claim; do **not** treat control as a matched-world comparator. | CRN among treatment arms only; control is independent sampling. |
| Incomplete trials | Never folded into BAI statistics. Deadline/incomplete → legal incumbent (current folded astar, else equity-ranked root 0). Telemetry stop `deadline`. | MAGPIE “unfolded round leaves no trace.” |
| Trial errors | Native trial errors are **not** recorded as deadline. Distinct telemetry stop `trial_error`. Return a legal incumbent. Do not fold. | Independent review. |
| Telemetry | `scheduled`, `folded`, `full`, `fallback`, stop reason (`gk16` / `budget` / `deadline` / `trial_error`) | Required accounting. |

## Population (execute session only; freeze before either timed arm; **not executable until math/validation review passes**)

- **n = 12** independent local NWL23 public positions. Analysis unit = position.
- Construction: `Game.new(lexicon, seed=s)` then greedy applies until eligibility or ply 40. Word count **196601** else FAIL closed.
- Fixture labels (not official): attempts `12120101`–`12120140`. Take the first 12 that pass. Collision-avoid: not `12110101`–`12110140`, `7520001–7520004`, `91700101–91700112`, `96000101–96000120`, `96100101–96100120`, `2860101–2860110`, `3960001`, M951 traces, or any `docs/plan/benchmark-seeds.md` block including **20299175**.
- Eligibility: side-to-move rack nonempty; public opponent rack size 7; bag_count > 0; legal root count ≥ 12; not bag-empty exact. Persisted eligibility fields are privacy-safe counts/booleans only: `side_to_move_tiles_nonempty`, `opponent_tile_count`, `bag_count`, `legal_root_count`, `bag_empty_exact` (keys must not contain `board`/`rack`/`action` tokens).
- Persist hashes/metrics only (no board/rack/action text).

**Forbidden:** official seeds; games; Macondo panel; `benchmark.py`; paired heuristic harness; worker-count changes; bag-cycle sampler.

## Oracle (frozen-world; execute session)

Before either timed arm, draw **64** independent oracle worlds (opponent racks with residual `draw_order`) using diagnostic RNG `fixture_seed XOR 0xBA17` (not official). For each of the frozen 12 `equity_score_union` roots, evaluate serial legacy depth-2 (`terminal_outplay_exact=true`, max-score reply) on those 64 worlds. Oracle mean `μ_c` is the 64-world average. True-best `c*` = argmax `μ_c` (tie: lower frozen index). Missing/nonfinite `v` → INVALID.

This oracle is exact for the **frozen 64-world functional**, not for the full hypergeometric rack measure.

## Arms (execute session)

Shared: serial native; NWL23; `terminal_outplay_exact=true`; same **12 roots**; diagnostic RNG `fixture_seed XOR 0x1D5`. **Treatment** uses common ordinal opponent rack/`draw_order` worlds **among BAI arms only**. **Control** uniform sampling stays independent per candidate/trial; this prereg does **not** change uniform to CRN and does **not** claim a matched-world control. **Operational ceilings (not statistical knobs; not outcome-dependent retuning):** each timed decision uses a **120000 ms** (`rollout_depth_ms_cap=120000`) ceiling, chosen prospectively so the minimum BAI phase is plausible (GK16 cannot fire until **128 folded samples on each of 12 arms** = **1536** complete depth-2 trials; control requests **3072**). A 6000 ms per-decision cap cannot cover that work; this 120000 ms figure is an **operational ceiling**, not a thinking-time target, not a Macondo-matched budget, and **must not** be retuned after seeing trial times. If a timed block hits this per-decision ceiling → that **position is INVALID**; do not retune. A separate **total execute-session wall of 6 hours (21600 s)** covers construction, oracle, warmup, and timed arms; if the session hits that wall → **stop incomplete**, no peeking remaining positions into the mean, do not retune. Hitting **either** ceiling invalidates/stops under these rules.

- **Control:** uniform **12×256** (3072 requested trials); independent per-candidate/trial worlds.
- **Treatment:** `serial_top_two_ids_gk16`, `sample_minimum=128`, `sample_limit=3072`; shared ordinal worlds among treatment arms.

Equal **requested** work. Realized folded work may be smaller on treatment if GK16 stops after the 128-per-arm minimum. Because control worlds are not CRN-matched to treatment, regret/efficiency contrasts are **not** a matched-world paired-noise reduction; interpret variance and any apparent CRN benefit as treatment-internal only. Timed `i = 0..4` AB/BA per position (10 timed calls/position). Untimed warmup allowed once per position before timed blocks.

## Advancement gates (immutable; joint; development screen)

Let `R_p` = oracle regret of the selected root on position `p` (oracle `μ_{c*} − μ_{chosen}`). Let `Δ_p = R_p(control) − R_p(treatment)` (positive = treatment better / lower regret). Cost ratios are **treatment/control**.

**(a) Decision-regret noninferiority** (required):

- Point estimate of mean_p `Δ_p` **≥ −0.5** spread points, **and**
- Position / nested-oracle bootstrap 95% CI **lower bound > −1.0**.

**(b) Efficiency improvement** (required; **no SUPPORT/advance if efficiency does not improve**):

- At least one of (i) folded **full-trial** geomean ratio or (ii) whole-decision **wall** geomean or whole-decision **CPU** (`process_time`) geomean has **point ratio ≤ 0.95** and **95% CI upper < 1.00**.
- Every **other measured** cost ratio among {folded full-trial geomean, wall geomean, CPU geomean} has **95% CI upper bound ≤ 1.05**.

Joint: (a) **and** (b) required for SUPPORT. Else NOT_SUPPORTED. Do not retune δ, round size, `sample_minimum`, the bound, or these gates on this cohort.

This screen **cannot** advance a champion default or replace a Macondo panel.

## Estimator / CI

Position-level means. **10_000** paired **position bootstrap** of the 12 positions, with **nested-oracle** resampling of the 64 oracle worlds within position where regret is computed, for 95% percentile CIs on mean `Δ` and on wall/CPU/folded-trial geomeans. Missing metric ≠ success.

## Integrity stops

- n < 12 yield → FAIL closed; no M951 substitution.
- Any timed value/clock missing or nonfinite → FAIL closed.
- Treatment folded samples include an incomplete trial → FAIL closed.
- Native trial error recorded as `deadline` → FAIL closed.
- Out-of-bound/nonfinite mapped reward folded → FAIL closed.
- Board/rack/action strings persisted → FAIL closed.
- Official seed **20299175** used or reserved → FAIL closed.
- Timed block hits the **120000 ms** per-decision operational ceiling → that position **INVALID**; do not retune.
- Cycle / execute-session wall > **21600** s (**6 hours**, operational ceiling) → stop; incomplete, no peeking remaining positions into the mean. Do not retune the per-decision 120000 ms cap or this wall after seeing times. Hitting either operational ceiling is an integrity stop, not a license to change δ, `sample_minimum`, round size, the bound, or gates.

## What this cannot claim

Macondo/SIMMING strength; champion defaults; Moves/Sec; heuristic `score_rate`; MAGPIE bit-identical BAI; Macondo 0.14/1.0 percentage notes; PAC/coverage from δ; a matched-world/CRN comparison versus uniform control (control samples independently); reversal of EX-214, M790/M791, EX-283–286, M-961, or bag-cycle.

## Execute session (later; blocked until math/validation review)

Named runner: `mitsake/scripts/serial_bai_top_two_ids_gk16_profile.py`. Focused tests: `mitsake/tests/test_serial_bai_top_two_ids_gk16_profile.py`. Results (only when `--execute` succeeds or terminates) `session_checkpoints/2026-12-11-serial-bai-top-two-ids-gk16-profile.jsonl` / `.md`. Rebuild only if the execute session requires it. No commit required by this prereg.

**CLI (interface only; advancement gates, n, RNG XORs, court, and integrity stops are unchanged):** default with no flags, or `--validate-only`, is read-only: lexicon/registry/hash checks only; no `SearchAgent.choose`, no native trie init, no searches, no seed-registry mutation, no artifact write. `--execute` is an explicit later-session opt-in after math/validation review. `--validate-only --execute` together is refused (exit 2). Artifacts are written atomically (temp + replace) only after a terminal status; there is no partial JSONL during collection. Existing result files are refused rather than overwritten. Incomplete/invalid terminal files are labeled `INCOMPLETE`/`INVALID` and must not carry a SUPPORT/NOT_SUPPORTED mean. No automatic commit.

Oracle RNG is `random.Random(fixture_seed XOR 0xBA17)`. Timed/warmup `SearchAgent` seed is `fixture_seed XOR 0x1D5`. Call order: freeze 12 `equity_score_union` roots, then 64-world oracle, then one untimed uniform warmup, then timed `i=0..4` AB/BA (`control,treatment` on even `i`). Control remains independent-world uniform 12×256; treatment remains `serial_top_two_ids_gk16` with native common ordinal worlds among treatment arms. Both warmup and timed arms pin the same frozen 12 root identities/order via opt-in `SearchAgent.diagnostic_fixed_root_keys` / native `fixed_root_keys` (default unset; allocator defaults unchanged). Production depth-2 already uses `terminal_outplay_exact=true`; the runner does not add a Python substitute. Each call must report those exact 12 identities in order (privacy-safe digests persisted; in-memory keys used only to pin/verify). Width==12 without identity match is INVALID.
