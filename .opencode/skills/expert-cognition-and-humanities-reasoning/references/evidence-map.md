# Verified evidence map (humanities / expertise)

Full review: `docs/research/humanities/EXPERTISE_AND_HUMANITIES_REVIEW.md`.
Metadata checked 2026-12-26 via OpenAlex/Crossref/arXiv/OpenLibrary and primary
public pages. Tags: **EMP** empirical study/meta-analysis (not universal law),
**REP** replicated/consistent empirical evidence, **THEORY** theoretical model,
**INTERP** interpretive/philosophical framework, **ANEC** public report/statement,
**SPEC** speculative analogy, **ADAPT** proposed computational adaptation.

## Expert Scrabble evidence (public, non-peer-reviewed unless noted)

| Observation | Evidence/status | What it does and does not show |
| --- | --- | --- |
| Nigel Richards: reported 11 combined North American/world titles; 76% wins across >4,000 WESPA games since 1998; reported outscoring margin ~72 ppg | **ANEC/archival report** (Fatsis, Defector 2024, citing WESPA/cross-tables; FiveThirtyEight 2014 historical stats) | Strong observed performance record and consistency; not evidence about internal mechanism; secondary reporting/archival selection limits |
| Reported endgame error analysis: 11 errors in 919 endgame moves (1.2%) across 588 games; top-10 opponents 202 errors in 432 moves; Quackle compared on same 919 moves made ~4x errors | **ANEC/analysis** (Desjardins & Blanchette, elbbarcs.com; reported by Fatsis 2024) | Suggests unusually high endgame accuracy under their oracle/criteria; fansite analysis, excludes stuck moves, 2006-2020 dictionaries, transcript-accuracy disclaimer; not independently replicated or peer-reviewed; no implication about engine overall |
| Public examples: CHLORODYNE (1998) and PERNOCTATED (2024, 92 points, bridge/hook placement through existing anchors) | **ANEC/primary public board report** (Fatsis 2024; FiveThirtyEight 2014; photographs/board) | Existence examples of rare long bridge/hook placements; single highlights are not base rates; does not prove expert decisions are optimal or that current engine omits equivalents |
| Players/analysts: “spots viable move within 10–20 seconds”; “within the first few seconds… uses rest to see better options”; “board control”; “risk-managing position” | **ANEC statements** (Eldar, Carneiro quoted in Fatsis 2024/Ninan 2019) | Testable hypotheses about speed/board control/risk; not measured timing or verified cognition; conflicting/unmeasured |
| Nigel does not analyze with Quackle/post explanations; limited introspective data | **ANEC report** (Fatsis 2024) | Tacit knowledge/introspection unavailable; do not fabricate explanations; use comparative case analysis |
| Study of 40 tournament players (20 elite, 20 average) + 40 novices: elite/average differed significantly only on Scrabble-representative tasks; domain-relevant practice mediated rating effects on task performance | **EMP** (Tuffiash, Roring, Ericsson 2007, JEP Applied 13(3):124) | Domain-specific expertise and practice associations; cross-sectional, small tournament sample, laboratory tasks; not proof of a specific training regimen or engine strategy |

## Cognitive/expertise foundations

| Concept | Verified source | Status/limitations | Functional relevance |
| --- | --- | --- | --- |
| Chunking / chess memory | Chase & Simon 1973, Cognitive Psychology (Perception in chess) | **EMP** classic; domain-specific; chess not Scrabble; recall advantage tied to familiar meaningful structure | Strategic configurations may be units; do not restrict to contiguous letters; chess transfer not automatic |
| Templates / expert memory | Gobet & Simon 1996, Cognitive Psychology 31:1-40 (DOI 10.1006/cogp.1996.0011); Gobet 1998, Cognition 66 (DOI 10.1016/S0010-0277(98)00020-1) | **THEORY/EMP** chess memory model; template evidence; not general algorithm; theory competition persists | Candidate recurring board/topology/opportunity templates rather than raw cells |
| Long-term working memory | Ericsson & Kintsch 1995, Psychological Review 102(2):211-245 | **THEORY**; Gobet 2000, British Journal of Psychology (DOI 10.1348/000712600161989) critiques scope/generality and retrieval-structure conflation | Main-agent memory should be externalized/structured; do not assume automatic expert-like working memory |
| Recognition-primed decision / NDM | Klein, Calderwood, Clinton-Cirocco 1986, Proc. Human Factors Society 30(6):576-580 (DOI 10.1177/154193128603000616); Klein 2008, Human Factors 50(3) (DOI 10.1518/001872008X288385) | **EMP field study/THEORY**; qualitative fire-ground origins; not controlled proof of universal decision algorithm | Recognition can prioritize a workable option before full comparison; unfamiliarity should trigger broader analysis; not replace movegen/search |
| Deliberate practice | Ericsson, Krampe, Tesch-Römer 1993, Psychological Review 100(3):363-406; Macnamara et al. 2014, Psychological Science (meta-analysis; games 26% variance); Gobet & Campitelli 2007, Developmental Psychology (practice necessary not sufficient, large variability); Ericsson & Harwell 2019, Frontiers Psychology (definition dispute); Hambrick et al. 2020, Frontiers Psychology | **EMP + debated THEORY**; definitional/measurement disputes; variance explained varies; no simple 10-year rule | Targeted difficulty/feedback/curriculum (position lab), not blind repetition or human ritual; adaptive expertise; test information gain per compute |
| Tacit knowledge | Polanyi 1958 Personal Knowledge; 1966 The Tacit Dimension (OpenLibrary verified) | **INTERP/PHILOSOPHY**; not a measurable algorithm; personal/contextual knowledge | Use case/contrastive analysis and observable decisions; never invent introspective explanations |
| Cognitive flexibility / adaptive expertise | Hatano & Inagaki 1984 Hokkaido report "Two courses of expertise" | **THEORY/INTERP**; influential distinction routine vs adaptive expertise; not a validated intervention | Representation switching/defamiliarization for researcher; multiple representations for engine hypotheses; formal test needed |
| Situation awareness | Endsley 1995, Human Factors 37(1):32-64 (DOI 10.1518/001872095779049543) | **THEORY** with empirical/measurement program; dynamic human operators; not direct Scrabble validation | Separate observables, comprehension/relationships, projections, consequential uncertainty |
| Affordances | Gibson 1979 The Ecological Approach to Visual Perception; Norman 1988 The Design of Everyday Things (later The Psychology of Everyday Things) | **INTERP/THEORY** ecological psychology/design; contested operationalization; not algorithm | Represent actions/opportunities and how moves remove/create them (executable/latent/conditional); must be formalized/tested |
| Conceptual blending | Fauconnier & Turner 2002 The Way We Think | **INTERP/THEORY** cognitive linguistics; limited direct evidence as a problem-solving intervention | Structured hypothesis generation; require operational computational interpretation; reject metaphor-only blends |
| Defamiliarization | Shklovsky 1917/1965 Art as Technique (Russian Formalist Criticism, Lemon & Reis) | **INTERP** literary theory; not empirical method | Temporary problem reframing to expose assumptions; reject unusual wording without testable consequence |
| Close reading / rhetoric / argument reconstruction | Toulmin 1958 The Uses of Argument; literary critical practice | **INTERP/PRACTICE**; no automatic truth | Extract qualifications/implicit premises; counter vague claims; do not dismiss knowledge merely by rhetorically challenging it |
| Abduction / inference to best explanation | Lipton 2004 Inference to the Best Explanation; Peirce's abduction tradition | **INTERP/PHILOSOPHY**; explanatory virtue ≠ truth | Generate mechanism-distinct explanations; translate to predictions/tests |
| ACH (structured competing hypotheses) | Heuer 1999, Psychology of Intelligence Analysis (CIA) | **PRACTICE/FRAMEWORK**; not algorithmic truth; evidence/rating subjectivity | Deterministic consistency matrix/diagnostic evidence helper; guard against premature closure |
| Case-based reasoning / precedent | Aamodt & Plaza 1994, AI Communications 7(1):39-59 (DOI 10.3233/AIC-1994-7104); legal precedent reasoning as interpretive analogy | **THEORY/EMP** CBR field; analogy validity is empirical question | Structural similarly may outperform visual similarity; require material differences and breakdown conditions |
| Historiography/source criticism | Bloch 1949 The Historian's Craft; source criticism practice | **INTERP/HISTORICAL METHOD** | Assess provenance, context, old computational constraints; old does not mean superior |
| Linguistics/orthography | Complete lexicon/movegen removes human retrieval bottleneck; psycholinguistic neighborhood/morphology evidence concerns human recognition | **THEORY/EMP** human psycholinguistics; **SPEC** transfer to move quality | Only functional combinatorial structure (hooks, extensions, future availability) may transfer; semantics not relevant |
| Pragmatics/semiotics | Grice 1975 Logic and Conversation, Syntax & Semantics 3:41-58 | **INTERP** ordinary conversation; not opponent modeling | Treat moves as action + model-dependent evidence; do not assume intentional signaling or mind-read |
| Judgment biases | Tversky & Kahneman 1974 Science 185:1124-1131 (anchoring/availability/representativeness); Nickerson 1998 Review of General Psychology (confirmation bias); Staw 1976 OBHP (escalation); Duncker 1945 Psychological Monographs (functional fixedness); Dunning et al. 2003 Current Directions (self-insight limits); Moore & Healy 2008 Psychological Review (overconfidence components) | **EMP human findings**, sometimes contested/context-dependent; **SPEC** mapping to language models/agents | Only targeted interventions when observable failure pattern exists; do not assume same mechanisms; avoid generic psychological checklists |
| Metacognition/calibration | Koriat 1997, JEP General 126(4):349-370 (cues for judgments of learning); Dunning et al. 2003; Moore & Healy 2008 | **EMP human judgment**; verbal confidence not calibrated truth; **ADAPT** use measured signals | Use seed variance, representation disagreement, coverage gaps, calibration curves—not self-report or fluent explanation |

## Rejected / non-transfers

- Full-game POMDP/search architecture copied from human memory is not justified by
  chess chunking/template studies; domain-specific and limited.
- Human "photographic memory"/introspective claims are not evidence for an engine
  feature and are not independently verified.
- Semantics/word meaning is irrelevant to legal Scrabble scoring; complete
  lexicon already solves vocabulary retrieval.
- Deliberate-practice rituals, generic bias checklists, and philosophical
  descriptions without computational variables/tests are rejected as overhead.
- No psychological or medical inference about any player is made here.
