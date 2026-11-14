# M514 preregistration: 20-pair fixed-four-world exploration confirmation

**Date:** 2026-11-13. **Class:** independent exploration confirmation; not an official Macondo ladder panel or promotion court.

## Hypothesis

M513's five-pair screen favored `counter_search_expected4` over score-only at equal 1,200ms Mitsake decision budgets (paired mean +88.4, t95 CI -52.0 to +228.8, 4/5 positive). M514 tests whether that positive direction replicates on a fresh, larger paired cohort. H514 predicts a positive treatment-minus-control spread under the same opponent and compute configuration.

## Frozen comparison

- Control: EX-182 Rust settings with `--search-depth2-inner-eval score`.
- Treatment: identical settings with opt-in `--search-depth2-inner-eval counter_search_expected4`.
- Both arms: NWL23; depth 2; eight trials; 12 root candidates; `equity_score_union`; max-score reply; legacy transition and rollout utility; uniform rack model/allocation; spread objective; exact endgame threshold 6; 1,200ms rollout-depth cap and total decision deadline with 300ms reserve; warmed native search; retain last completed legal action on exact timeout; root order 0.
- Opponent: Macondo v0.13.9 `SIMMING_BOT`, NWL23 with explicit `MACONDO_DEFAULT_LEXICON=NWL23`, one thread, 3,000ms decision context; pinned executable/data/helper and deterministic M514 helper seed stream.
- Twenty common fresh seeds **20269593-20269612**. Each arm plays each seed once, with the same search seat assignment for each matched seed. Total: 40 games. No retries, replacements, or pooling with M513.
- Combined wall cap: **14,400 seconds**. Preserve complete panel JSON, turn traces, per-turn timings, logs, and supervisor outcome. Any illegal/incomplete game, wrong setting/version, helper panic/timeout, or cap expiry invalidates paired strength inference and retires the full seed block.

## Analysis and confirmation rule

Primary: paired per-seed treatment-minus-control Mitsake spread; report mean and two-sided paired t 95% CI with df=19, plus positive/negative/tied pair counts. Also report each arm's mean and 95% interval, W-D-L, seat distribution, completed depth-2 trials/fallbacks/cap hits, per-decision time quantiles, helper timings, and wall time.

The exploration hypothesis is **confirmed for this opponent/configuration only** if the integrity checks pass, paired mean is positive, and the paired 95% CI lower endpoint is above zero. Otherwise classify the result as not confirmed or invalid according to the integrity outcome. No post-result changes to seeds, method, opponent, compute caps, metric, or rule.

Even a positive confirmation is discovery evidence only. It does not clear an S4 rung, satisfy the frozen EX-182 significant-win gate, authorize promotion/default/champion changes, or establish strength against other opponents. Any promotion attempt requires a separately locked candidate and fresh official-court preregistration.

## Reproduction and freeze

Freeze the v0.13.9 data/helper, release extension, panel runner, M514 supervisor, analysis script, and this preregistration before outcomes. Run `mitsake/scripts/m514_four_world_response_20pair_confirmation.py` with the frozen 20-game-per-arm configuration and 14,400-second cap. Output names must be unique and overwrite-protected.
