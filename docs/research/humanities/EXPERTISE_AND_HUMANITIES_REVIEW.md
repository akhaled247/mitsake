# Humanities, expertise, and cognition review for Mitsake research

Date: 2026-12-26. Scope: evidence-grounded review of expert Scrabble performance,
cognitive/expertise research, and humanities/social-science methods that may
complement existing STEM/mathematical discovery infrastructure. This review is
a **hypothesis and method source**, not an engine claim or a psychological
assessment of any player or model.

Evidence labels used throughout:

- **EMP** — empirical study (specific samples/design; not automatically universal).
- **REP** — meta-analytic/replicated/consistent empirical finding.
- **THEORY** — theoretical cognitive/psychological model.
- **INTERP** — interpretive/philosophical/humanities framework (not empirical proof).
- **ANEC** — public report, interview statement, analyst observation, or single case.
- **SPEC** — speculative analogy from another domain.
- **ADAPT** — proposed computational/engineer adaptation requiring validation.

## 1. Method and evidentiary limits

Sources checked 2026-12-26: OpenAlex/Crossref/PubMed/arXiv metadata and
abstracts; OpenLibrary for books; primary public articles (Defector/Fatsis 2024,
ESPN 2019, FiveThirtyEight 2014 archived); the elbbarcs.com endgame analysis
page; CIA Heuer page; OpenCode/repo research records for Mitsake context.
No raw Nigel Richards game archive was independently downloaded/reconstructed
for this review; no tournament footage was coded; no player was interviewed or
assessed clinically. Public reporting and fan/analyst computations are labeled
**ANEC** even when they report quantitative statistics. We do not infer private
mental states, neurological traits, or cognitive mechanisms of players. Repo
prior-work check via `research_evidence.py` found **EX-262 strategic action
abstraction** (feature-diverse candidate-pool selection; outcome **inconclusive /
no adoption**, treatment −42.60 spread vs control with compute overrun and
replay caveats): it is prior art for feature-based candidate abstraction and must
not be retuned or duplicated; HU-03/HU-06 below are framed as materially
different questions and require checking that evidence before any route.

## 2. Expert Scrabble performance: observable evidence

### 2.1 Nigel Richards: reported record and observed behavior

- **Reported public record (ANEC/archival):** Stefan Fatsis (Defector, 2024)
  reports 11 combined North American/world titles, 76% wins across more than
  4,000 WESPA-sanctioned games since 1998, average scoring margin about +72
  points per game, and a widely repeated belief that Richards has memorized the
  international English lexicon (>280,000 words). Earlier FiveThirtyEight
  analysis (Roeder 2014) reported peak rating 2298, a rating gap over second
  place comparable to second-over-twentieth, and a ~55-point average win
  (lifetime, historical lexicon caveats noted). These are secondary/archival
  reports, not audited peer-reviewed performance statistics; the lexical
  memorization claim is not independently verified here.
- **Endgame analysis (ANEC/analyst computation):** Desjardins and Blanchette
  (elbbarcs.com; reported by Fatsis 2024) collected 588 publicly sourced games
  (2006-2020, English dictionaries, no-play/stuck moves excluded) and reported
  11 errors in 919 Richards endgame moves (1.2%), versus 202 errors in 432 moves
  (47%) for opponents who had been top-10, and roughly four times as many errors
  for Quackle on the same 919 moves. The site disclaims possible transcription
  errors; "error" depends on their solver/oracle and the endgame definition.
  This is a **hypothesis about unusually accurate human endgame play**, not a
  replicated result or proof that Mitsake's engine is weaker overall.
- **Documented public decision examples (ANEC):**
  - 1998: rack CDHLRN? with an E on board; chose CHLORODYNE through two
    disconnected Os and E instead of CHILDREN (FiveThirtyEight 2014; ESPN 2019).
  - 2024 Bangalore: after several bingos, chose (P)ERNOCTA(TED) for 92 points,
    threading letters between P and TED and hooking NON into ANON; reporter
    states obvious 8-letter alternatives scored 82-89. (Fatsis 2024; board
    photographs/reported analysis.) It illustrates spatial bridging, hooking,
    and long-word knowledge; it is a single existence example, not a base rate,
    and not evidence that the play or the player is computationally optimal.
- **Statements by players/analysts (ANEC, not measured):**
  - David Eldar: Richards spots viable moves within 10-20 seconds; reports
    Richards told another player he found PERNOCTATED in about 20 seconds.
  - Charles Carneiro (ESPN 2019): within the first few seconds Richards has
    spotted/decided a word, using remaining time to look for better options;
    describes "risk-managing your position" and "potential score from the next
    couple of moves."
  - Anand Bharadwaj (ESPN 2019): board control outstanding; same unflappable
    demeanor whether winning or losing.
  - Josh Sokol (Fatsis 2024): speculates Richards plays more like a bot and does
    not exploit opponent psychology/intimidation; this is an opinion, not a
    measured behavioral finding.
  - Richards himself: "I'm not sure there is a secret. It's just a matter of
    learning the words"; reports visual recall of word-list/dictionary images
    and daily word review; says he does not analyze with Quackle or rehash games.
  - These statements suggest hypotheses (speed/recognition, board control,
    risk-aware planning, visual/lexical strategy, lower reliance on opponent
    psychology), but also highlight **unavailable introspective evidence**:
    Richards rarely explains decisions and does not publish analyses.

### 2.2 Other strong human players and expert studies

- **Top-player endgame benchmark (ANEC):** the same elbbarcs analysis reports
  top-10 opponents made many more endgame errors than Richards; individual
  expert behavior is not assumed optimal, and the comparison is oracle- and
  transcript-dependent.
- **Tuffiash, Roring, & Ericsson (2007), Journal of Experimental Psychology:
  Applied 13(3):124 (DOI 10.1037/1076-898X.13.3.124) (EMP):** 40 tournament-rated
  Scrabble players (20 elite, 20 average) plus 40 unrated novices completed
  domain-representative laboratory tasks and standardized verbal tests. Elite
  and average rated players differed significantly only on Scrabble-representative
  tasks; domain-relevant practice mediated rating effects on representative task
  performance. Limitations: cross-sectional, modest sample, laboratory tasks,
  self-report practice; it supports domain-specific expertise and practice
  associations, not a specific training recipe or engine architecture.
- **Instructional/strategic literature and expert analysis (ANEC/INTERP):**
  common concepts such as rack leaves, board control, hooks, premium-square
  management, bingo/rack balance, phase-dependent defense, and opponent timing
  exist in tournament commentary and books (e.g. Fatsis, *Word Freak*, 2001,
  participant journalism). These are useful hypothesis generators, not
  peer-reviewed causal claims; full systematic coding of annotated games was
  not performed here.

### 2.3 Observable differences vs current Mitsake engine (hypotheses only)

| Area | Engine already has | Reported human observation | Functional hypothesis / caution |
| --- | --- | --- | --- |
| Lexicon coverage | Complete NWL23 lexicon + legal move generator | Exceptional word recall (ANEC); memorization not reducible to engine advantage | Complete lexicon removes human retrieval bottleneck; do not copy vocabulary-lookup ideas; useful question is whether candidate ranking/candidate pool omits rare legal patterns |
| Speed/recognition | Fast native search; often uses only ~3-4% of 2s clock (M1464) | "spots within seconds" (ANEC) | Engine already fast; potential value is **candidate/order representation** of board hooks/bridges/templates, not raw speed; requires reference-regret test |
| Endgame accuracy | Exact endgame threshold 6; M1438 found exact solver covered only 10/40 bag-zero threat roots (25%) within regime | Reported 1.2% endgame error rate vs 47% top-10 opponents (ANEC) | Hypothesis: expand exact/verified endgame coverage or improve phase boundary; however site analysis uses its own oracle/dictionaries; test current engine coverage/regret first |
| Ambiguous hook/bridge placements | Exhaustive move generation exists; SearchAgent ranks/prunes candidate pool | Public examples CHLORODYNE/PERNOCTATED use unusual hooks/anchors (ANEC) | Audit whether current candidate pool/ranking omits high-value legal bridge/hook moves on frozen roots; single examples are not base rates; do not reopen closed spatial proposal unchanged |
| Computed selection consistency | M1464: 7/36 roots changed action across 4 seeds; M1465 6x16 screen failed; M1468 pairing confirmation failed | External reports describe consistent performance; no measured internal mechanism | Engine's exact problem is measurable variance/utility mismatch; human consistency cannot be assumed to come from "calm"; use seed/world variance & representation disagreement indicators |
| Opponent psychology | Opponent modeling/rack inference literature and repo R-15; behavior policies | Player quotes suggest risk management; one expert speculates Richards ignores opponent psychology | Conflicting/anecdotal; do not infer optimal style; opponent-model calibration/value-of-information remain testable (existing domain skill) |
| Board control / planning | Depth-1/2 rollouts and static/learned eval explored; many routes closed | "board control", "next couple of moves" (ANEC) | Translate to affordance/opportunity representation (future mobility/blocking/premium access) and test against heldout decision value; no direct transfer from human phrasing |

## 3. Functional architecture of expertise

| Mechanism / source | Status & demonstrated function | Conditions & limitations | Scrabble problem? | Computational value (SPEC/ADAPT) |
| --- | --- | --- | --- | --- |
| Chunking, Chase & Simon 1973, *Cognitive Psychology* "Perception in chess" | EMP classic: chess experts recall meaningful positions better; chunks tied to domain knowledge | Chess-specific; not general reasoning; meaningless/random positions reduce advantage; replication/measure issues across studies | Yes: recurring strategic board/board-rack configurations may be units, but not contiguous letters only | Candidate template/config features for evaluation/ordering/caching; no claim it beats exhaustive search; test on public root cohorts |
| Template theory, Gobet & Simon 1996, *Cognitive Psychology* 31:1-40 (DOI 10.1006/cogp.1996.0011); Gobet 1998 *Cognition* DOI 10.1016/S0010-0277(98)00020-1 | THEORY/EMP: experts recall more pieces across multiple boards than chunking predicts; templates with variable slots; comparison of four theories | Chess memory; theory competition/continued refinement; not a decision algorithm | Board topology/opportunity templates with slots (premiums, hooks, anchors, threats) | Representation of strategic configurations; falsify by incremental decision value beyond static equity/seed variance |
| Long-term working memory, Ericsson & Kintsch 1995, *Psych Review* 102:211-245; critique Gobet 2000, *Br J Psychol* DOI 10.1348/000712600161989 | THEORY; Gobet argues retrieval-structure scope overgeneralized and conflates structures | Chess/text/medical evidence contested; not general expert memory | Main agent has external files/context; not human WM | Supports externalized, selectively retrieved memory (already implemented via evidence CLI/skills); no new skill needed |
| Recognition-primed decision / NDM, Klein et al. 1986 Proc HFS 30(6):576-580 DOI 10.1177/154193128603000616; Klein 2008 *Human Factors* DOI 10.1518/001872008X288385 | EMP field research/THEORY: experts rapidly categorize situations and evaluate a workable option via mental simulation; NDM framework | Fire-ground/field settings; not controlled universal algorithm; expert heuristics can fail in unfamiliar/novel situations | Yes: recognize a strategic situation and generate candidate intentions/order moves | Use intention features for ordering/explanation with uncertainty/familiarity fallback; never replace move generation; test candidate-ordering gain |
| Deliberate practice, Ericsson et al. 1993 *Psych Review* 100:363-406 | THEORY/EMP: structured effortful practice with feedback predicts expertise | Definitional disputes; Macnamara et al. 2014 *Psych Science* meta-analysis: practice explains 26% variance in games, 21% music, 18% sports, 4% education, <1% professions; Gobet & Campitelli 2007 *Dev Psych* DOI 10.1037/0012-1649.43.1.159: large variability, practice necessary not sufficient; Ericsson & Harwell 2019 and Hambrick et al. 2020 debate definitions/evidence | Yes for main agent/engine curriculum: informative positions/feedback; Tuffiash 2007 domain-specific practice | Organize position lab into targeted difficulty/validation sets; measure information gain/compute, not repetition count; no human ritual copy |
| Cognitive flexibility / adaptive expertise, Hatano & Inagaki 1984 "Two courses of expertise" (Hokkaido report) | THEORY/INTERP: routine vs adaptive expertise; flexible adaptation to novel situations | Conceptual distinction, not a validated intervention protocol | Yes: main-agent representation switching; engine multiple representations | Trigger review on representation conflict/unfamiliarity; test disagreement as uncertainty signal |
| Tacit knowledge, Polanyi 1958/1966 books | INTERP/philosophy: knowledge we cannot fully articulate | Not measurable algorithm; introspection unavailable | Yes: expert decisions without explanations; main-agent heuristics | Use comparative case/contrastive analysis of observable decisions; never invent rationale; store case provenance |
| Situation awareness, Endsley 1995 *Human Factors* 37:32-64 DOI 10.1518/001872095779049543 | THEORY/measurement program: perception → comprehension → projection; errors taxonomy | Human dynamic systems; not validated directly for Scrabble | Yes: public state → implications → future developments/consequential uncertainty | Formalize layers/features; test predictive/decision value; do not confuse projection with search narratives |
| Affordances, Gibson 1979; Norman 1988 books | INTERP/THEORY (ecological psychology/design): action possibilities relative to agent | Contested operationalization; not a combinatorial game algorithm | Yes: executable/latent/conditional/player-specific/evanescent opportunities | Define public-state opportunity features (hooks, premium access, threat, move-induced loss); test incremental value and ablation |
| Conceptual blending, Fauconnier & Turner 2002 book | INTERP/THEORY cognitive linguistics: combining mental spaces creates emergent structure | Not an empirically validated engineering method; risk of metaphor-only output | Yes for research ideation (e.g., rack as options portfolio) | Structured 5-field blend → formal variable/test; reject if no operational consequence; use selectively |
| Defamiliarization/close reading/rhetoric/argument reconstruction, Shklovsky 1917/1965; Toulmin 1958 | INTERP/PRACTICE | No guaranteed discovery; can produce verbosity; persuasion ≠ truth | Main-agent conceptual bottlenecks and artifact interpretation | Bounded templates/validation tool; no routine application; evaluate by distinctions/actions produced |
| Abduction/ACH, Lipton 2004; Heuer 1999 | INTERP/FRAMEWORK + intelligence practice | Explanatory coherence ≠ empirical truth; ratings subjective | Main-agent ambiguous findings/contradictions | Deterministic ACH matrix helper + diagnostic-evidence report; convert to discriminating tests |
| Case-based reasoning/precedent, Aamodt & Plaza 1994 *AI Comm* 7:39-59 DOI 10.3233/AIC-1994-7104; legal-precedent reasoning (interpretive) | THEORY/EMP CBR field | Retrieval/adaptation validity is empirical; superficial similarity can mislead | Position precedents / historical experiment cases | Structured case analysis/lab IDs; test structural similarity; do not treat analogy as proof |
| Historiography/source criticism, Bloch 1949 book + practice | INTERP/HISTORICAL METHOD | Source gaps/context; old ≠ better | Revisit old experiments/assumptions when compute changed | Evidence register/source quality tags; avoid reopening closed routes without changed conditions |
| Linguistics/psycholinguistics | EMP human recognition/lexical neighborhood/morphology studies; **SPEC** transfer to Scrabble | Complete lexicon/movegen removes retrieval limits; semantics irrelevant to legal scoring | Functional combinatorial future availability only | Hook/extension/rack connectivity features; no semantic model; test predictive/decision value |
| Semiotics/pragmatics, Grice 1975 chapter | INTERP ordinary conversation | Opponent moves need not be intentional signals; multiple explanations | Opponent modeling from public actions | Separate hard constraints, model likelihood, intentional-signaling hypothesis; calibrate; avoid narratives |
| Narrative/trajectory theory | INTERP | Stories not evidence; risk of hindsight coherence | Multi-move dependencies, commitments, turning points | Compact milestone/reversibility/opportunity-loss representation grounded in legal dynamics; test value; no fictional narratives in search |
| Judgment biases: Tversky & Kahneman 1974 *Science* 185:1124-1131 DOI 10.1126/science.185.4157.1124; Nickerson 1998 *Rev Gen Psych* DOI 10.1037/1089-2680.2.2.175; Staw 1976 DOI 10.1016/0030-5073(76)90005-2; Duncker 1945 DOI 10.1037/h0093599; Dunning et al. 2003 DOI 10.1111/1467-8721.01235; Moore & Healy 2008 DOI 10.1037/0033-295X.115.2.502 | EMP human findings; context-dependent, some contested/replication debates | **SPEC** analogous behaviors in LLM/agent; do not assume same mechanisms | Main-agent research behavior (repeated closed directions, proxy escalation, outcome bias) | Narrow targeted checks only where observable; existing stagnation scanner/evidence CLI; no generic psych checklist |
| Metacognition/calibration: Koriat 1997 DOI 10.1037/0096-3445.126.4.349; Dunning et al. 2003; Moore & Healy 2008 | EMP human metacognitive judgment; cues can mislead | Verbal confidence ≠ calibrated accuracy; self-report unreliable | Engine and main agent uncertainty allocation | Use measured indicators (seed/world variance, representation disagreement, boundary coverage, calibration); no "engine confidence" anthropomorphism |

## 4. Other humanities/social-science perspectives assessment

| Discipline/method | Functional contribution | Decision |
| --- | --- | --- |
| Anthropology/ethnography | Rich observation of expert practice; context; avoid decontextualized numbers | No direct computational mechanism; useful only if public expert fieldnotes available; not implemented |
| Sociology/practice theory | Norms/communities/tools shape expertise; historical conventions | Inspected via historiography/instructional literature; no standalone skill |
| Communication/signaling | Moves/behavior may carry evidence; ambiguity/noise | Folded into pragmatics/opponent evidence; no intentional-signaling assumption |
| Design research/affordances/prototyping | Opportunity representation, iterative falsification | Affordance lens + existing discovery/prototyping; no new design framework |
| Art criticism/music theory | Pattern, variation, performance interpretation | No demonstrated functional mechanism for objective move quality beyond pattern/template; reject for now |
| Education/adaptive expertise | Targeted difficulty, feedback, variation, transfer | Deliberate-practice/position-curriculum opportunity; do not copy human rituals |
| Philosophy of science/epistemology | Abduction, underdetermination, competing hypotheses, source criticism | ACH/argument/case templates + epistemic labels; integrated into skill |
| Organizational psychology/behavioral economics | Escalation of commitment, framing, anchoring | Targeted research-bias checks; avoid generic checklist overhead |
| Intelligence analysis | ACH structured competing hypotheses | Implemented deterministic ACH helper; use at contradictions/ambiguous evidence |

## 5. Prioritized functional transfer opportunities

Scores are qualitative expected-value/effort judgments; validation is required
before any engine/playing-strength claim.

| Priority | ID | Opportunity | Type | Evidence basis / confidence | Cheapest validation / status |
| --- | --- | --- | --- | --- | --- |
| P1 | HU-01 | **Representation-conflict / familiar-vs-unfamiliar uncertainty indicator** for engine: disagreement between static equity, rollout means, defensive/affordance representation, seed/world variance triggers deeper analysis; measurable not verbal confidence | Engine ADAPT + main-agent metacognition | M1464 7/36 seed action instability; M1466/M1468, M1465/M1469/M1471 failures show variance/trial proxies insufficient; Endsley/Korot? theory allows design; confidence **theory + repo empirical** | On frozen public roots, test whether disagreement predicts heldout reference regret/action flip beyond baseline variance; then equal-work downstream screen; verify closed directions first |
| P1 | HU-02 | **Strategic affordance features** (executable/latent/conditional/asymmetric/evanescent opportunities: hooks, premium access, opponent reply threats, move-induced loss) | Engine ADAPT | Reported Nigel examples & human board-control statements (ANEC); M1431/M1432/M1438/M1464 diagnostics; affordance theory (INTERP) | Define public-state features on position lab/root sets; test incremental prediction of reference value/terminal MP vs static equity/leave; ablation and heldout splits; no hidden info |
| P1 | HU-03 | **Candidate-pool completeness audit for unusual bridge/hook placements** from expert existence examples | Engine diagnostic (not a new engine method) | PERNOCTATED/CHLORODYNE (ANEC) + existing M1400/M1463/M1471 closed results; complete legal generator but ranked candidate pool may prune; confidence **speculative from single cases** | On frozen public roots, compare candidate pool against exhaustive legal moves and high-trial/reference values; report omission frequency/regret; only if meaningful, preregister a new distinct mechanism (do not reopen spatial proposal unchanged) |
| P1 | HU-04 | **Exact/large-rack endgame coverage & error audit** motivated by reported human endgame strength | Engine diagnostic | elbbarcs ANEC (1.2% error, caveat) + M1438 only 10/40 threat roots solved (25%) + M1464 bag0 loss deficit (-20.2 net); domain exact solver threshold 6; confidence **medium** | Audit current exact solver coverage/regret on 7-14+ tile bag-empty public roots; prioritize coverage/correctness/clock, not copying human; use existing oracles/reliability gates |
| P1 | HU-05 | **ACH/argument/case tools + humanities skill** for main-agent ambiguity, contradictions, expert-decision interpretation, and conceptual bottlenecks | Researcher + analysis framework | Heuer 1999, Toulmin 1958, Lipton 2004, Polanyi (INTERP) + repo contradictions (M1466 vs M1468, M1464→M1465 inference); deterministic tools; no engine claim | Implemented skill + ACH/check tools + tests + applied examples; measure usage/decision quality later, trigger-only |
| P2 | HU-06 | **Recognition-primed intention ordering** (board preservation/access creation/denial/flexibility/threat/phase) as candidate ordering/explanation with familiarity fallback | Engine ADAPT | Klein NDM (EMP field/THEORY), human quotes (ANEC); risk of disrupting search; **EX-262** already tested feature-diverse strategic candidate abstraction and was inconclusive/no adoption with compute/replay caveats | Only after HU-02 features exist and a materially distinct mechanism from EX-262; test candidate ordering vs equal-work baseline on heldout roots with recorded compute/replay fidelity; reject if no incremental decision value |
| P2 | HU-07 | **Deliberate-practice / adaptive-expertise position curriculum**: organize position lab into targeted difficulty/feedback sets (failures, high disagreement, endgame boundary, unfamiliar structures), maintain splits | Researcher/engine support | Tuffiash 2007 (EMP domain-specific practice), Macnamara 2014 (26% games variance, limits), Gobet & Campitelli 2007; base position lab exists | Extend position lab categories/meta via verified miner later; measure retrieval/use; no human ritual; validation split must remain independent |
| P2 | HU-08 | **Case-based structural precedent search** over public positions/historical experiment cases | Researcher support | Aamodt & Plaza 1994 (CBR THEORY/EMP) | Define structural features; evaluate retrieval relevance/retrospective utility on heldout cases; avoid visual similarity only; no engine claim |
| P2 | HU-09 | **Compact strategic trajectory/milestone representation** for analysis/explanation (turnings, commitments, reversibility, delayed dependencies) | Engine/researcher ADAPT | Narrative/interpretive frameworks; repo M1431/M1432/M1438/M1462 diagnostics; confidence low-medium | Define from legal public trajectories; test whether milestones explain regret/loss better than raw scores; never replace search; start as descriptive diagnostic |
| P3 | HU-10 | **Linguistic/lexical connectivity features** (hook/extension graphs, rack-tile compatibility, cross-word availability) | Engine ADAPT | Human lexical retrieval research not transferable; complete lexicon eliminates bottleneck; only combinatorial availability hypothesis | Fold into HU-02 affordance features; no semantic model; test incremental value; reject if redundant with existing movegen/leave features |
| P3 | HU-11 | **Pragmatic opponent evidence model** with hard constraints vs policy likelihood vs intentional signaling hypotheses | Engine ADAPT | Grice (INTERP), signaling caveat; existing opponent modeling R-15 / Richards & Amir 2007 | Already partly covered by domain skill/R-15; only new angle if competing policy models/calibration add decision value; otherwise do not duplicate |
| P3 | HU-12 | **Historiography/source criticism of old strategic assumptions** | Researcher process | Bloch (INTERP), repo history | Use research_evidence.py closed/related with explicit changed-condition criterion; no standalone tool/skill; reject reopening without fresh evidence |

## 6. Complementarity with existing skills

Existing skills already cover: scientific brainstorming/hypothesis generation,
scientific critical thinking/peer review, literature/paper lookup, statistical
analysis/power/design, reliability/math verification, interdisciplinary STEM
transfer/defamiliarization? (discovery), context/persistence, and domain search.
The new `.opencode/skills/expert-cognition-and-humanities-reasoning/` is
complementary and selective: it focuses on **evidence discipline for expert/
humanities claims, functional cognitive/expertise lenses, interpretive
templates, and deterministic ACH/case/argument validation**. It links to the
discovery/reliability skills instead of duplicating math verification, transfer
validation, literature retrieval, or experiment gates. No existing skill was
removed; no generic checklist/framework was installed.

## 7. Limitations and unresolved questions

- No peer-reviewed study of Nigel Richards's decision processes or a raw
  independently verified corpus of his games/annotations was analyzed here.
  Statements about his speed, memory, or strategy remain reported/anecdotal;
  endgame analysis is a fansite computation with a transcription disclaimer.
- Expertise research is largely chess/human-lab based and domain-specific;
  direct Scrabble causal evidence is sparse (Tuffiash 2007 is cross-sectional).
- Deliberate-practice effect sizes/definitions remain actively disputed;
  human cognitive models cannot be assumed to apply to LLM agents or engines.
- Humanities methods (defamiliarization, conceptual blending, close reading,
  narrative, semiotics) are interpretive frameworks, not validated performance
  interventions; their only justification is producing clearer, testable,
  operationally grounded hypotheses.
- No engine behavior was changed or benchmarked in this task; HU-01..HU-04 and
  HU-06/HU-09 remain hypotheses requiring independent public-position and
  matched Macondo/regression validation under existing gates.
- Semantic/linguistic meaning is not a legal scoring feature; complete lexicon
  already removes human vocabulary retrieval constraints.
- Bias findings are about humans under specific tasks; no claim is made that
  language-model/agent failures share the same mechanisms.

## 8. Selected verified references

- Fatsis, S. (2024-03-12). *From TED To PERNOCTATED, Scrabble's Best Player
  Knows No Limits*. Defector. https://defector.com/scrabbles-best-player-knows-no-limits
  (ANEC/reporting; includes reported endgame analysis and quotes).
- Ninan, S. (2019-01-16). *Nigel Richards: The scrabble legend with few words to
  say, but plenty to play*. ESPN.
  https://www.espn.co.uk/espn/story/_/id/25776082/
- Roeder, O. (2014-08-08). *What Makes Nigel Richards The Best Scrabble Player
  On Earth*. FiveThirtyEight (archived:
  https://web.archive.org/web/20140809055642/http://fivethirtyeight.com/features/what-makes-nigel-richards-the-best-scrabble-player-on-earth/).
- Desjardins, F. & Blanchette, G. (updated 2021). *Strength Comparison*.
  elbbarcs.com/en/EndGame/statistics.htm (endgame analysis; disclaimer).
- Tuffiash, M., Roring, R. W., & Ericsson, K. A. (2007). Expert performance in
  SCRABBLE. *Journal of Experimental Psychology: Applied*, 13(3), 124.
  DOI 10.1037/1076-898X.13.3.124.
- Chase, W. G., & Simon, H. A. (1973). Perception in chess. *Cognitive
  Psychology*, 4(1), 55-81 (classic chunking study; no DOI asserted here).
- Gobet, F., & Simon, H. A. (1996). Templates in chess memory. *Cognitive
  Psychology*, 31, 1-40. DOI 10.1006/cogp.1996.0011.
- Gobet, F. (1998). Expert memory: a comparison of four theories. *Cognition*, 66.
  DOI 10.1016/S0010-0277(98)00020-1.
- Gobet, F. (2000). Some shortcomings of long-term working memory. *British
  Journal of Psychology*, 91, 551-570. DOI 10.1348/000712600161989.
- Ericsson, K. A., & Kintsch, W. (1995). Long-term working memory.
  *Psychological Review*, 102(2), 211-245.
- Ericsson, K. A., Krampe, R. T., & Tesch-Römer, C. (1993). The role of
  deliberate practice... *Psychological Review*, 100(3), 363-406.
- Macnamara, B. N., Hambrick, D. Z., & Oswald, F. L. (2014). Deliberate practice
  and performance... *Psychological Science*. DOI 10.1177/0956797614535810.
- Gobet, F., & Campitelli, G. (2007). The role of domain-specific practice,
  handedness, and starting age in chess. *Developmental Psychology*, 43(1),
  159. DOI 10.1037/0012-1649.43.1.159.
- Ericsson, K. A., & Harwell, K. W. (2019). Deliberate practice and proposed
  limits... *Frontiers in Psychology*. DOI 10.3389/fpsyg.2019.02396.
- Hambrick, D. Z., Macnamara, B. N., & Oswald, F. L. (2020). Is the deliberate
  practice view defensible? *Frontiers in Psychology*. DOI
  10.3389/fpsyg.2020.01134.
- Klein, G. A., Calderwood, R., & Clinton-Cirocco, A. (1986). Rapid decision
  making on the fire ground. *Proc. Human Factors Society*, 30(6), 576-580. DOI
  10.1177/154193128603000616.
- Klein, G. (2008). Naturalistic decision making. *Human Factors*, 50(3),
  456-460. DOI 10.1518/001872008X288385.
- Endsley, M. R. (1995). Toward a theory of situation awareness... *Human
  Factors*, 37(1), 32-64. DOI 10.1518/001872095779049543.
- Polanyi, M. (1958). *Personal Knowledge*; (1966). *The Tacit Dimension*
  (OpenLibrary records OL117063W, OL117061W).
- Hatano, G., & Inagaki, K. (1984). Two courses of expertise. Hokkaido
  University report (OpenAlex record; theoretical distinction).
- Gibson, J. J. (1979). *The Ecological Approach to Visual Perception*; Norman,
  D. A. (1988). *The Design of Everyday Things* (OpenLibrary OL5589051W,
  OL1879162W).
- Fauconnier, G., & Turner, M. (2002). *The Way We Think* (OpenLibrary
  OL20993480W).
- Toulmin, S. E. (1958). *The Uses of Argument* (OL18421383W).
- Lipton, P. (2004). *Inference to the Best Explanation* (2nd ed.; OpenLibrary
  OL25146546W).
- Heuer, R. J. (1999). *Psychology of Intelligence Analysis*. CIA Center for the
  Study of Intelligence (ACH in chapter 8).
- Aamodt, A., & Plaza, E. (1994). Case-based reasoning... *AI Communications*,
  7(1), 39-59. DOI 10.3233/AIC-1994-7104.
- Bloch, M. (1949). *The Historian's Craft* (OpenLibrary OL1184062W).
- Shklovsky, V. (1917/1965). Art as Technique. In *Russian Formalist Criticism:
  Four Essays*, ed./trans. L. T. Lemon & M. J. Reis (University of Nebraska
  Press; OpenLibrary 1965 record).
- Grice, H. P. (1975). Logic and conversation. In Cole & Morgan (eds), *Syntax
  and Semantics 3: Speech Acts*, 41-58.
- Tversky, A., & Kahneman, D. (1974). Judgment under uncertainty. *Science*,
  185(4157), 1124-1131. DOI 10.1126/science.185.4157.1124.
- Nickerson, R. S. (1998). Confirmation bias. *Review of General Psychology*,
  2(2), 175-220. DOI 10.1037/1089-2680.2.2.175.
- Staw, B. M. (1976). Knee-deep in the big muddy. *Organizational Behavior and
  Human Performance*, 16(1), 27-44. DOI 10.1016/0030-5073(76)90005-2.
- Duncker, K. (1945). On problem-solving. *Psychological Monographs*, 58(5).
  DOI 10.1037/h0093599.
- Dunning, D., et al. (2003). Why people fail to recognize their own
  incompetence. *Current Directions in Psychological Science*. DOI
  10.1111/1467-8721.01235.
- Moore, D. A., & Healy, P. J. (2008). The trouble with overconfidence.
  *Psychological Review*, 115(2), 502. DOI 10.1037/0033-295X.115.2.502.
- Koriat, A. (1997). Monitoring one's own knowledge during study. *JEP:
  General*, 126(4), 349. DOI 10.1037/0096-3445.126.4.349.
- Fatsis, S. (2001). *Word Freak* (OpenLibrary OL3753664W).
- Repo literature: Richards & Amir (2007) *Opponent Modeling in Scrabble*
  (IJCAI proceedings 239; repo R-15).
- Repo prior experiment: EX-262 *feature-based strategic action abstraction*
  (preregistration/results in `ai-vault-scrabble/AI_Vault/experiments/`):
  inconclusive/no adoption; do not retune on its seeds or duplicate it.
