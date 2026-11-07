# EX-227 preregistration: branch-complexity clock allocation

## Hypothesis

The fixed 1,200 ms depth-2 budget is spent uniformly even though root positions vary in branching and move ambiguity. Allocating more of the local search budget to positions with many legal moves and a narrow top static-equity gap, and less to positions with few choices or a decisive gap, will improve decisions against nested Macondo simming without changing the evaluator or hidden-rack model.

## Single primary intervention

Add opt-in Rust `search_clock_policy=branch_complexity`. Let `n` be the number of all legal root plays before candidate truncation. Let `g=max(0, E1-E2)`, where `E1` and `E2` are the highest and second-highest static equities over all legal root plays. Set:

`effective_cap_ms = base_cap_ms * clamp(0.5, 1.5, sqrt(n / 12) / (1 + g / 20))`

The cap policy uses only this formula. It changes the local depth-2 cap from the registered 1,200 ms base to a bounded 600–1,800 ms per decision. Every other court setting remains the EX-182 lead: Rust, depth 2, candidates 12, trials 8, `equity_score_union`, uniform opponent rack, legacy transition, spread objective, max-score reply, exact endgame threshold 6, score-sacrifice guard on. No EX-222/223 tuning, rack-stratification, candidate/trial allocation, or evaluator change.

## Panels and gates

- Seeds reserved first: SC-RUN `20264056–20264060`; if eligible, 20-game confirm `20264056–20264075`; hasty-cgp guardrail `20264076–20264080`.
- Run full pytest before implementation and after release build. No Macondo panel during pytest.
- Screen is crushed at mean spread ≤−40 or score rate ≤.15. A crushed screen gets no confirm.
- Confirm clears only at mean spread ≥+8 and 95% CI lower bound >0. Significant loss is mean ≤−8 and CI upper <0; otherwise ambiguous.
- Record per-decision effective cap distribution, cap-hit fraction, mean search time, score rate, exact-endgame diagnostics, JSON revision, dirty-tree status, exact CLI and complete same-seed replay timelines. Guardrail is diagnostic only.
- On any timeout, consume the entire assigned block. No seed reuse.

## Provenance

Transfer motivated by Šolak and Vučković, [*Time Management During a Chess Game*](https://journals.sagepub.com/doi/10.3233/ICG-2009-32403), and the position-feature analysis in [*Time Management in a Chess Game through Machine Learning*](https://cis.temple.edu/~jiewu/research/publications/Publication_files/Paper_Guga.pdf). Mechanism only; no source code or chess data copied.
