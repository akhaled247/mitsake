---
title: M-313 live reply-choice model feasibility preregistration
agent_load: optional
---

# M-313: live reply-choice model feasibility

**Registered:** 2026-11-06, before the response-rank audit. **Type:** offline diagnostic only; no strength panel or promotion.

## Question and motivation

M-215's replay-derived reply-choice fit had 22 training labels and four held-out labels; static max-score and equity reply models matched 0% of the observed replies in that small sample. M-310 contains 238 actual live Macondo replies across 20 games, with no replay outcome substitution. This audit asks whether those live actions, paired with public-consistent rack hypotheses, provide enough grouped evidence to evaluate a response-choice model.

## Frozen source and public-information rule

- Use only the M-310 live trace `M-310_live_collection_20266169.jsonl` and panel-valid game list. Keep all estimates grouped by game.
- Include an opponent reply only when it immediately follows a Mitsake search turn and the next Mitsake turn records Mitsake's current rack. That next rack is Mitsake's own private information at the reply state; it reveals no Macondo rack or bag order.
- Derive the live reply placement from the board delta. Verify legality and raw placement score against the live notation using Rust legal-move generation. Check telemetry's score delta separately because terminal settlement can add rack points.
- Derive the feasible hidden multiset from tile distribution minus public board and known Mitsake rack. Require its size to equal bag count plus the hidden rack size. Condition each sampled opponent rack on containing the played tiles, then sample the remaining old-rack tiles without replacement. Never use a hidden or inferred Macondo rack as ground truth.
- For each eligible reply, use exactly eight deterministic public-consistent rack hypotheses. Rank the observed move in each hypothesized rack's top 12 `equity_score_union` plays using the Rust generator. Do not tune the likelihood or fit a response policy on these same rows.

## Primary feasibility measures

Report scheduled/eligible replies, legal-and-score-valid replies, exclusions and reasons, represented games, valid hypothetical racks per reply, actual reply top-12 coverage, and actual reply rank distribution. Summarize ranks first within game, then across games; do not treat eight rack draws or multiple turns as independent games. No strength, causal, or out-of-sample calibration claim is permitted.

The audit supports a future grouped response-model study only if at least 100 replies across at least 15 games validate, at least six rack hypotheses are valid for 80% of eligible replies, and the actual move is present in the generated top 12 in at least 70% of valid rack worlds. Otherwise do not fit a response model from this corpus.

## Limits

The eight hypotheses are uniform public-consistent old-rack draws conditioned on the played tiles. They are not posterior truths and do not reproduce Macondo's hidden-information policy. The candidate ranker is Mitsake's current `equity_score_union`, not Macondo's private evaluator. The sample comes from one opponent configuration and 20 games. This feasibility gate authorizes no engine change; a model that passes still requires a new hypothesis, fresh seeds, and matched-compute strength testing.

## External mechanism

Macondo's [AI explainability manual](https://domino14.github.io/macondo/manual/ai-explainability.html) describes comparing a played move with alternatives even when the played move would not be in the ordinary candidate cut, and separately reports whether a rack inference changes the recommendation. That provides a useful action-audit design, not evidence for transferring Macondo's implementation. The M-313 audit implements only a small public-rack-hypothesis feasibility check; no Macondo source or hidden state is used.

