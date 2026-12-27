---
name: champion-promotion
description: >-
  Champion default and SearchAgent production-kwarg adoption. Use when changing
  rollout_depth, workers, reply_eval, rollout_utility, exact-endgame dispatch,
  CHAMPION_REGISTRY, or “make this the default.” Do not use for diagnostic
  opt-in flags, KEEP heuristic pre-screens, or Macondo panels that are not
  proposing a default change.
---

# Champion promotion

`docs/research/METHODOLOGY.md`: promotion is a distinct strict stage. Exploration/mechanism-development freedom and proxy/local diagnostics never relax promotion: a default change requires a valid confirmation artifact (prospective preregistration, fresh independent seeds, matched timing/opponent/config, audits/uncertainty) plus the existing adoption/correctness/regression/native/integration gates below. A failed confirmation closes that candidate/configuration on tested conditions; materially different reconsideration is allowed through new exploration/development and fresh confirmation, not by reusing exploratory data as confirmation.

`CONSTRAINTS.md`: **no champion default change** without vault adoption criteria in `ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md` and `DECISION_LOG.md`. Intent (`docs/intent/scrabble-ai.md`) allows **speed > rigor** only when **significant** strength gains are already visible — that is an **explicit recorded owner/adoption path**, not a silent default flip after a heuristic KEEP.

## Current champion (do not “update” from memory)

ID `champion-guarded-legacy-depth1` (D-041): `rollout_depth=1`, `rollout_utility=legacy`, `reply_eval=max_score`, `reject_score_sacrifice_override=True`, `exact_endgame=True`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, 6 candidates × 4 trials, `SCRABBLE_ENGINE=rust`, lexicon NWL23.

M752 16-worker path is **opt-in** (`MITSAKE_SEARCH_PARALLEL_WORKERS`; unset default **4**). Opt-in packages, KEEP heuristic screens, and GO_FURTHER_DIAGNOSTIC APIs are **not** the champion.

## What cannot promote

| Evidence | Why it fails as a default change |
| --- | --- |
| `benchmarks/paired_engine_benchmark.py` KEEP | Frozen HeuristicAgent pre-screen |
| `benchmarks/benchmark.py` `score_rate` | Descriptive vs heuristic; not Macondo |
| Position diagnostics / attribution | Not whole-game strength |
| ENABLE ladder clears | Non-transferable to NWL23 (`D-NWL23-SUPERSEDE`) |
| Inconclusive CI, missing metric, invalid cluster | Not a win |
| Live TASK/AGENT_CURRENT diagnostic-only **slice** | Official/confirmatory games/defaults forbidden **for that slice** until a new authorized route names them; separately scoped exploration/development local diagnostics may still be allowed under `docs/research/METHODOLOGY.md` if non-disruptive |

## Authorized bar (until a new DEC supersedes)

Ideal (`docs/intent/scrabble-ai.md`): preregistered match, treatment beats control, **95% CI lower > 0** and ~**+8 mean spread**, plus artifacts under `ai-vault-scrabble/AI_Vault/experiments/`. Efficiency objective (`mitsake-integration-efficiency-mission.md`): supported superiority **and** supported game-total thinking-time ratio **< 1** vs pinned SIMMING on matched hardware/workers — historical 1200 s combined-wall is a **resource gate**, not the leadership objective. Relabeling an old result is not a new court.

Faster adoption: only if a **named** decision (new `D-*` / owner adoption) documents the looser gate **before** the default edit. Do not invent a speed path after seeing numbers.

## If a default change is actually authorized

1. Confirm TASK/AGENT_CURRENT allow a default change (a diagnostic-only slice does not; a newly named authorized route may).
2. New `EX-###` or documented fast-path id. Freeze analysis. Confirmation on **fresh** seeds, not the development cluster.
3. Route-required correctness in `CONSTRAINTS.md` (full mitsake pytest/native gate unless the baseline-failure exception applies and is disclosed). Do not weaken n, CI, matched-time, or adoption bars.
4. Append `DECISION_LOG.md`; update `CHAMPION_REGISTRY.md` id/behavior/HEAD/reproduce. Do not rewrite old DEC rows.
5. Follow root `AGENTS.md`: commit only after the relevant fully verified gate and stage explicit cycle-owned files; never `git reset --hard`, `git clean`, amend, or `git add -A`; failure uses scoped revert.

Strength court: `engine-strength`. Matches: `match-experiment`. Heuristic KEEP: `engine-performance`.
