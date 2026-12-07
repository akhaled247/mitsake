# M-958: fresh screen of transpose-orbit root support

**Status:** preregistered before source freeze or seed invocation. **Date:** 2026-12-06. **Stage:** exploratory paired Macondo screen; no promotion or default change.

## Question

On exactly transpose-symmetric boards, does replacing duplicate transpose-equivalent roots with the next distinct ranked roots improve Scrabble decisions at equal initial root work, without increasing total Mitsake thinking time, versus the same frozen engine with the option disabled?

This resumes the M-955/M-956 comparison with a fresh protocol and fresh seeds. Neither prior run produced analyzed outcomes: M-955 stopped on an opening-integrity branch defect; M-956 stopped in the control arm because the Macondo helper lacked its NWL23 datapath. Those ranges remain retired. The candidate algorithm itself was not falsified by either stop. The current local helper/data path has since passed a seedless NWL23 SIMMING_BOT call.

## Frozen intervention

The control and treatment use the same tested Rust binary and Python source. Control sets `search_depth2_symmetric_root_support=false`; treatment sets it `true`. On a board invariant under main-diagonal transpose, treatment retains one representative per exact placement orbit from the four-times-wider ranked pool, then fills to the control's ranked-root count. It preserves tile identities, blank assignments, candidate count, and eight visits per returned root. On nonsymmetric boards, treatment must be byte-identical to control. No other search, evaluation, timing, allocation, rack-sampling, or opponent setting changes. The option remains off by default.

## Seeds and match protocol

- Fresh seed clusters: **20298715–20298754**, 40 paired one-game clusters. Each cluster runs one control and one treatment game with the same game seed and starting-seat schedule; alternate arm order by seed. No replacements or retries.
- Opponent: checksum-pinned stock Macondo **v0.13.9 SIMMING_BOT**, local NWL23, WESPA scoring, four Macondo simulation threads, context-bound local CGP helper.
- Both arms use one Mitsake native worker, `equity_score_union`, eight serial independent-world depth-two trials per returned root, 6,000 ms depth-two cap, spread utility, max-score inner reply, legacy rollout transition, and exact-endgame threshold 6. Freeze all remaining arguments from the prior symmetric-root protocol before invocation.
- Initial public state, rack, rules, lexicon, Macondo configuration, and game seed must match within every cluster. Record selected move, root count/orbits, requested/completed visits, fallback/cap status, decision and game wall/CPU, Macondo helper CPU/wall, and source/binary hashes.
- Before seed invocation, require full test and release-native gates, source/binary freeze, a seedless Macondo NWL23 datapath preflight, both positive-root and zero-root opening integrity fixtures, and exact arm configuration parity. Enforce a 21,600-second per-arm cap and 43,200-second total cap. Any integrity/runtime failure retires the unused block and prohibits outcome analysis.

## Endpoints and one-shot screen gate

Primary strength endpoint: paired treatment-minus-control spread per seed; report the mean and two-sided 95% Student-t interval. Report absolute mean spread/interval and W-D-L for each arm. Primary efficiency endpoint: geometric mean treatment/control total Mitsake game-thinking-wall ratio, two-sided 95% log-t interval and one-sided 95% upper bound. Also report process CPU and decision-time distributions.

Advance only if all are true: 40/40 integrity-passed clusters; paired spread mean at least 0 and 95% lower bound greater than -25 points/game; treatment absolute mean spread greater than -30 and score rate at least 0.30; one-sided 95% upper thinking-wall ratio at most 1.05; and no treatment-only correctness fault, fallback, or cap-hit increase. A pass authorizes only a separate fresh seat-swapped confirmation. It does not authorize a production default or champion change. Any failed or inconclusive screen closes this candidate without tuning on these seeds.

## Provenance and safeguards

The symmetry reduction is an exact group-action quotient only when the board, lexicon legality, rack, and premium map are transpose invariant. Mitsake's existing legal-root transformation tests and M955/M956 opening parity fixtures are required. Macondo is a behavioral opponent and is not a source of copied code. Use local NWL23 files only; no cloud transfer and no NASPA contact. Preserve unrelated worktree changes. Do not use M951, M955, M956, M957, or any retired/consumed seeds as outcomes or tuning data.
