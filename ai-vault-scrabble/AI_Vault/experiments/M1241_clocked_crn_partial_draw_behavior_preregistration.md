# M1241 preregistration: clocked CRN partial-draw behavior

## Question and prior evidence

Does the M-1005 treatment (common random numbers plus native partial opponent-rack draws) improve root choice quality when both arms obey the live 2,000 ms rollout cap and may return a legal best-so-far/fallback action? M1240 stopped after two positions on a work-counter check and emitted no quality data. A separate smoke check subsequently showed that `equity_score_union` with six requested candidates creates eight actual roots: eight visits × four trials = 32 completed depth-2 evaluations, while the bridge's `simulations` field reports the configured 6 × 4 = 24. Thus M1240's expected 24 completed-work count was invalid; its stop cannot establish a cap, fallback, or search failure. M1241 corrects the support/work accounting prospectively and does not reinterpret or reuse M1240 positions.

## Cohort and arms

Use 12 fresh NWL23 local positions generated from `Game.new(seed)` followed by four `GreedyAgent` plies, with seeds `124030001`–`124030012`. Use acting-player rack and board only. No exclusions or replacement seeds. Control and treatment both request six candidates from `equity_score_union`; the union may produce more than six actual roots. Require both arms' ordered root support to match the regenerated frozen union support for that position, with at least six unique roots. Report actual `depth2_candidate_visits`; each arm requests four depth-2 trials per actual root. Do not use the configured-product `simulations` field as completed native work. Both arms use Rust, 2,000 ms rollout cap, max-score reply, legacy spread utility, serial search, and exact endgame threshold six. Control uses independent full-pool opponent-rack draws. Treatment changes only paired common-random-number sampling and native partial opponent-rack draws. Both arms receive the same per-position search seed and same clock cap. Alternate execution order by position: control then treatment for even zero-based position index, treatment then control for odd index.

## Decision and clock handling

Deadline truncation is part of the treatment being measured. Record for each arm: selected-action opaque hash, full decision wall and CPU, full depth-2 trials, depth-1 fallback count, cap flag, partial-draw activation, and legality. Do not require the requested 24 trials to complete. Persist a progress record after each arm with flush/fsync, then a paired record after both arms. A missing/illegal action, non-finite held-out value, duplicate/partial input position, or serialization failure is an integrity stop; retain completed progress and emit no summary.

## Independent held-out quality measure

For every legal static root in that position's `equity_score_union` support, evaluate 64 identical opponent-rack worlds generated from an RNG domain independent of both searches. Use native one-reply `score - opponent max score + KLV2(leave)` values. For each selected arm action, regret is the best support-root mean minus its selected-root mean. The primary is control regret minus treatment regret averaged across 12 seed positions. Bootstrap 20,000 times across the 12 position seeds, fixed RNG seed `12403001`; report two-sided percentile 95% CI. Report action changes, root support hashes, per-arm completed work, fallbacks, cap flags, decision wall and CPU.

## Gates and interpretation

All 12 positions must complete integrity audits and all held-out worlds must be finite. Require native partial-draw activation on at least 10/12 treatment positions. Advance to a separately preregistered external-strength route only if treatment changes at least 2/12 roots, mean regret reduction is at least +0.25 points/view, the bootstrap lower bound is >0, candidate/control root-wall geometric mean is <=1.0, and the worst position wall ratio is <=1.5. Do not pool with M1240 or M-1005. This is a frozen-position pre-screen only; it cannot establish strength, authorize a default, or consume official match seeds.

Persist preregistration, runner, source/native/lexicon hashes, position hashes, and durable per-arm progress. Do not persist racks, boards, move identities, or hidden state. No tuning, rerun, or gate changes after examining results.
