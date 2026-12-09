# M-959: fresh screen of transpose-orbit root support

**Status:** preregistered before source freeze, seed reservation, or seed invocation. **Date:** 2026-12-07. **Stage:** exploratory paired Macondo screen; no promotion or default change. **Host:** Windows runner.

## Relation to M-958 (retired; no tuning)

M-958 is **retired**. It stopped on helper-capture `UnicodeDecodeError` / `None` stdout. Only **four integrity pairs** exist. **No game outcomes were analyzed.** M-958 seeds **20299095–20299134** are retired in full and must not be reused as outcomes, tuning data, or a confirmation block.

M-959 is a **fresh** preregistration of the same candidate. Algorithm, control/treatment contrast, 12×8 serial settings, 6,000 ms depth-two cap, Macondo v0.13.9 SIMMING_BOT / local NWL23, integrity checks, screen thresholds, wall-time caps, analysis rules, and fail-closed behavior are **unchanged**. **No tuning** from M-958 (or any prior stop) is permitted.

## Question

On exactly transpose-symmetric boards, does replacing duplicate transpose-equivalent roots with the next distinct ranked roots improve Scrabble decisions at equal initial root work, without increasing total Mitsake thinking time, versus the same frozen engine with the option disabled?

This resumes the M-955/M-956/M-958 comparison with a fresh protocol and unused seeds. Prior runs did not produce analyzed outcomes: M-955 stopped on an opening-integrity branch defect; M-956 stopped in the control arm because the Macondo helper lacked its NWL23 datapath; M-958 stopped on helper-capture encoding (`UnicodeDecodeError` / `None` stdout) after four integrity pairs. Those ranges remain retired. The candidate algorithm itself was not falsified by those stops.

## Frozen intervention

The control and treatment use the same tested Rust binary and Python source. Control sets `search_depth2_symmetric_root_support=false`; treatment sets it `true`. On a board invariant under main-diagonal transpose, treatment retains one representative per exact placement orbit from the four-times-wider ranked pool, then fills to the control's ranked-root count. It preserves tile identities, blank assignments, candidate count, and eight visits per returned root. On nonsymmetric boards, treatment must be byte-identical to control. No other search, evaluation, timing, allocation, rack-sampling, or opponent setting changes. The option remains off by default.

## Seeds and match protocol

- Fresh seed clusters (**reserved later, not in this preregistration step**): **20299135–20299174**, 40 paired one-game clusters. Each cluster runs one control and one treatment game with the same game seed and starting-seat schedule; alternate arm order by seed. No replacements or retries.
- **Do not reuse** retired/consumed ranges, including: M-955 **20298231–20298270**; M-956 **20298271–20298310**; original M-958 prereg **20298715–20298754**; INVOKED_RETIRED descriptive **20298935–20298974**; entire M-958 **20299095–20299134**. Also honor the seed ledger’s consumed/retired blocks via `validate_panel_seeds` at reservation/match time.
- Opponent: checksum-pinned stock Macondo **v0.13.9 SIMMING_BOT**, local NWL23, WESPA scoring, four Macondo simulation threads, context-bound local CGP helper.
- Both arms use one Mitsake native worker, `equity_score_union`, eight serial independent-world depth-two trials per returned root, 6,000 ms depth-two cap, spread utility, max-score inner reply, legacy rollout utility, legacy rollout transition, uniform depth-two rack sampling, flat clock policy, uniform allocator, and exact-endgame threshold 6. Freeze all remaining arguments from the prior symmetric-root protocol before invocation.
- Windows runner must pass explicit `ex043` flags matching those settings. Arm argv may differ only by `--search-depth2-symmetric-root-support` and arm/output labels. `run_arm` fail-closes if any expected panel field is missing or mismatched.
- Initial public state, rack, rules, lexicon, Macondo configuration, and game seed must match within every cluster. Record selected move, root count/orbits, requested/completed visits, fallback/cap status, decision and game wall/CPU, Macondo helper CPU/wall, and source/binary hashes.
- Before seed invocation, require full test and release-native gates, source/binary freeze, a seedless Macondo NWL23 datapath preflight, both positive-root and zero-root opening integrity fixtures, and exact arm configuration parity. Enforce a 21,600-second per-arm cap and 43,200-second total cap. Any integrity/runtime failure retires the unused block and prohibits outcome analysis. Match path fail-closes without a fresh `M-959` reservation and freeze.

This document does **not** create a seed reservation, master seed, freeze, preflight, or game artifact.

## Endpoints and one-shot screen gate

Primary strength endpoint: paired treatment-minus-control spread per seed; report the mean and two-sided 95% Student-t interval. Report absolute mean spread/interval and W-D-L for each arm. Primary efficiency endpoint: geometric mean treatment/control total Mitsake game-thinking-wall ratio, two-sided 95% log-t interval and one-sided 95% upper bound. Also report process CPU and decision-time distributions.

Advance only if all are true: 40/40 integrity-passed clusters; paired spread mean at least 0 and 95% lower bound greater than -25 points/game; treatment absolute mean spread greater than -30 and score rate at least 0.30; one-sided 95% upper thinking-wall ratio at most 1.05; and no treatment-only correctness fault, fallback, or cap-hit increase. A pass authorizes only a separate fresh seat-swapped confirmation. It does not authorize a production default or champion change. Any failed or inconclusive screen closes this candidate without tuning on these seeds.

Outcome analysis is forbidden unless the reservation is `COMPLETE_UNANALYZED` with 40/40 `INTEGRITY_PASS` clusters.

## Provenance and safeguards

The symmetry reduction is an exact group-action quotient only when the board, lexicon legality, rack, and premium map are transpose invariant. Mitsake's existing legal-root transformation tests and M955/M956 opening parity fixtures are required. Macondo is a behavioral opponent and is not a source of copied code. Use local NWL23 files only; no cloud transfer and no NASPA contact. Preserve unrelated worktree changes. Do not use M951, M955, M956, M957, M958, or any retired/consumed seeds as outcomes or tuning data.

## UTF-8 helper readiness amendment (2026-12-07)

After the M-958 integrity stop, `macondo_client.py` helper capture was changed to explicit UTF-8 decoding with replacement and covered by byte-level regressions. A read-only seedless local Macondo v0.13.9 NWL23 BestPlay using the traced UTF-8 capture path completed successfully: return code 0, `capture_status=ok`, one play, 14.143 seconds elapsed / 14.128 seconds wall. The temporary trace was deleted. No game seed, match, or experiment artifact was created. This is helper readiness only, not engine strength or performance evidence. Fresh M-959 seeds remain 20299135–20299174 and unreserved.
## Reservation amendment (2026-12-07)

Fresh block **20299135–20299174** is reserved as `RESERVED_NOT_INVOKED` in `M-959_seed_reservation.json` and the shared seed lifecycle table. The 256-bit Macondo master seed is stored in `M-959_master_seed.txt`; SHA-256: `8447f4609534e9fd6888719d92f5b2f72751664298d5c8cf9795e85c1da49ded`. No match/game has been invoked. The next unused official seed is **20299175**. Source freeze and preflight are required before invocation.