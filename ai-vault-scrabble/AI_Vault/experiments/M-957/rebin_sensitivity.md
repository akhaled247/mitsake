# M-957 post-hoc contiguous rebin sensitivity

**Exploratory / post-hoc only.** Not independent confirmation. Not a preregistered outcome. Does **not** create an implementation go/no-go threshold. The original preregistered M-957 endpoints remain authoritative.

All widths reuse the **same ordered 48 worlds and 20 positions**. Cross-width comparisons are **paired sensitivity**, not independent evidence.

## Input hashes

- positions.jsonl SHA-256 `12919df313839bb4f546f69e171b3db8100e8e080bd8042e8fc3332ff05bbd68`
- positions.meta.json SHA-256 `d5dcd3f085d00a71b1467347439494a4c3a4526236bc6a425b9c702dda40b8e9`
- raw_diagnostic.json SHA-256 `2d0f3fb93cf396bced590a311536e2a40ff694fd0c28a75ba136897d351520d4`
- source_freeze.json SHA-256 `5152a82ca867c9ad671bcd5da1c91254636bb71a663ee236ef9ac2c78a334fb9`
- original analysis.json SHA-256 `aa4c5c46b4e4dac410b016f947e9617f17acb5a8b1e2385dce1bc88575350956` (read-only; not overwritten)
- this script SHA-256 `17ae6d4303e3e472ccca9b9d9bfba4e5ad2bb285e4595596997ae16947963aa0`
- freeze match: `True`

## Authoritative original M-957 (cited, not re-decided)

- Primary pairwise (6×8): **0.416667** (95% t CI [0.268624, 0.564709]).
- All-six agree **2/20**.
- Half-sample cross-fit regret **3.67984** (95% t CI [1.30958, 6.0501]).

Width-8 **pairwise / all-agree / modal / distinct / Spearman** below recompute the same contiguous 8-world blocks from raw values (sanity vs original). Width-8 **LOO complementary-world regret is a different definition** from the preregistered half-sample split and is post-hoc.

## Exploratory block-width metrics

### Width 8 (6 blocks) — exploratory/post-hoc contiguous rebin of the same frozen 48 worlds; not independent confirmation; not a preregistered M-957 endpoint

- (a) Pairwise block-move agreement: **0.416667 (95% t CI [0.268624, 0.564709])**.
- (b) All-block agree **2/20** (Wilson 95% CI [0.0278665, 0.301034]); mean modal frequency **0.6 (95% t CI [0.474991, 0.725009])**; mean distinct winners **3.05 (95% t CI [2.34634, 3.75366])**.
- (c) Leave-one-block-out complementary-world selection regret: **3.75018 (95% t CI [2.60256, 4.89779])**.
- (d) Mean pairwise Spearman of block-mean vectors: **0.512191 (95% t CI [0.430237, 0.594146])**.

### Width 12 (4 blocks) — exploratory/post-hoc contiguous rebin of the same frozen 48 worlds; not independent confirmation; not a preregistered M-957 endpoint

- (a) Pairwise block-move agreement: **0.466667 (95% t CI [0.283123, 0.65021])**.
- (b) All-block agree **6/20** (Wilson 95% CI [0.145477, 0.518973]); mean modal frequency **0.6625 (95% t CI [0.535034, 0.789966])**; mean distinct winners **2.3 (95% t CI [1.79411, 2.80589])**.
- (c) Leave-one-block-out complementary-world selection regret: **3.46247 (95% t CI [1.95403, 4.97091])**.
- (d) Mean pairwise Spearman of block-mean vectors: **0.581661 (95% t CI [0.505948, 0.657374])**.

### Width 16 (3 blocks) — exploratory/post-hoc contiguous rebin of the same frozen 48 worlds; not independent confirmation; not a preregistered M-957 endpoint

- (a) Pairwise block-move agreement: **0.516667 (95% t CI [0.317557, 0.715776])**.
- (b) All-block agree **8/20** (Wilson 95% CI [0.218807, 0.613418]); mean modal frequency **0.716667 (95% t CI [0.589877, 0.843456])**; mean distinct winners **1.85 (95% t CI [1.46963, 2.23037])**.
- (c) Leave-one-block-out complementary-world selection regret: **2.51896 (95% t CI [1.10039, 3.93753])**.
- (d) Mean pairwise Spearman of block-mean vectors: **0.632882 (95% t CI [0.547659, 0.718104])**.

## Support and illustrative compute (frozen K, not wall time)

- Per-position support K: median **17.0** (range 15–20).
- Frozen candidate×world evaluations K×48: median **816.0** (range 720–960).
- Illustrative one-block work at median K=17.0: K×8=136.0, K×12=204.0, K×16=272.0 (ratios **1 : 1.5 : 2**).

## Dependence / limitations

- Same 20 ply-12 Greedy public states and same 48 worlds; rebinned contiguously.
- Native two-ply utilities, not match outcomes; production support only.
- n=20 clusters; CIs are cluster t / Wilson, not causal estimates.
- Larger blocks use overlapping world subsets of the smaller blocks; they are not new samples.
- Working-tree engine files may now differ from the freeze; this script **does not re-evaluate** the engine.

## Proposed implications (not routing, not a gate)

If agreement rises and LOO regret falls as contiguous blocks widen on this **same** matrix, that is consistent with 8-trial sampling variance on this cohort. It does **not** authorize changing production trials, allocator, or defaults. Any intervention still needs a **new** preregistered comparison on unused seeds.

