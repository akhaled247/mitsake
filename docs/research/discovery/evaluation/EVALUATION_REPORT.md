# Empirical capability evaluation and overhead report

Date: 2026-12-26. Scope: lightweight paired comparison of the pre-existing
harness (baseline) against the enhanced discovery harness (new skill + reference
files + deterministic tools + transfer library). This is a **smoke-level
evaluation**, not a validation that the main research agent will produce
stronger Scrabble play (downstream experimental success is not yet measurable).

## 1. Design

- Two representative tasks:
  - **E1 — known-answer hidden-information math:** posterior after a public
    observation, expected values, best action, EVSI for a finite signal,
    and a variance-vs-bias conceptual claim. 16 deterministic points
    (`score_responses.py`), independent oracle.
  - **E2 — open-ended cross-domain transfer:** propose one genuinely different
    feasible direction to improve hidden-information Scrabble search given the
    closed recent experiments; structured output schema; 10 deterministic
    structural/schema/source/numeric checks plus six blinded qualitative rubric
    criteria (0–2 each, max 12).
- **Conditions:** fresh-context subagents; same inherited model/reasoning
  (`opencode-go/deepseek-v4.1-flash#high`, observed in local session store);
  same task prompt/schema and single response per cell; baseline received no
  new skill/tool instructions; enhanced was instructed to read the new skill and
  use deterministic tools where useful. No multi-turn iterations.
- **Deterministic-first scoring:** E1 is exact numeric; E2 has deterministic
  schema/source/threshold checks. A blinded LLM judge scored anonymized E2
  proposals P (baseline) and Q (enhanced) only on qualitative criteria; source
  authenticity was separately checked against OpenAlex/Crossref/arXiv metadata.
- **Not optimized against a fixed evaluation set:** these two tasks are a
  bounded probe and are not added to the main research loop or used as training
  targets. Task authoring may favor the new protocol (confound).

## 2. Results

### E1 (known-answer math; 16 points)

| Condition | Score | Notes |
| --- | --- | --- |
| Baseline | **16/16** | All posteriors, EVs, actions, EVSI, and bias-vs-variance answer correct |
| Enhanced | **16/16** | Same answers; no measurable quality gain on this task |

Both got exact fractions (`3/5`, `2/5`, `6/7`, `1/7`, `3/11`, `8/11`, `4/5`,
`1/5`) and correct claim=false with variance-not-bias explanation. The baseline
model is already capable of this known-answer calculation; the deterministic
tools remain useful as cheap verification/oracles for harder or consequential
derivations, not because the model cannot do simple Bayes.

### E2 (transfer proposal; deterministic 10 points + blinded rubric max 12)

| Condition | Deterministic structural | Source authenticity (separate) | Output size |
| --- | --- | --- | --- |
| Baseline | **10/10** | 4/5 identifiers verified; **1 wrong arXiv ID** (Russo best-arm cited as 1602.07905; correct is 1602.08448) | 16,500 chars (~2,198 words) |
| Enhanced | **10/10** | 2/2 verified (OCBA DOI + correct Russo 1602.08448) | 20,618 chars (~2,821 words) |

Both proposed the **same general mechanism family**: adaptive root-trial
allocation (baseline framed as Pandora/value-of-information/knowledge-gradient;
enhanced as OCBA/best-arm identification), citing real literature, numeric
falsification thresholds, bounded offline budgets, competing alternatives, and
explicit hidden-information/legality/clock/gate constraints. Neither is a naive
closed-route retune; both distinguish diagnostics from strength claims.

**Blinded qualitative judge (P=baseline, Q=enhanced):**

**Blinded qualitative judge:** a fresh-context blinded judge was launched with
anonymized P/Q proposals and the qualitative rubric; it had not returned a
usable verdict before this report was prepared (provider/turn stalled after
reading files). Its partial session counters are included in the overhead table
below; it is **not** used as evidence in the conclusions. This is a limitation,
and the judge is non-essential because the deterministic checks and source audit
are primary.

**Provisional harness qualitative review (non-independent):** both proposals
address the same general adaptive-allocation mechanism and score strongly on
transfer relevance, mathematical coherence, feasibility, novelty relative to
listed closed routes, falsification design, and risk awareness. No large
qualitative separation is claimed. Q has somewhat stronger falsification design
(split-half-stable 200-trial oracle and an equal-mean-rollout uniform control,
explicit `PCS>=0.90`/clock-reserve stopping) and correct source identifiers; P
is comparably strong theoretically (Pandora/EVSI framing) and includes more
sources, but contains one incorrect arXiv identifier and lacks an explicit
oracle-stability check. These are single-sample observations, not a reliable
effect estimate.

**Source audit details:** `evaluation/results/source_audit.json`. E2 uses
metadata only; no full texts were read for this evaluation. Baseline citations
Weitzman 1979, Chick & Gans 2009, Russo et al. 2018, Frazier 2018 verified; one
identifier mismatch as above. Enhanced citations verified. Enhanced explicitly
used local transfer record T01 and correctly cited OCBA; baseline independently
produced a related transfer from search/bandit literature.

## 3. Inference and context overhead

Raw token counters were read read-only from the local OpenCode `session_v2`
table after responses completed (same model; `cost` field = 0.0; no paid
fallback). Fields are processed input, cached input, output, and reasoning
tokens as recorded by OpenCode; token categories are not assumed additive
billing units.

| Run | tokens_input | tokens_cache_read | tokens_output | tokens_reasoning | Wall active (approx.) |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 baseline | 12,416 | 2,304 | 179 | 678 | ~6.5 s |
| E1 enhanced | 14,533 | 16,896 | 315 | 737 | ~7.9 s |
| E2 baseline | 12,606 | 2,304 | 3,862 | 20,783 | ~148 s |
| E2 enhanced | 39,779 | 267,776 | 14,743 | 7,809 | ~158 s |
| Blinded judge (stalled, partial) | 12,441 | 2,304 | 125 | 33 | ~3.6 s then no completion |

\* The harness-launched blinded judge did not complete (no usable verdict);
counters above are partial (its input included the rubric/proposals). Final
response length is unknown/stalled, so no judge score is used.

Findings:
- E1 enhanced added modest input/output overhead (~2.1k input, ~0.2k output,
  +16.9k cached input reads) for the same score.
- E2 enhanced consumed roughly **5–8× the processed token counters** of baseline
  and produced ~25% more output, because it read the skill/references/tools and
  invoked validation/search. This is a real allowance warning: use the full
  enhanced workflow only at **triggered strategic boundaries**, keep proposals
  concise, and avoid reading large files repeatedly.
- All evaluation runs were bounded fresh-context subagents (4 task runs + 1
  blinded judge); no paid inference; all used the same model. No production
  research or dashboard calls LLM/inference.

### Persistent and selective context overhead of the new layer

Measured files (estimated tokens = chars/4 heuristic, not a tokenizer):

| Artifact | Chars | Est. tokens | When loaded |
| --- | ---: | ---: | --- |
| Skill metadata description (advertised) | 662 | ~165 | Always in skill listing |
| Queued main-session directive | 1,146 | ~286 | One inbox message |
| `.opencode/skills/.../SKILL.md` | 8,785 | ~2,196 | Only when skill activated |
| `references/cross-domain-transfer.md` | 5,249 | ~1,312 | On demand |
| `references/mathematical-reformulation.md` | 4,519 | ~1,130 | On demand |
| `references/discovery-workflow.md` | 5,496 | ~1,374 | On demand |
| `PROTOCOL.md` | 10,120 | ~2,530 | On demand (project doc; not auto-loaded) |
| `TRANSFER_LIBRARY.md` | 4,607 | ~1,151 | On demand |
| `transfer_library.jsonl` (8 rows) | 20,681 | ~5,170 | **Not loaded wholesale**; CLI search returns top N rows |
| `CAPABILITY_AUDIT.md` / `EXTERNAL_RESOURCES.md` | 10,433 / 9,448 | ~2,608 / ~2,362 | On demand |

Deterministic tool overhead: `triggers` 0.18 s per invocation (3.3 KB JSON);
`transfer-search` 0.17 s (6.6 KB for limit=2); 15 tests run in 0.38 s. No
inference tokens, no external network. The main session receives only the skill
advertisement (~165 estimated tokens persistent while advertised) and one queued
directive (~286 estimated tokens) unless it activates the skill. The dashboard
remains separate and healthy.

## 4. Interpretation and limitations

- **No evidence that instructions alone improve simple known-answer math**: on
  E1 the baseline already scored 16/16. Do not claim smarter
  math from prompt elaboration.
- **Both conditions produced strong, similar-quality transfer proposals** on
  E2. The enhanced run added source/bookkeeping discipline (correct source IDs,
  explicit equal-mean uniform control, transfer-library linkage) and more
  detailed constraints/falsification, at substantially higher token cost. The
  blinded judge difference is small/sensitive to one sample; see above.
- **Sample size n=1 per cell**, one model, two harness-authored tasks, no
  repeated seeds or held-out task family. No inferential statistics; results are
  descriptive only. The task set is too small to establish generality and must
  not become an optimization target for the main research loop.
- **Confounds:** enhanced condition read more files and used more tokens/time;
  task-specific prompt wording differs by instruction to consult skill/tools;
  judge is an LLM and not ground truth; citation correctness was checked only at
  metadata level.
- **Downstream value unmeasured:** no new engine experiment or Macondo panel was
  run by this harness. Whether trigger-driven discovery produces stronger
  Scrabble play will be judged by normal downstream experiments/closeouts, not by
  this evaluation.
- Practical policy: activate the skill only on triggers/new directions/strategic
  synthesis, bound the divergent pass, use deterministic CLI tools for exact
  checks (cheap), and keep final proposals compact. Do not load all references
  or the full transfer library.

## 5. Files

- Tasks: `tasks/E1_hidden_info_math.md`, `tasks/E2_cross_domain_transfer.md`
- Rubric: `rubric.md`
- Scorer: `score_responses.py`
- Responses/results: `results/E1_*.json`, `results/E2_*.json`,
  `results/scores.json`, `results/source_audit.json`. An independent judge
  attempt (`judge_result.json`) is only present if it completed; see limitation
  above.
- Blinded copies: `judge/proposal_P.json` (baseline), `judge/proposal_Q.json`
  (enhanced)
