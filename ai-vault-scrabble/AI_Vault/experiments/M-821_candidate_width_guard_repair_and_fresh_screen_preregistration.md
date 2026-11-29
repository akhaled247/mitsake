# M821 preregistration: guarded candidate-width repair and fresh screen

**Primary family:** Root candidate generation/action support. **Type:** correctness/configuration repair followed by a new-cohort exploratory diagnostic. **Status:** preregistered before code change or M821 position capture.

## Evidence and scope

M819 found that 2/8 Macondo SIMMING reference actions missing from the `equity_score_union` top-12 bagless support entered the width-24 union. M820 failed before the first search because the existing default-off `SearchAgent` guard rejects any candidate count other than 12. It produced no action/reference outcomes. Seeds 8200101-8200109 are retired and forbidden for reuse.

## Frozen implementation repair

Allow the opt-in `bagless_horizon_endgame` configuration to use candidate count 12 or 24, preserving 12 as the default and continuing to reject other widths. Do not weaken the remaining frozen requirements: Rust engine, exact mode and threshold 6, rollout depth 2, `equity_score_union`, 6,000ms cap, and no total-decision deadline. Add focused tests proving width12 and width24 construction succeeds only with the guarded route, width16 remains rejected, and the default remains 12. Rebuild the release extension and rerun focused Rust/Python correctness checks. No champion, panel defaults or general SearchAgent defaults change.

## Fresh screen hypothesis and protocol

Hypothesis: under the same 6,000ms bagless decision cap, widening root candidates 12->24 improves agreement with local pinned Macondo SIMMING decisions by at least one position in eight fresh states, without reducing median completed depth or increasing fallback count.

- Use exactly eight newly captured eligible states from local seeds 8210101-8210120; same one-shot Greedy depletion/capture rule as M820. Stop at eight or 300 seconds; no range expansion. Seeds 8200101-8200109 and all M816/M819 states are excluded from M821 capture and outcome analysis.
- Control width12; treatment width24. One worker, same `equity_score_union`, other SearchAgent settings and six-second cap fixed. Same per-pair agent seed, alternating order.
- One local pinned Macondo v0.13.9 SIMMING action reference per state using the M816 helper protocol. This is a per-position diagnostic, not a match, exact oracle, or compute-matched result. No external/cloud use.
- Record action agreement, legality/tile invariants, depth, fallback, node count, decision wall/CPU, Macondo wall, and all seed provenance. Require eight valid states and complete successful legal decisions from both arms plus Macondo. Any failure retires the one-shot M821 cohort.
- Directional diagnostic passes only with treatment >= control +1 reference agreements, median treatment depth >= control, and treatment fallbacks <= control. Report all per-position data; no inferential claim, no retuning.

## Resources and continuation

Local Windows only; 20 seeds/300s capture, at most 16 Mitsake decisions x 6s, 8 Macondo decisions x 20s, and 600s total runner cap. No official seed, full game, cloud, production default, champion or promotion changes. Freeze source/runtime/lexicon/helper/positions before timing and write artifacts once to `AI_Vault/external_runs/M821/`.

If the guard repair fails, stop before capture. If the diagnostic fails, close width24 for this bagless treatment and re-rank remaining established integrations. If it passes, it only warrants a separately gated competitive decision-value/strength test after the M796 host constraint is resolved; the M815 NWL23 cloud-rights limit remains.

## Reproduction

From `mitsake/`, `scripts/m821_candidate_width_screen.py --preflight` then run once without `--preflight`. Focused native/Python tests precede source freeze and capture. The runner refuses artifact overwrite.
