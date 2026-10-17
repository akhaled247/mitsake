# EX-042 — OSS panel vs Macondo (SC-2)

## Hypothesis (HY-042)

On a **held-out ENABLE panel** with documented RNG/seat contract, champion `SearchAgent` (`champion-guarded-legacy-depth1`) achieves **mean spread > 0** vs Macondo at pinned commit `14c080b57608` (or owner-installed release built from that commit).

## Opponent (single intervention: external engine choice)

| Field | Value |
| --- | --- |
| Engine | Macondo |
| Version pin | `14c080b57608` |
| Process | External binary only (`autoplay` / shell); **no source import** |
| Lexicon target | `enable1` (must match our `lexicons/enable1.txt` or claim is ENABLE-unfair — see `docs/plan/bench-external-protocol.md`) |

Quackle `35e11bb21a3b` remains optional second opponent under a **new** `EX-###` if needed.

## Our agent (control config — not varied in this experiment)

- `candidates=6`, `trials=4`, `exact_endgame=True`
- `reply_eval=max_score`, `rollout_utility=legacy`, `rollout_depth=1`
- `reject_score_sacrifice_override=True` (EX-041 default)
- Lexicon: ENABLE (`enable1`)
- Endgame: `wespa_double`

## Seeds

Register `docs/plan/benchmark-seeds.md` block **EX-042 OSS**:

| Stage | Games | `base_seed` | Game seeds |
| --- | --- | --- | --- |
| Prefix | 10 | `20261681` | `20261681` … `20261690` |
| Main | 10 | `20261691` | `20261691` … `20261700` |

**Total** 20 games per opponent (roadmap P2.3). Prefix and main share one continuous block `20261681`–`20261700`.

## Kill rules

| Gate | Condition | Action |
| --- | --- | --- |
| Prefix | Mean spread (search − Macondo) **≤ 0** on 10 games | **STOP** — no main sample; write results md `REJECT` or `INCONCLUSIVE` |
| Protocol | Lexicon or RNG mapping not verified on ≥1 pilot | **STOP** — document blocker; no SC-2 claim |
| Main | Only if prefix mean spread **> 0** | Run remaining 10 games |

## Success criteria (SC-2)

1. **Main sample (20 games)** or preregistered total: mean spread **> 0** vs Macondo.
2. Artifact JSON under `AI_Vault/experiments/bench-external/` via `scripts/run_bench_external.py merge` (match_eval-shaped fields + `bench_external`).
3. Results md: W–D–L, mean spread, 95% CI, wall time, `git_revision`, lexicon label.
4. Full pytest green; no champion default change from this experiment.

Native (`SCRABBLE_NATIVE=1`) preferred for our side; record `movegen_backend` when using internal smoke paths.

## Non-goals

- Not a rerun of EX-036 `max_equity`.
- Not HY-001 / forbidden seeds.
- Not P0 guard panel vs heuristic as an OSS win.

## Decision rule

- **Adopt claim:** SC-2 satisfied with fair lexicon + verified protocol → publish summary; **no** default change unless separate adoption id.
- **Reject:** prefix kill or main mean ≤ 0.
- **Halted:** Macondo not installed or ENABLE lexicon unavailable on opponent.

## Experiment ID

`EX-042` / `HY-042` — status **planned** until prefix JSON exists.
