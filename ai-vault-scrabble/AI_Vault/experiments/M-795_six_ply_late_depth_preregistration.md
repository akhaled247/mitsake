# M795 preregistration: six-ply parallel late-depth continuation

**Status:** preregistered algorithm/correctness experiment; implementation not yet changed, no seeds reserved or invoked. No promotion/default change.

## Motivation and hypothesis

M793 verified that a parallel four-ply worker reproduces the serial evaluator on identical worlds. M794 then compared that opt-in schedule with fixed depth two on eight fresh SIMMING clusters. The adaptive arm's spread gain was +6.0 (95% cluster-t interval [-26.32,+38.32]), below the frozen advancement gate; absolute superiority was also inconclusive. Four-ply depth activated on only 13/180 search decisions, with no cap hits/fallbacks. This does not establish improvement or falsification. The transfer from Macondo v0.13.9's `simPliesFor` schedule uses the remaining unseen-tile horizon in the 9-14-unseen phase; M794 capped the continuation at four plies.

**H1:** On the same 9-14-unseen states, extending a sampled continuation from four to six plies captures additional opponent/own tactical replies and improves general game spread against pinned Macondo v0.13.9 SIMMING_BOT. The six-ply treatment must pass the same development gates as M794: treatment-minus-control mean spread >=+8 points with two-sided 95% seed-cluster t lower bound >0; treatment absolute mean spread >=+10 with lower bound >0; and one-sided 95% upper bound on mean log treatment Mitsake decision-wall / Macondo decision-wall <0. A positive mean without these gates is not advancement.

## Algorithm and comparison

- Control is the frozen M752 package: NWL23, 12 root candidates, 16 trials, depth two, 6,000ms rollout cap, `equity_score_union`, uniform hidden-rack sampling, max-score reply, legacy spread utility, uniform allocation, flat clock, legacy-fixed parallel worker, exact-endgame threshold 6.
- Treatment is identical except that, when `9 <= bag_count + opponent_rack_size <= 14`, the post-root continuation performs six alternating plies (opponent, own, opponent, own, opponent, own). Else it remains depth two. The root action, candidate set, sampled hidden rack and residual draw order are unchanged. This changes only the late continuation horizon from four to six relative to M794.
- Preserve current exact-endgame and one-bag dispatch. Any interrupted six-ply world contributes no partial value and uses the existing legal fallback; preserve RNG rollback. No production defaults or champion change.
- If Tier 1/2 passes, use eight fresh seed clusters beginning at 20297469, two seat-swapped games per arm per cluster, alternating arm order and preserved initial racks/ordered bag. Pinned Macondo v0.13.9 SIMMING_BOT uses 16 simulation threads; Mitsake uses 16 workers on the same machine. Total 32 games. Require >=7 integrity-valid clusters. Stop at first integrity failure, 1,900s/cluster or eight hours total; no retry/replacement/pooling.

## Correctness and feasibility gates before any seed reservation

1. Extend identical-world serial/parallel parity to six plies for legal positions spanning bag counts 2-7, including blank draws, partial rack refills, passes/no-play, bag exhaustion and terminal play. Assert exact value parity and tile conservation after every simulated ply, including the final own move.
2. Force interruption after each of six plies. Require incomplete workers to return no value; serial interruption must preserve the legal fallback and final RNG state. Exercise an actual zero-cap parallel call and confirm legal fallback/counters.
3. Add boundary checks that effective depth is six only for unseen 9-14 and depth two otherwise; option remains off by default and rejects incompatible configurations.
4. Run targeted Rust and Python correctness checks, `cargo check`, release extension rebuild, and the full `test_depth2_rollout.py` suite. No unrelated regression or champion/default change.
5. Run a 12-position seedless NWL23 pilot with the same 16-worker, 12-candidate, 16-trial, 6,000ms court. Require all actions legal, depth six on every eligible position, depth two on controls, zero partial values, no >250ms cap overrun, and <=5% eligible-decision cap/fallback rate. Report decision wall/CPU and actual effective-depth counts. This pilot is feasibility only.
6. Only after these gates, freeze all source/config/binary/assets, run exact-command zero-game preflight, verify seed freshness, then create a separate M795 reservation for 20297469-20297476. If a gate fails, do not reserve seeds or run matches.

## Strength analysis

Use seed cluster as the independent unit. Per-cluster treatment-minus-control outcome is the difference in mean spread over the two seat-swapped games; report the mean and two-sided 95% Student-t interval. Treatment absolute strength is its two-game mean spread per cluster, with two-sided 95% cluster-t interval. Efficiency is per-cluster log of total treatment Mitsake decision-wall milliseconds divided by total Macondo decision-wall milliseconds across the treatment games; report geometric ratio and one-sided 95% Student-t upper bound on mean log ratio. Apply the three conjunctive gates stated above. Also report process CPU, helper CPU, control ratios, game wall separately, active decision timing distributions, depth dispatch, completed/fallback trials and cap behavior. Same worker count does not imply equal CPU.

Freeze protocol, source hashes, opponent binary/config, NWL23 rules, master seed, criteria and analyzer before seeds. Progress records expose integrity/resource status only. Analyze once after collection closes or a frozen stop. Confirmation requires a fresh separate preregistration and untouched seeds; this screen cannot promote defaults/champion.

## Falsification and interpretation

With integrity passed, a paired-spread interval whose upper endpoint is <=0 contradicts this six-ply package's predicted comparative gain. An interval crossing zero is inconclusive. Failure of parity, conservation, interruption rollback, legal fallback or cap limits is an implementation/feasibility failure, not strategic falsification. Failure of any strength/absolute/efficiency gate means no selection. Do not tune or repeat on the same seeds.

## Provenance

Behavioral reference: Macondo v0.13.9 `ai/bot/elite.go`, `eliteBestPlay` phase routing and `simPliesFor`, https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go. Macondo is GPL-3.0; this is an attributed behavioral reimplementation and no code or lexicon data is copied. M792/M793 establish schedule feasibility and worker parity; M794 provides the underpowered directional screen and measured activation/cost context.
