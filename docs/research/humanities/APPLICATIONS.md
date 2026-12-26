# Concrete applications and preliminary evidence

These examples use real repository/artifact evidence to test whether the
humanities/expertise lens produces **new distinctions, better formulations, or
testable hypotheses** rather than decorative language. They did not modify the
engine and do not establish playing-strength gains. Structured examples live in
`docs/research/humanities/examples/`.

Deterministic validation commands:

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
& $py docs\research\tools\humanities_reasoning.py ach --file docs\research\humanities\examples\ach_m1466_m1468.json
& $py docs\research\tools\humanities_reasoning.py check-argument --file docs\research\humanities\examples\argument_m1464_m1465.json
& $py docs\research\tools\humanities_reasoning.py check-case --file docs\research\humanities\examples\case_pernoctated.json
```

All three examples validate with zero errors/warnings; ACH prints a transparent
matrix summary and caveat.

## 1. Abduction + ACH: why did paired sampling screen pass then fail?

**Observation:** M1466 screen (20 clusters/arm) showed +0.1125 MP for
common-rack paired trial sampling, CI [-0.0625,+0.3000], audits/freeze passed;
M1468 fresh 60-cluster confirmation showed -0.0250 MP, CI [-0.1417,+0.0833],
audits/freeze passed. Both CIs included zero. M1464 had shown 4-trial selection
instability with mostly idle clock; M1465 uniform 6x16 also failed (-0.0375 MP).

Five mechanism-distinct explanations were entered in
`examples/ach_m1466_m1468.json`: H1 real replicable gain; H2 screen noise/winner's
curse; H3 context/phase/opponent-dependent effect; H4 utility/model bias
dominates variance reduction; H5 process/implementation artifact. Consistency
ratings came from the public audit/result records; they are judgments, not
probabilities.

ACH summary (5 evidence items, unit weights; full JSON available with `--json`):
- Fewest inconsistencies: H4_model_bias, H2_screen_noise, H3_context_dependent
  (all 0 inconsistencies; H4 had 4 consistent ratings, H2/H3 3 each).
- H1_replicate and H5_process_artifact each had 1 inconsistency (M1468 for H1;
  passed audits/freeze for H5); all five evidence rows were diagnostic under the
  supplied ratings.
- Tool caveat (also printed): ACH ranks consistency with listed evidence only;
  it is not a probability or proof and does not verify the evidence itself.

**Useful result:** This does not "prove" H4, but it prevents a common premature
inference ("M1466 passed, so mechanism worked and confirmation was unlucky" or
"M1468 failed, so only noise remains"). It keeps **model/utility bias**,
**screen noise**, and **context dependence** live. It yields a discriminating
research question: what public-position feature or utility calibration would
predict when pairing helps, and what paired measurement separates variance
reduction from utility error? Any follow-up must avoid retuning the closed route
and follow existing gates.

## 2. Argument reconstruction: M1464 instability → 6x16 trials

`examples/argument_m1464_m1465.json` reconstructs the implicit inference:
observed seed instability and idle clock → uniform more trials should improve
match points. Reconstruction exposes implicit premises:
- the high-trial/reference action is closer to optimal terminal play;
- selection variance (not utility/model bias) is the dominant lost-match-point
  cause;
- more trials do not harm through changed actions/clock/correlations.

M1465 then supplies direct empirical counter-evidence: 6x16 failed its screen
(delta MP -0.0375, CI crosses zero; audits passed; game-total Search time ~3.7x
control), while M1464 was retrospective/outcome-conditioned diagnostic evidence,
not a causal strength result. Qualifier/conclusion: the simple uniform-trial
claim lacks support on that cohort; variance reduction remains a hypothesis only
when separated from model bias, allocation, and terminal objectives.

**Useful result:** an explicit, compact map of premises/implicit premises/scope
prevents proxy-to-strength leaps and clarifies what a new attempt must falsify.
Validation `check-argument` returned `ok=True` (0 errors/warnings). This
complements `discovery_tools.py validate-proposal` (which validates a new
proposal) by auditing an existing inference.

## 3. Case-based precedent: PERNOCTATED and candidate completeness

`examples/case_pernoctated.json` analyzes the public 2024 (P)ERNOCTA(TED)
example as reported by Fatsis/Defector: reported rack ACENORT, board anchors
P/TED/NON, listed obvious 7-8-letter alternatives scoring 70-89, chosen 11-letter
bridge/hook scoring 92 (reported; not independently replayed).

- **Observable facts** vs **interpretation**: the board/report describes a play;
  it does not reveal private cognition or prove optimality.
- **Material differences from Mitsake:** complete legal generator/lexicon already
  removes human retrieval limits; a single highlight is not a base rate; the
  opponent's previous leave was specific; no raw replay/timing verification here.
- **Competing explanations:** long-word/spatial recognition; exhaustive legal
  search if the move is generated; candidate-pool pruning omission; opponent
  leave luck.
- **Transfer hypothesis (HU-03, speculative):** audit whether Mitsake's candidate
  pool/ranking excludes legal bridge/hook moves that exhaustive move generation
  contains and a high-budget/reference evaluation values.
- **Cheapest falsifier:** on ≤30 frozen public roots, ≤30 CPU-minutes, compare
  candidate-pool support against exhaustive legal moves and reference value;
  reject this lead if <5% roots have an omitted legal move with ≥+10 reference
  points. No Macondo seeds or engine edits; avoid reopening the closed spatial
  proposal or retuning the inconclusive **EX-262 strategic action abstraction**
  feature-diversity pool (which already tested a feature-diverse candidate
  abstraction with compute/replay limitations). The new question here is
  specifically **whether high-value legal bridge/hook moves are omitted from
  candidate support at all**, not feature-diversity selection; verify with
  `research_evidence.py related EX-262` before any route.

`check-case` returned `ok=True`. The useful outcome is a bounded audit, not a
claim that human-like recognition should replace search.

## 4. Defamiliarization + conceptual blend: rack as a portfolio of future actions

- **Conventional frame:** a rack is 7 tiles; evaluate immediate score + leave.
- **Defamiliarized frames:** rack = collection of conditional future actions;
  move = commitment altering future accessibility; board = landscape of
  reachable premiums/hooks/dependences; opponent move = state change + ambiguous
  evidence.
- **Blend (Rack × Options portfolio):**
  1. Inputs: tile multiset + board/remaining unseen distribution; options
     portfolio with uncertain payoffs/expiry.
  2. Shared structure: limited resources, future state-dependent payoff,
     optionality, opportunity cost, uncertainty.
  3. Emergent structure: **future-action density / conditional accessibility**
     (which next-turn actions remain available under legal draws/opponent
     denial), not captured by static leave alone.
  4. Newly expressible: options destroyed or created by a move; asymmetric
     opportunities available to opponent; expiry as bag depletion/board closure.
  5. Operational translation/test: define public-state features (one-tile hook/
     extension counts, premium access, opponent reply threat, move-induced
     opportunity loss), check hidden-info safety, test incremental prediction of
     heldout reference decision value/regret beyond static equity/leave. Failure
     modes: double-counting leave, cost/clock, hidden-info leakage, overfitting
     the proxy. Reject if no incremental value on heldout roots.

This is **SPEC/ADAPT**, not an engine feature claim; it generated HU-02/HU-10 and
a concrete falsification path.

## 5. Close reading/source criticism: expert endgame claim vs peer-reviewed study

- Defector/elbbarcs reports 11 errors/919 endgame moves (1.2%) for Nigel vs
  top-10 opponents 202/432 and ~4x Quackle errors; page disclaims transcription
  errors, excludes stuck moves, covers selected 2006-2020 English dictionaries,
  and compares Quackle only on moves Nigel played. It is a secondary/fansite
  computation, not peer-reviewed or independent raw replication.
- Tuffiash et al. 2007 is peer-reviewed but cross-sectional/lab task based on 40
  tournament players; it shows domain-specific task/practice associations, not
  a memory/decision mechanism or engine recipe.
- Close reading therefore yields two distinct hypotheses: (a) endgame accuracy
  gap worth auditing in Mitsake (M1438 exact coverage 10/40; M1464 bag0 loss net
  -20.2); (b) avoid copying "memorize lexicon" because complete movegen/lexicon
  already removes that bottleneck and endgame error metric depends on oracle.
- It also prevents claiming human expert behavior is universally optimal or
  inferring private mental states from public play.

## 6. Deliberate practice / adaptive expertise applied to position lab

Existing position lab (59 public records: 43 exploratory, 16 heldout, 0
validation) supplies reproducible public positions with splits/categories. The
humanities/expertise lens adds a **curriculum requirement** rather than human
ritual:
- organize positions by targeted difficulty/uncertainty (high seed/world action
  variance, representation disagreement, endgame boundary, historical failure)
  with exact/reference feedback where available;
- preserve independent validation/held-out splits and provenance; do not
  category-leak across splits;
- measure information gain per local CPU/allowance and downstream transfer on
  independent cases, not number of positions or repetition.
This remains a backlog item (HU-07); no automated mining of DP-specific sources
was added in this pass.

## 7. What is preliminary evidence of usefulness?

Positive (bounded):
- Deterministic ACH/case/argument tools validate real examples with zero
  errors/warnings and produce reproducible structured outputs (`ach` matrix
  ranking/diagnostic evidence; `check-argument`; `check-case`); 5 new unit tests
  pass, total tools tests now 17.
- Applied examples produced **previously less explicit distinctions**:
  multiple live explanations for M1466/M1468 discrepancy; implicit premises in
  M1464→M1465 inference; structural vs visual precedent differences (PERNOCTATED
  vs complete engine lexicon); operational translation of a poetic
  defamiliarization into hook/opportunity features and a falsifier.
- No new engine/default changes, no new dependencies, no extra inference calls
  required by the tools.

Limits / not demonstrated:
- No measurement of improved main-agent research outcomes or engine strength;
  examples are qualitative/retrospective and partly authored with knowledge of
  the outcomes (hindsight risk).
- ACH ratings are subjective; "diagnostic evidence" depends on supplied matrix;
  it is a reasoning aid, not empirical validation.
- Humanities/interpretive methods can generate unconstrained prose; the skill's
  strict requirement to translate to variables/falsification and label evidence
  status is a discipline, not a guarantee of useful novelty.
- Validation split in position lab remains empty; no new expert-game corpus was
  downloaded/coded; public expert evidence remains secondary/anecdotal except
  Tuffiash 2007.
