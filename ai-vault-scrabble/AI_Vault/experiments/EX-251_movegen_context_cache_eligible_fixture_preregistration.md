# EX-251 preregistration: eligible synthetic positions for context-cache timing

## Rationale

EX-250 stopped at its registered feasibility gate because the 12-word test lexicon produced legal opening moves for only 10/32 random racks. That is a fixture-generation failure: the cache is only called after a legal root candidate exists. EX-251 uses a deterministic, preregistered eligibility filter based solely on legal root availability, then tests the same cache behavior on a fresh stream. EX-250 seeds and outcomes are excluded.

This remains a local synthetic runtime diagnostic. It does not use NWL23, Macondo, official benchmark seeds, or match data. It cannot establish general play strength or promotion eligibility.

## Hypothesis and arms

For a position with at least one legal root, board-only anchor/lane context reuse during serial depth-2 max-score reply generation reduces full-decision wall time without changing selected actions or completed trial counts.

- Control: `search_depth2_movegen_context_cache=False`.
- Treatment: same config with the option `True`.
- Both: fixed seed 245, 12 candidates, 8 trials, serial Rust depth-2, 1,000 ms cap, `equity_score_union`, exact endgame disabled.
- Lexicon: the fixed 12-word test lexicon listed in the EX-250 preregistration.

## Position selection and schedule

Scan `Game.new(lexicon, seed=s)` for each integer seed `251001 <= s <= 251256`, in ascending order. Retain the first 32 seeds whose initial public view has at least one legal play under the test lexicon, as determined by the existing Python `generate_plays`. This selection uses no timing, treatment, search, or cache telemetry. If fewer than 32 eligible positions are found, stop before measurement and record fixture infeasibility.

For each retained position collect three paired calls. Warm both arms once on an excluded warm-up view. Alternate arm order by position/repetition parity. Record full-decision wall nanoseconds, selected move, full/fallback trials, cap status, cache builds/reuses, candidate count and eligibility proof. Preserve scan count and rejected seed list.

## Gates and falsifiers

Validity requires zero paired move/trial/cap mismatches and cache reuse on at least 24/32 positions. A validity failure ends interpretation. Primary metric is geometric mean of position-cluster geometric treatment/control wall ratios. A practical local speed signal requires ratio <=0.90 and a position-cluster bootstrap 95% upper bound below 1.00. Failure means this cache setup has not met the prespecified useful-speed target on eligible synthetic openings; it does not disprove caching in other phases.

Even a pass authorizes only a source review for a realistic, permitted follow-up. It does not authorize official seeds, a Macondo match, use of NWL23 assets, default changes, or a strength claim.

## Reproduction

From `mitsake/` with the existing Python 3.13 environment and installed Rust extension:

```powershell
..\.venv\Scripts\python.exe scripts\ex251_movegen_context_eligible_microbench.py --output ..\ai-vault-scrabble\AI_Vault\experiments\EX-251_movegen_context_cache_results.json
```

No official seed ledger entries are consumed.
