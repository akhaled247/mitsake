# External OSS benchmark protocol (P2 / EX-042)

**Scope:** Compare champion `SearchAgent` vs a **pinned** Macondo or Quackle build as an **external process**. No importing their source into this repo.

## RNG and pairing (internal contract)

Aligned with `scrabble_engine.match_eval`:

| Field | Rule |
| --- | --- |
| Game *i* seed | `game_seed = base_seed + i` for `i ∈ [0, games-1]` |
| Starting seat | Agent A (`search`) starts on **even** game index |
| Search RNG | `SearchAgent(seed=game_seed)` for the search side; opponent slot uses `game_seed + 10000` when both are internal agents |
| Endgame | `wespa_double` (default) |
| Champion kwargs | `candidates=6`, `trials=4`, `reply_eval=max_score`, `rollout_utility=legacy`, `rollout_depth=1`, `reject_score_sacrifice_override=True` |

External engines **may not** share the same PRNG implementation. Any cross-engine claim must document:

1. Whether the same `game_seed` was passed into the external runner (and how).
2. Lexicon file / label on **both** sides.
3. Clock or move limits, if any.

**Verified 2026-10-16:** ENABLE1.kwg built with `wolges buildlex` from `lexicons/enable1.txt`; pilot game + prefix panel use CGP oracle (`scripts/ex042_macondo_panel.py`). Macondo does not share bag RNG; our `Game.new(seed)` owns tile order.

Until (1)–(2) are verified on a pilot game, treat cross-engine spread as **protocol UNVERIFIED** (no SC-2 claim). *(Pilot + prefix completed for ENABLE1 / v0.13.8.)*

## Lexicon (ENABLE)

This repo’s default is `lexicons/enable1.txt` (`enable1`). Macondo releases default to **NWL23** unless `DEFAULT_LEXICON` and a matching `.kwg` are configured ([Macondo manual](https://domino14.github.io/macondo/manual/)). Quackle ships Collins/NASPA binaries, not ENABLE.

**SC-2 on ENABLE** requires an opponent configuration that accepts the **same word judge** as our engine, or a documented CSW/NWL panel with lexicon label on every artifact (P3). Do not claim ENABLE-fair wins on NWL23-only runs.

## Harness commands

From `ai-vault-scrabble/`:

```text
# Seed manifest for opponent runs (held-out block in benchmark-seeds.md)
python scripts/run_bench_external.py manifest --base-seed 20261681 --games 20 \
  --json-out AI_Vault/experiments/bench-external/EX-042_manifest_20261681.json --overwrite

# After external per-game scores are collected (see schema below)
python scripts/run_bench_external.py merge \
  --manifest AI_Vault/experiments/bench-external/EX-042_manifest_20261681.json \
  --external-scores path/to/external_scores.json \
  --json-out AI_Vault/experiments/bench-external/EX-042_macondo_20261681_20games.json --overwrite
```

### External scores JSON (input to `merge`)

```json
{
  "games": [
    {
      "seed": 20261681,
      "score_search": 400,
      "score_opponent": 350,
      "source": "macondo-autoplay",
      "wall_seconds": 12.5
    }
  ]
}
```

`score_search` is always **our** `SearchAgent` total; `score_opponent` is the pinned engine. One row per `game_seed` in the manifest.

### Search diagnostics (M-71 / EX-043 panels)

When games are produced by `play_search_vs_macondo`, each `games_detail` row may include:

| Field | Meaning |
| --- | --- |
| `search_decisions` | SearchAgent `choose` calls this game |
| `depth2_cap_hits` | Decisions where depth-2 ms cap bound further trials |
| `depth2_cap_hit_fraction` | `depth2_cap_hits / search_decisions` |
| `depth2_trials_full` / `depth2_trials_fallback_depth1` | Cumulative depth-2 trial accounting |
| `search_rollout_elapsed_ms` | Sum of per-decision rollout wall ms |
| `mean_search_ms_per_decision` | `search_rollout_elapsed_ms / search_decisions` |

Merged / EX-043 JSON may add top-level `search_diagnostics` (panel roll-up of the same fields).

## Macondo (reference pin)

| Item | Value |
| --- | --- |
| Repo | https://github.com/domino14/macondo |
| Inspection commit | `14c080b57608` (2026-09-22, vault `OPEN_SOURCE_ENGINE_REVIEW_2026-10-13.md`) |
| Autoplay | Shell `autoplay` with bot codes (see Macondo `help autoplay` on installed binary) |
| Install | Release binary from project releases; not bundled in this repo |

## Quackle (optional second opponent)

| Item | Value |
| --- | --- |
| Repo | https://github.com/quackle/quackle |
| Inspection commit | `35e11bb21a3b` (2026-10-13, same review) |

## Artifacts

- Manifest + merged JSON under `AI_Vault/experiments/bench-external/`
- Results md: W–D–L, mean spread, CI, wall time, `git_revision`, lexicon label (EX-042 template)
