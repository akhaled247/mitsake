# M1073: corrected budget96 and champion vs pinned Macondo SIMMING

**Status:** Prospective. Seedless preflight must pass before reserving seeds. This is a fresh panel, not a retry or replacement of M1072. M1072 stopped before an outcome on a runner-only literal-notation validation bug; its invoked block 20301579–20301590 remains permanently retired.

## Frozen question and primary outcome

Compare the current opt-in Rust E4+S8 budget96 package with the registered Rust champion against pinned Macondo v0.13.9 `SIMMING_BOT` (`macondo-elite`) on local NWL23/WESPA games. Primary outcome is candidate W/D points vs Macondo and the paired cluster difference (budget96 minus champion); one win=1, draw=.5, loss=0. Supporting outcomes are non-forfeit spread, actual charged choose-wall per side, whole-game wall, forfeits/caps, depth-2 completed/fallback work, and legal public replay views. Twelve clusters are exploratory and cannot promote defaults or support a broad strength claim.

## Arms, opponent, and clocks

- Candidate: Rust depth 2, `equity4_score8_budget96`, 12 roots × 8 requested trials, 1200 ms rollout cap, max-score reply, legacy utility, exact threshold 6.
- Control: current Rust depth-1 champion, equity pool, 6 roots × 4 trials, same rollout cap/reply/utility/exact threshold.
- Opponent/helper: Macondo v0.13.9 commit `8a2a24b`, `SIMMING_BOT`, M964 context-bound helper SHA-256 `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`; NWL23 KWG/KLV2, English distribution; one helper worker, `GOMAXPROCS=1`.
- Each actor has 60,000 ms cumulative charged choose-wall per game. Charge the whole outer `choose()` wall for both engines, including helper startup/IPC/parse. At or above remaining time, do not apply the action and adjudicate a cumulative-clock forfeit. The 2.5 s SIMMING context cap and 10 s process watchdog are separate from cumulative clocks. Report helper internal BestPlay duration separately; never substitute it for charged wall.
- Ordinary SIMMING cap is accepted only with exactly one metric record, positive completed `iters`, a semantically identical rank-1/PLAY action, and a legal move. Exact/pre-endgame results require an un-cancelled completed result; cancelled/no-proof is a distinct no-result forfeit, never pass/static fallback. No action is applied on integrity or helper errors.

## Seedless freeze and preflight (required before reservation)

The M1073 runner and its semantic action checker are frozen by `M1073_source_freeze.json` after a passing preflight and before reservation. Semantic identity is parsed `kind`, blank-aware placement key, and exchange tiles; textual spelling is not identity. The seedless pilot must pass each item or this panel is not eligible to launch:

1. Checker fixtures cover ordinary placement, a through-tile representation (parenthesized/dotted), blank identity (blank assignment compares equal to itself and unequal to a face-value tile), exchange, and pass.
2. Helper probes cover a legal synthetic one-blank play through a board tile, a legal exchange from a no-play rack while the bag permits exchange, the archived pass public view, an ordinary capped SIMMING public view, and an archived bag-empty exact public view. No hidden opponent rack/bag order is serialized. Every returned action is checked against generated legal moves or exchange/pass rules. Exact must complete without cancellation.
3. The ordinary cap must produce one legal action, rank 1 must match it semantically, and details must report positive completed iterations. Metric count, context provenance, actual helper exit, and outer helper wall are persisted. No static fallback is acceptable.
4. Existing candidate/champion seedless moves remain legal and budget96 activates at least two roots. Clock smoke retains actor-only charging and separate cumulative-clock/exact-no-result adjudication.

Preflight failure means no seed reservation/invocation. Do not change the runner after invocation.

## Fresh paired panel

After successful preflight and freeze, reserve **20301591–20301602** (12 clusters). Each cluster seed is shared by both arms; run both seat assignments for both arms (48 games total). Arm order is seed-parity balanced. Seed order is deterministically shuffled with `10730002`. One invocation only; never retry or replace a seed. Mark `INVOKED_RETIRED` before the first game. Mark `CONSUMED` only after exact paired coverage, terminal/adjudicated games, legal actions, cap/rank provenance, clock reconciliation, privacy audit, summary and closeout all pass. Otherwise leave `INVOKED_RETIRED` and make no strength inference.

Primary interval: 20,000 cluster-bootstrap replicates, seed `10730001`, percentile 95% interval on paired W/D point difference. Report per-arm W/D record and clock/forfeit metrics; no post-result criterion changes. Persist each turn and game durably, with legal pre-move public views for Mitsake decisions. Do not capture opponent hidden racks or future state. No NWL23 upload, no champion default change, M1038 remains held and untouched.

## Reproduction

From `mitsake/`, after registration:

```powershell
.\\.venv\\Scripts\\python.exe scripts\\m1073_simming_clocked_panel.py --pilot
.\\.venv\\Scripts\\python.exe scripts\\m1073_simming_clocked_panel.py
```

Artifacts use the `M1073_*` prefix. Source, helper, Macondo binary, lexica, distribution files, native extension, prereg, and preflight hashes are frozen before invocation.
