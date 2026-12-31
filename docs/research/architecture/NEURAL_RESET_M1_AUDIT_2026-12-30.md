# Neural Reset M-1 Audit Report (2026-12-30)

**Stage:** M-1 only (whitepaper Sections 4 and 8), owner redirect
2026-12-30 stopping the old experiment-tree program. Branch
`neural-reset`. No M0-M5 work started. Companion artifacts:
`M1_PANEL_POSTMORTEM.json` (tools/m1_panels.py), `M1_RECALL_AUDIT.json`
(tools/m1_recall.py), `M1_RECALL_ADDENDUM.json` (tools/m1_recall_addendum.py,
tools/m1_recall_amend.py), `M1_THROUGHPUT.json` + `M1_THROUGHPUT2.json` +
`M1_MOVEGEN.json` (tools/m1_throughput.py, tools/m1_throughput2.py,
tools/m1_movegen.py) in this directory. All measurements below are
recomputed from raw artifacts or fresh local runs on this host; nothing
here is a strength claim.

**Headline:** no gated Tier-2 panel has ever passed (11/11 failed, mostly
on the spread-CI gate with CIs crossing zero); the evidence is consistent
with null effects at the achieved power (observed MDEs ≈0.09 MP / ≈17
spread at 160 clusters), with 3 panels showing significant harm. Static
top-6 shortlist recall against a deep classical oracle is 95.2% overall
(87.5% in openings), 97.7% at top-10 and 99.0% at top-20. On the 14
positions dropped from top-10, the oracle winner beats the static top-1
pick by +11.4 mean terminal spread (9/12 scored positive), but at the
14/600 drop rate the expected rescue value is only ≈+0.29 spread per
position overall — small, and concentrated in openings. (The earlier
oracle-minus-max(top10) comparison, −23.5, is max-of-K biased and is
retained only as a caveated secondary statistic.) One pre-existing
telemetry defect (VALUE-104, since fixed), one clock-gate stop (O02,
which also missed its 8% activation gate at 7.99%) and the aborted
RECOVERY-112 panel are the only audit anomalies; clocks were clean in
all gated panels.

## 1. Eighteen-failure post-mortem

Scope (corrected after Critic REVISE): the 18 failures are exactly the
tree `tier==2` fail nodes at HEAD — E01, E02, E03, O02, E04, S02, G01 plus
the 11 gated 160-cluster panels. (An earlier partial G01 summary,
20 pairs in `g01_geometry_160`, is the same G01 effort later completed at
160 pairs and is not counted separately; it is noted under missingness.
A twelfth gated panel, RECOVERY-112, was aborted mid-run by the owner
redirect (47/80 chunk files, no summary) and is excluded.) Raw sources:
temp panel `summary.json` files (46 found in the local temp corpus) and
repo copies for the gated panels (`*_FULL_PANEL_RESULTS_*`,
`*_TIER2_RESULTS_*`).
MDE = 2.80·SD/√pairs (whitepaper §7.2). Cluster SDs: MP from summary
`delta_mp_cluster_sd`; spread SD recomputed from per-cluster rows `dsp`.

| Panel | Pairs | ΔMP (95% CI) | SD MP | MDE MP | ΔSpread (95% CI) | SD spread | MDE spread | Ctrl MP |
|---|---|---|---|---|---|---|---|---:|
| A101 (gated) | 160 | +0.0016 [-0.059,+0.063] | 0.400 | 0.089 | +4.36 [-7.72,+16.38] | 78.5 | 17.4 | 0.369 |
| A102 (gated) | 160 | +0.0250 [-0.041,+0.091] | 0.426 | 0.094 | -1.00 [-13.73,+11.96] | 82.8 | 18.3 | 0.364 |
| A104 (gated) | 160 | +0.0219 [-0.047,+0.091] | 0.436 | 0.096 | +4.31 [-7.11,+15.59] | 73.5 | 16.3 | 0.375 |
| A105 (gated) | 160 | +0.0266 [-0.034,+0.088] | 0.394 | 0.087 | -3.99 [-15.66,+7.40] | 75.5 | 16.7 | 0.372 |
| A106 (gated) | 160 | -0.0141 [-0.078,+0.050] | 0.412 | 0.091 | -11.48 [-22.98,-0.31] | 73.9 | 16.3 | 0.403 |
| A107 (gated) | 160 | -0.0797 [-0.142,-0.017] | 0.406 | 0.090 | -22.07 [-33.60,-10.52] | 74.1 | 16.4 | 0.447 |
| A133 (gated) | 160 | +0.0156 [-0.042,+0.075] | 0.377 | 0.083 | +2.94 [-7.85,+13.38] | 68.8 | 15.2 | 0.350 |
| A141 (gated) | 160 | +0.0281 [-0.041,+0.097] | 0.449 | 0.099 | +1.46 [-11.39,+14.42] | 83.4 | 18.5 | 0.409 |
| VALUE-104 (gated) | 160 | +0.0313 [-0.033,+0.095] | 0.417 | 0.092 | +6.09 [-5.22,+17.39] | 73.2 | 16.2 | 0.378 |
| RECOVERY-111 (gated) | 160 | -0.0188 [-0.047,+0.009] | 0.185 | 0.041 | -1.37 [-6.61,+3.88] | 34.2 | 7.6 | 0.425 |
| VALUE-109 (gated) | 160 | +0.0578 [-0.005,+0.122] | 0.412 | 0.091 | +8.62 [-3.43,+20.76] | 78.3 | 17.3 | 0.347 |
| E01 (dev) | 40 | -0.0500 [-0.1875,+0.0875] | 0.436 | 0.193 | -6.06 [-29.74,+16.49] | 75.3 | 33.3 | 0.388 |
| E02 (dev) | 64 | +0.0117 [-0.0547,+0.0820] | 0.280 | 0.098 | -2.89 [-15.31,+9.41] | 51.6 | 18.1 | 0.375 |
| E03 (dev) | 40 | -0.0875 [-0.1875,+0.0125] | 0.318 | 0.141 | -31.73 [-46.16,-18.24] | 45.1 | 20.0 | 0.400 |
| O02 (dev) | 60 | +0.0125 [-0.0583,+0.0792] | 0.270 | 0.098 | +1.87 [-10.54,+14.11] | 48.6 | 17.6 | 0.363 |
| E04 (dev) | 160 | -0.0266 [-0.0688,+0.0141] | 0.265 | 0.059 | -2.57 [-9.48,+4.36] | 44.8 | 9.9 | 0.384 |
| S02 (dev) | 160 | -0.0047 [-0.0656,+0.0563] | 0.391 | 0.087 | -4.57 [-14.61,+5.40] | 64.7 | 14.3 | 0.367 |
| G01 (dev) | 160 | -0.0031 [-0.0453,+0.0391] | 0.273 | 0.060 | +1.66 [-6.35,+9.91] | 52.1 | 11.5 | 0.420 |

Taxonomy:

- **Null/noise (majority):** 15 of 18 have spread CIs crossing zero and MP
  CIs crossing zero. Point estimates are consistent with true effects of
  approximately zero at the achieved MDEs (gated MP MDE ≈0.083–0.099 and
  spread MDE ≈15–18, except trigger-only RECOVERY-111 whose paired SDs are
  far smaller — MP SD 0.185 / spread SD 34.2 — because most clusters are
  arm-identical, giving MDEs 0.041 / 7.6). Do not call this a "wall": the
  panels were powered only for effects ≥ ~9 MP points / ~17 spread points.
- **Significant harm (3):** A107 (both metrics CI < 0), A106 (spread CI
  upper < 0), E03 learned-guard (spread CI < 0). These mechanisms are worse
  than control, not merely unproven.
- **Incomplete/clock-stopped (3 incl. aborted):** O02 stopped at 60/160
  pairs failing *both* predeclared gates — clock (control max overrun
  2.456 ms > 1 ms bound) and activation (77/964 = 7.9876% < 8% gate, as
  recorded in its own artifact); an earlier partial G01 summary
  (20 pairs, base seed 1009000013, empty stderr) is the same G01 effort
  later completed at 160 pairs and is not a separate failure;
  RECOVERY-112 aborted at redirect (47 chunk files, no summary). No
  chunk-level error signatures were found in the partial panels' stderr
  logs (all empty).
- **Missingness:** in the 18-set every summary parses MP. In the full
  46-summary temp corpus, 25 older small panels lack
  `delta_mp_cluster_sd` (older runner version) but still carry
  `delta_mp_mean`; the whitepaper's "9 summaries without parsed MP" could
  not be reproduced from the raw JSONs present locally — flagging the
  discrepancy rather than inventing a cause. One real telemetry omission
  did occur: VALUE-104's activation read zero because `value104_*`
  cumulative keys were missing from `search_diagnostics.py` (fixed
  post-panel, commit 95fa7bbb; later hooks include diagnostics wiring).
- **Clocks/audit anomalies:** all 11 gated panels: max overrun 0.0 ms,
  flag-only arm differences verified in chunk JSONs. Among the completed
  dev panels, max overrun reaches 3.627 ms (small early panels) — above
  the 1 ms gated-protocol bound, but those panels completed and their
  (null) verdicts are unaffected in kind. O02 is distinct: its 2.456 ms
  overrun breached its own predeclared clock gate and stopped the panel
  at 60/160 pairs (see taxonomy above).
- **Multiplicity / winner's curse:** working-tree census (the tree file
  carries uncommitted concurrent-session updates; HEAD differs slightly:
  839 proposed / 116 non-proposed / RECOVERY-112 still `proposed` at HEAD
  / tiered-era closed 93 — counts below cite the working tree): 955
  nodes — 838 proposed, 117 non-proposed (39 inconclusive, 35 stopped,
  12 blocked, 27 fail = 18 tier-2 + 9 other, 2 success, 1 excluded,
  1 running = RECOVERY-112 aborted). Tiered-era screens (A≥108 + VALUE/RECOVERY
  prefixes) closed: 94 (39 inconclusive, 31 stopped, 9 blocked, 14 fail,
  1 running-aborted). Clarifying promotion accounting: the 11 gated
  panels comprise 6 pre-tiered full-panel-directive verdicts
  (A101/A102/A104/A105/A106/A107) plus 5 completed Tier-1 promotions
  (A133, A141, VALUE-104, RECOVERY-111, VALUE-109); RECOVERY-112 was a
  6th promotion, aborted mid-panel. So 6 promotions from ~94 tiered
  screens, not 11. A promotion leg such as
  "Tier-1 spread vs native ≥ +2.0" with Tier-1 SE ≈2.5–3 has a per-node
  null pass probability of roughly 20–25% before the other (correlated)
  legs; across ~94 screens several promotions are expected by chance
  alone, and the promoted subset is selected for upward Tier-1 noise
  (winner's curse). Tier-1 → Tier-2 spread means for the five completed
  promotions: +2.42→+2.94, +2.29→+1.46, +2.93→+6.09, +3.13→−1.37,
  +3.88→+8.62. Signs mostly persist but every Tier-2 CI crosses zero;
  the largest Tier-2 point (+8.62) is within the expected maximum of 11
  null draws at SD≈78/√160≈6.2 SE. Conclusion: no individual Tier-2
  result provides evidence of a real edge, and the aggregate pattern is
  consistent with all-zero true effects (plus 3 harmful mechanisms).

Baseline control arms (gated set) score MP 0.347–0.447 and spread
−27.4…−4.0 vs Macondo at 5 s/250 ms — consistent with the whitepaper's
provisional 0.36–0.45 MP range (exact range recorded in
`M1_PANEL_POSTMORTEM.json`).

## 2. Shortlist-recall / search-headroom audit

600 fresh positions (200/stratum: bag>70, bag 21–70, bag 8–20; 200 game
seeds × up to 3 stratified positions per seed — pseudoreplication handled
below) from static-equity games `1872000001+`; static ranking =
`native_rank_search_candidates(candidates=50, pool="equity")`; oracle =
SearchAgent(candidates=50, trials=16, rollout_depth=2, champion court
otherwise, 5 s deadline). Full rows in `M1_RECALL_AUDIT.json`; seed-clustered
CIs and spread-loss addendum in `M1_RECALL_ADDENDUM.json`.
Oracle mean choose time ≈2.52 s/position (audit-only cost, not a
play-clock claim). Note recall@50 is near-mechanical: the oracle's own
candidate pool is the same static top-50 generation, so only
exchange/pass oracle picks (2 positions) can fall outside it; recall@50
is reported for completeness, not as headroom evidence.

| Stratum | n | R@6 | R@10 | R@20 | R@30 | R@50 | Not in top50 | Equity loss if dropped@10 (mean) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Opening (bag>70) | 200 | 0.875 | 0.935 | 0.970 | 0.975 | 0.990 | 2 | 1.64 |
| Midgame (21–70) | 200 | 0.985 | 1.000 | 1.000 | 1.000 | 1.000 | 0 | — |
| Pre-endgame (8–20) | 200 | 0.995 | 0.995 | 1.000 | 1.000 | 1.000 | 0 | 5.41 (n=1) |
| **Overall** | **600** | **0.952** | **0.977** | **0.990** | **0.992** | **0.997** | **2** | **1.95** |

Seed-clustered 95% CIs (200 clusters): recall@10 0.977 [0.963, 0.988],
@16 0.988 [0.980, 0.997], @20 0.990 [0.982, 0.997], @30 0.992
[0.983, 0.998], @32 0.992 [0.983, 0.998]. Spread addendum (14 positions
dropped@10; 12 with a play oracle, evaluated over 16 common worlds;
amendment in `M1_RECALL_ADDENDUM.json`): **oracle − static top-1 =
+11.43 mean spread** (median +10.56, 9/12 positive) — the
selection-relevant comparison, since a policy restricted to the static
shortlist and picking by static equity realizes the top-1 value. The
oracle − max(top10) = −23.5 statistic from the first addendum pass is
**max-of-K biased** (post-hoc max over the same eval worlds) and is
retained only as a caveated secondary number. Expected rescue value at
the observed drop rate is small regardless: positive diffs only,
14/600 positions ⇒ ≈+0.29 spread per position overall. Static-equity
losses are a separate proxy: 0.27 mean over all positions, 1.95
conditional on dropped@10 (do not conflate with spread).

Reading against the §8 gate ("recall ≥98% with negligible spread loss →
root-Q Option 1 has no headroom"): at the champion's K=6 the deep winner
is dropped in 4.8% of positions (12.5% of openings). On dropped@10
positions the oracle beats the static top-1 pick by +11.4 mean spread —
so dropped winners are not pure noise — but at a 2.3% drop rate the
expected overall gain from perfect drop-rescue is only ≈+0.29
spread/position, concentrated in openings. At the M3-proposed K=16/32,
recall is 98.8%/99.2% (clustered CI lower bounds ≥98%), so drop-rescue beyond
static top-16 has negligible expected value; any root-Q value must come
primarily from ordering *within* the shortlist. Caveat: the "oracle" is
itself classical depth-2 search and the spread eval is static
continuation — a different oracle/eval could disagree, which is exactly
what an M0 discriminating test should check. Recommendation for M0/M3
scoping (owner decision): treat within-shortlist ordering as the primary
headroom hypothesis and opening drop-rescue as a small secondary term;
do not budget for drop-rescue beyond static top-10.

## 3. Baseline inventory

**KLV2 usage.** Default lexicon is NWL23 (`mitsake/lexicons/nwl23.txt`).
Leave values come from Rust `leave_value` (evaluate.rs): Macondo KLV2
table when loaded (`leave_value_macondo`), else a built-in heuristic
fallback. The KLV2 file resolves locally to
`.tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2` (present on this
host; `MITSAKE_NWL23_KLV2_PATH` overrides) via
`scrabble_engine/klv2_reader.py`; `lexicon_uses_klv2('NWL23')=True`,
`ENABLE1=False` (ENABLE1 uses the heuristic fallback — Track B must not
assume KLV2 parity). KLV2 binaries are not committed; panel temp dirs
contain many local `temp-*.klv2` artifacts under `.tools/macondo-v1.0.8`.

**Throughput (this host, single process; `M1_THROUGHPUT.json`).**
60 static-prefix positions, warm-up included in first calls:

| Measurement | Mean | p50 | p95 | Max |
|---|---:|---:|---:|---:|
| rank candidates=6 | 6.02 ms | 3.37 ms | 30.4 ms | 52.1 ms |
| rank candidates=50 | 5.45 ms | 2.69 ms | 31.6 ms | 46.3 ms |
| native_best_play | 2.52 ms | 1.49 ms | 10.1 ms | 18.7 ms |
| champion depth-1 choose | 63.5 ms | 52.8 ms | 162.4 ms | 184.5 ms |
| champion depth-2 choose (n=15 subset) | 647 ms | 622 ms | 1,346 ms | 1,346 ms |

Legal-move throughput from the rank calls ≈997 returned moves/s at K=6
and ≈9,176/s at K=50 (the rank call generates/scores the full legal set
internally; returned-count/time is a lower-bound proxy). Direct movegen
entry points do exist and were measured in the addendum
(`M1_MOVEGEN.json`, tools/m1_movegen.py): `native_list_plays` returns a
mean of 871.5 legal moves/position at 12.6 ms mean (p50 6.9 ms) ≈
**69,110 legal moves/s** through the Python wrapper (wrapper includes
Python Move conversion — Rust-internal generation alone is not exposed,
so movegen vs conversion shares are not separated; the wrapper total is
an upper bound on their sum); the GADDAG variant averages 23.4 ms
(p50 4.8 ms; one 851 ms outlier inflates the mean) ≈37,316 moves/s.
Correcting the first revision of this section, which incorrectly stated
no pure-movegen entry point exists.

Addendum (`M1_THROUGHPUT2.json`, tools/m1_throughput2.py): peak RSS of
the measurement process **364 MB** (PowerShell PeakWorkingSet64; psutil
absent from the venv and the psapi call fails on this host — method
recorded). K=1 rank-call latency mean 7.05 ms (p50 3.75 ms) — no faster
than K=6/K=50, confirming generation+scoring dominates and returned-count
rates are proxies. Depth-2 choose (candidates=12, trials=8 config):
mean 766 ms; **simulations/s from SearchStats.simulations ≈165/s mean**
(per-position range 55–488/s) — the first direct 2-ply throughput number,
still config-specific. Thread scaling for the rank path is nil:
rank50 mean 8.30 ms with RAYON_NUM_THREADS=1 vs 8.08 ms default
(single-threaded per call; panel parallelism is process-level).

**ismcts.rs / mccfr.rs maturity.** `ismcts.rs` (2.8 KB) is only the
subset-armed UCB1 statistics helper (93 lines, 2 unit tests); the actual
information-set MCTS traversal lives in `search.rs` (614 KB) behind the
EX-242 `search_depth2_ismcts_rack_response` option (registered court:
rollout_depth=2, candidates=12, trials=64). `mccfr.rs` (4.8 KB) is a
small CFR+ solver (131 lines, 3 unit tests incl. matching-pennies
convergence; module doc explicitly disclaims convergence claims for the
Scrabble abstraction), wired as EX-241 `search_depth2_mccfr_rack_response`
with diagnostics counters in agents/search_diagnostics. Maturity verdict:
toy-scale, unit-tested kernels inside a large monolithic search.rs;
neither is a maintained belief-state subsystem — Phase 2 (Option G) would
need the SMC/belief work built around them, with leakage tests, not just
flag flips.

**Exact-endgame edge cases.** `game.rs` implements both endings with
settlement: rack-out playout (`settle_playout`, opponent's unplayed rack
tiles deducted) and six-consecutive-zero turns (`settle_six_zeros`,
both racks' remaining tiles deducted; `ZERO_TURNS_TO_END`), plus
snapshot invariant validation (consecutive_zeros bounds per ending).
`bag_empty_id_exact.rs` (36 KB, 10 tests) is an iterative-deepening exact
solver with ply caps by rack sizes and explicit `Interrupted` status
(no silent partial answers); `fast_endgame.rs` (32 KB) is the bounded
fast solver with exact/bound bookkeeping and pass fallback on ties;
`endgame.rs` (249 KB, 41 tests) is the main exact-endgame path. Python
coverage exists in test_agents/test_depth2_rollout/test_counter_search
and reference_scrabble.py. No edge-case defect was found in this audit;
M0 should still add targeted parity tests for: pass-out endings,
six-zero settlement with blanks on racks, rack-penalty tie-breaks in
exact search ordering, and interrupted-vs-exact status propagation into
SearchAgent decisions.

## 4. Protocol / license freeze

Decisions recorded for M0 (owner approval still required to proceed):

- **Lexicons/rules:** engine-vs-engine GADGAG bots assume legal plays
  only — no phony/challenge handling exists in game code (`game.rs`,
  `game.py` have no challenge path), consistent with whitepaper §4.4
  (void/double-challenge immaterial unless human/bluffing enters scope).
  Six-scoreless-turn rule: implemented as six consecutive zero-score
  turns with rack settlement (above). Seat-swap pairing with preserved
  racks and common evaluation worlds are the panel standard (§7.1):
  cluster = one seed, two seat-swapped games per arm (H2H) or four
  (Macondo-anchor). Bag/RNG coupling: public worlds are seeded
  deterministically per root (panel runners) and by view fingerprint in
  live hooks; preserved-rack seat swaps reuse dealt racks across arms.
- **NWL23/KLV2 (Track A):** `nwl23.txt` is currently *tracked in git*
  (exported from Macondo NWL23.kwg; attribution file present) and KLV2
  loads from the local Macondo cache only. Freeze decision needed from
  owner before any release/external claim: NWL23 is NASPA-copyrighted;
  local development/panel use is the established pattern, but public
  redistribution of the word list or KLV2-derived weights must not occur
  without clearance. No NWL23/KLV2 bytes enter training corpora or
  releases under M0+ until the owner records the Track A terms.
- **ENABLE1 (Track B candidate):** `enable1.txt` is tracked with an
  attribution file stating public-domain origin with credit and warning
  that ENABLE ≠ CSW24. Quantified drift (verified locally from the
  in-tree files): NWL23 = 212,868 unique words, ENABLE1 = 172,823;
  NWL-only = 40,532 words (spread across lengths 2–21, largest blocks at
  9 and 16–18 letters), ENABLE-only = 487 words, intersection = 172,336.
  Any cross-lexicon strength claim must disclose that ~19% of NWL23
  vocabulary is absent from ENABLE1. Macondo v1.0.8 locally ships only
  NWL23 lexica (`data/lexica/NWL23.wmp`, `gaddag/NWL23.kwg`); no ENABLE1
  Macondo lexicon is installed, so "Macondo runs ENABLE1 cleanly" is
  **unverified**
  — Track B's Macondo-confirmation leg is blocked until an ENABLE1
  Macondo lexicon asset is present and a smoke panel passes legality
  checks. (Word-list drift is now quantified above; legality-drift
  *behavioral* differences in play remain an M0 smoke-test task.)
- **Macondo/Quackle logs:** no external engine logs are used anywhere in
  this audit; panel JSONs are our own runner outputs. Local assets:
  Macondo v1.0.8 unpacked tree contains no license/log-use terms file
  (only the binary tree, weights, and NWL23 lexica); Quackle is not
  installed locally at all (`.tools` holds magpie/wolges/cgp-helper
  instead). Freeze: no Macondo/Quackle logs or restricted tables in
  training/release until owner/legal clearance is recorded.

## 5. Taxonomy and recommendation

Failure taxonomy across the 18: (i) null-at-achieved-power (majority),
(ii) actively harmful mechanisms (A106/A107/E03),
(iii) clock-gate stop (O02, 2.456 ms > bound at 60/160 pairs) and
abandoned RECOVERY-112 (no verdict),
(iv) one telemetry-wiring defect (VALUE-104 activation, fixed; no verdict
affected). No clock failures in gated panels (all max overrun 0.0 ms);
no seed-reuse or leakage anomalies found in the audited artifacts.

Defects found that should be fixed before ML (M0 entry conditions, owner
to approve): none blocking in engine code. The VALUE-104 diagnostics
omission is already fixed (95fa7bbb) and later hooks include diagnostics
tests. Open items for owner decision at the M-1 gate: (a) NWL23-in-git
licensing posture for any external release; (b) Track B ENABLE1 Macondo
asset/legal clearance; (c) M3 headroom framing — recall@16/32 ≥98.8%
with a small positive opening-concentrated drop-rescue term (+11.4 mean
spread on dropped@10 winners, ≈+0.29/position overall) suggests root-Q
value is primarily ordering within shortlist, with drop-rescue a
secondary term at champion K=6 and negligible beyond static top-16;
(d) confirmation sizing must use H2H pilot SDs from M0, not
the Macondo-anchor SDs above (whitepaper §7.1), and 160-cluster panels
should not be repeated as confirmation instruments.

**Gate statement:** M-1 deliverables are complete (this report +
`M1_PANEL_POSTMORTEM.json`, `M1_RECALL_AUDIT.json`,
`M1_RECALL_ADDENDUM.json`, `M1_THROUGHPUT.json`, `M1_THROUGHPUT2.json`,
`M1_MOVEGEN.json` + tools). M0-M5 remain held pending Critic PASS and
owner approval (owner approval for all stages recorded 2026-12-31; M0
starts only after Critic PASS on this revision).
