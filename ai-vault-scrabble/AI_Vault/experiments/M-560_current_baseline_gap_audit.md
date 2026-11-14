# M560: current baseline and strength-gap audit

**Class:** read-only evidence audit. No seeds, engine changes, or promotion claims.

## Authority and configuration

- `CONSTRAINTS.md`, the active `NWL23-MACONDO-ELITE` loop, and the owner-amended rung-13 spec govern this work. Rung 13 remains blocked. EX-182 remains the formal promotion reference; promotion requires mean spread at least +8 and a 95% confidence interval lower bound above zero on the registered confirm.
- The frozen EX-182 court is Rust, depth 2, 1200 ms rollout cap, 12 candidates, 8 trials, `equity_score_union`, `max_score` reply, and `legacy` rollout utility.
- The current `SearchAgent` constructor and panel CLI defaults are different: depth 1, 6 candidates, 4 trials, 2500 ms depth cap, `equity` candidate pool, `max_score` reply, and `legacy` utility. EX-182 is a benchmark override, not the runnable constructor default.
- `CHAMPION_REGISTRY.md` says it was last updated 2026-10-16 and names an older ENABLE depth-1 champion. It is stale for identifying the active NWL23 rung-13 promotion reference. This audit does not silently rewrite champion identity; the authoritative present claim is that EX-182 remains the frozen promotion court and rung 13 is blocked.

## Latest strength evidence found

| Evidence | Conditions | Result | What it supports |
|---|---|---|---|
| EX-182 confirm | 10 games vs `macondo-simming`, NWL23, frozen court | Mean +15.3; 95% CI [-58.7, +89.3] | Direction is positive but highly uncertain; not a `significant_win` |
| M500 | 200 games vs Macondo v0.13.9 `FAST_ML_BOT` / `macondo-tf`, alternating seats | Mean Mitsake spread -7.73; t95 [-20.71, +5.25]; 88-2-110; no truncations | Direct matchup remains inconclusive; this is not the official rung-13 opponent/version |
| EX-277 | Five paired games vs `macondo-simming`, 6s treatment/control | Paired delta -50.8; t95 [-193.33, +91.73]; treatment used 27.28% less search time | Diagnostic only; compute-match gate failed, so no equal-compute strength conclusion or confirm |
| M505/M506 | Independent seat assignment / held-opening-rack diagnostics vs `macondo-tf` | Seat effect supported; M506 held-rack result had one-pair attrition | Seat and first-move effects are real variance sources; balanced-seat pooled results remain the right primary estimand |

These results do not demonstrate competitive superiority. The official rung-13 reference is underpowered at 10 games, the latest larger direct matchup is against a different Macondo bot, and the latest simming screen is compute-confounded.

## Largest evidence-backed algorithmic limitation

M-215's reply-calibration work reported exact reply-move agreement of 0% for the `max_score` response policy and 4.55% training / 0% on four held-out rows for `max_equity`. The `max_score` action also differs by definition from the competitive policy used by Macondo. This is a concrete model mismatch signal, but exact move agreement is too strict to establish harmful value error, and the holdout was tiny. Do not tune or replace the reply model from this evidence alone.

The result is consistent with the 2007 primary Scrabble opponent-modeling paper: it conditions simulations on rack likelihood inferred from an opponent's past move choices. That mechanism is not a result for Mitsake. Mitsake's later rack-inference action-value probes M552/M553 failed their one-reply gate, so repeating rack inference unchanged is not justified. The next useful falsifier is to measure *value loss* from the current reply approximation on fresh public states, not exact action identity.

## Competing explanations retained

1. **Response-policy mismatch:** sampled opponent replies use an immediate-score proxy that poorly represents Macondo simming choices, and sometimes changes root decisions materially.
2. **Root/value-objective mismatch:** the candidate pool ranks by equity while the depth-2 legacy rollout uses score minus reply score plus leave; the inconsistency may select a weak root even with a reasonable reply.
3. **Compute allocation and evaluation noise:** capped rollouts, search-clock variation, and first-move advantage obscure candidate effects; EX-277 specifically failed compute matching.
4. **Rack belief is not the main missing component:** recent inference improved some hidden-rack signals but failed the M552/M553 action proxy; hidden-state accuracy need not improve decisions.

## Selected next diagnostic

M561 should collect a fresh, frozen public-state cohort from the official NWL23 `macondo-simming` matchup and audit reply-model **score/value regret** under the observed opponent rack when available. Compare `max_score`, `max_equity`, and the actual Macondo reply using the same legal candidate set. Report exact-move agreement only as a secondary descriptor. Stratify by game phase and reply-score gap; use game-clustered uncertainty and a held-out game split. First verify that the collection path can capture the opponent rack without leaking hidden state into the acting Mitsake policy. If rack capture is unavailable, narrow the claim to public-state action/score calibration and do not label it rack-conditioned regret.

This is a diagnostic, not a strength panel. It can distinguish a harmless move-identity mismatch from a strategically large response error before another response-policy implementation or competitive screen. Existing M552/M553 positions are development-only and must not enter confirmation.

## External primary source

Richards and Amir, [Opponent Modeling in Scrabble (IJCAI 2007)](https://ijcai.org/proceedings/2007/239). Transfer note: infer opponent-rack likelihood from observed move choices, then bias simulated opponent racks; their mechanism assumes a move-selection model. The smallest Mitsake test is a fresh comparison of score/value regret for the existing response proxy against observed competitive replies. M552/M553 caution that better rack inference alone has not shown action value here.
