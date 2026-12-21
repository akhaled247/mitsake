# M1076: Mitsake champion and budget96 vs pinned Macondo Level 5

**Status:** prospective 20-cluster local exploratory panel. No champion promotion or general opponent claim.

## Question and primary outcome

Compare the registered native champion and E4+S8 `budget96` package against installed Macondo v0.13.9 `LEVEL5_PROBABILISTIC` (`macondo-level5-prob`) under identical 60,000 ms cumulative charged choose-wall per side per game. Primary outcomes are W/D points against Macondo by arm and the paired cluster difference (budget96 minus champion); report 95% paired cluster-bootstrap uncertainty. Spread, clock use, search work, caps, and forfeits are supporting evidence. Do not infer strength if integrity coverage fails, and do not promote defaults from this exploratory route.

## Frozen arms, opponent, and clocks

- Champion: native Rust depth 1, equity candidate pool, 6 roots × 4 trials, 1200 ms rollout cap, max-score reply, legacy utility, exact threshold 6.
- Candidate: native Rust depth 2, E4+S8 `equity4_score8_budget96`, 12 roots × 8 trials, otherwise the same settings and 1200 ms rollout cap.
- Opponent: pinned local Macondo v0.13.9 `LEVEL5_PROBABILISTIC`, pinned context-bound M964 helper, local NWL23 KWG/KLV2 and English tile distribution, one helper worker and `GOMAXPROCS=1`.
- Each actor receives 60,000 ms cumulative wall around the complete `choose()` call. Charge helper process startup, IPC, and parsing to Macondo; record helper-internal BestPlay time separately. At or above remaining clock, do not apply the selected action and adjudicate the frozen clock forfeit. No cap, clock, resource, or rule changes after invocation.

## Frozen helper and action semantics

Reuse the exact helper binary/source/data hashes and Macondo action normalization/legal checking proven in M1075. Parenthesized board-through notation expands one dot per letter; blank identity is read from the board; move identity is semantic placement identity, not rendered-string equality. The seedless preflight must revalidate ordinary, near-empty, and bag-empty LEVEL5 calls with one metric, no context error, a legal move, and no hidden state. Do not use or alter SIMMING best-so-far/exact-endgame rules. M1074/M1075 frozen files and M1075 preflight/audit artifacts are source inputs.

## Sample, randomization, and integrity

Use **20 fresh seed clusters, 20301616–20301635**, shared by both arms. Each arm plays both seat assignments (search seats 0 and 1): **80 games total**. Randomize seed-cluster order with preregistered seed `10760001`; within each cluster, balance arm order by seed parity, and keep the two seat assignments adjacent per arm. Make one invocation only; no replacement games or outcome-based stopping. Write each turn and completed game durably before proceeding. Integrity-stop immediately on malformed/missing telemetry, illegal/unapplied action outside a declared forfeit, hidden-state leakage, trace/digest mismatch, or clock-reconciliation error. On integrity stop, retain the full block as `INVOKED_RETIRED`, preserve partial progress, and do not compute W/D aggregates. Mark `CONSUMED` only after exact 80-game/20-cluster coverage, all terminal/adjudicated games, legal action transitions, public replay/privacy checks, bilateral clock reconciliation, and summary succeed.

## Primary analysis

Per arm, report W/D/L, points/game, W/D point estimate, and Wilson 95% interval. Per seed cluster and arm, average its two seat-swapped game points; report the mean budget96-minus-champion paired difference with a 20,000-replicate percentile cluster bootstrap (RNG seed `10760002`). Preserve individual outcomes and game-total wall. This panel is exploratory; no post-result threshold changes, promotion, or strength claim beyond this fixed opponent, build, and clock.

## Prespecified loss diagnosis

Only after the complete integrity audit and primary summary, identify budget96 losses and record their candidate replay views/actions. Rank loss games by most-negative terminal spread, then select up to the five largest losses and one candidate W/D control nearest the candidate's median completed spread. In each selected game, locate the largest negative spread swing on an opponent decision and inspect the immediately preceding candidate decision; use the latest preceding candidate play if that action is pass/exchange, or the final candidate play if no negative opponent swing exists. On that public view, evaluate the actual choice, every root in the frozen budget96 admission set, and up to seven additional top-equity legal roots outside that set (at most 20 total) on **256 fresh matched opponent-rack/bag worlds**. Use the frozen native legal-state depth-two diagnostic evaluator with common opponent racks and bag-order RNG seeds `10760101` onward. Compute per-root paired value-gap intervals with 20,000 bootstrap replicates using seed family `10760201 + selected_position_index`. Report admitted-root coverage, outside-pool promotion, ranking regret, completed work, and decision wall separately. Call a loss mechanism high-confidence only when the independent paired interval supports the same actionable mechanism in at least three distinct loss clusters and the trace confirms the relevant production path. Otherwise report the result as inconclusive; do not tune or promote in this panel.

## Seed lifecycle and M1038

Reserve the exact block only after seedless preflight and source freeze; set `INVOKED_RETIRED` before game one. Preserve M1072–M1075 dispositions and M1038 `RESERVED_NOT_INVOKED`. No seed reuse, no NWL23 transfer, and no Macondo external contact.
