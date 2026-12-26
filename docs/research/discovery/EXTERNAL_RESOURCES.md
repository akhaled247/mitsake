# External resources and framework verification

Checked: **2026-12-26** (bounded search, not an exhaustive systematic review).
Sources: GitHub REST API (repo metadata), raw `README`/`pyproject.toml`/`LICENSE`
files, Crossref/OpenAlex/arXiv metadata, skills.sh registry pages, and search
results from credible security reporting. Star counts and push dates are
point-in-time observations, not quality endorsements.

## 1. Automated algorithm-discovery / scientific-discovery systems

| Resource | Verified metadata (2026-12-26) | Capabilities / dependencies | Security, license, compatibility | Disposition |
| --- | --- | --- | --- | --- |
| **FunSearch** (`google-deepmind/funsearch`) | 1,167 stars; last push 2024-02-05; not archived; Apache-2.0; Jupyter Notebook/Python research code | Accompanying code for math program search: 6 directories (cap set, admissible set, bin packing, cyclic graphs, etc.); single-threaded pipeline; no packaged OpenCode skill | Apache-2.0; frozen research artifact, not maintained CLI; no paid runtime required in published code | **Methodology extracted, not installed.** Adopt evaluator-first evolutionary loop/archive and deterministic scoring; do not copy code |
| **AlphaEvolve** | arXiv:2506.13131 (2025-06-16); OpenAlex citation count 2,239; no official public code repository verified in this check | LLM-driven evolutionary coding agent; proposes/tests algorithms with automated evaluators | White paper; no public implementation verified; do not treat blog/paper claims as local capability | **Methodology reference only** |
| **ShinkaEvolve** (`SakanaAI/ShinkaEvolve`) | 1,634 stars; last push 2026-12-24; Apache-2.0; Python ≥3.10; arXiv:2509.19349 (2025-09-17) | LLM mutation + evolutionary archive + parallel evaluation; documented sample-efficiency focus | Deps include `openai`, `anthropic`, `google-genai`, `boto3`, `pandas`, `scikit-learn`, `matplotlib`, `hydra-core`, `psutil`, etc.; needs LLM API keys/paid calls by default; not installed | **Not installed** (allowance, dependency, authorization conflict). Extract evaluator/archive/validation contract |
| **OpenEvolve** (`algorithmicsuperintelligence/openevolve`) | 8,134 stars; last push 2026-12-26; Apache-2.0; Python ≥3.10 | Open-source evolutionary coding agent; LLM-guided program mutation with evaluators; Docker/image and PyPI install paths | Deps include `openai`, `pyyaml`, `numpy`, `tqdm`, `flask`, `dacite`, `cloudpickle`, `psutil`; requires external LLM API key (e.g., Gemini/OpenAI) by default; not installed | **Not installed**; methodology only |
| **AI-Scientist** (`SakanaAI/AI-Scientist`) | 15,182 stars; last push 2026-12-09; Jupyter/Python | End-to-end automated scientific idea/experiment/paper loop | License is **AI Scientist Source Code License v1.0 (December 2025)**, based on Responsible AI Source Code License — not a standard permissive license; not installed | **Rejected for direct use** (custom license, scope/overlap, heavy autonomous loop) |
| **PaperQA** (`Future-House/paper-qa`) | 9,830 stars; last push 2026-12-14; Apache-2.0; Python | Retrieval/QA over scientific documents with citations (RAG) | RAG stack needs embedding/LLM providers; overlaps existing `paper-lookup`/`literature-review`; not installed | **Not installed**; avoid extra dependencies/paid inference |
| **OpenSpiel** (`google-deepmind/open_spiel`) | 5,688 stars; last push 2026-12-17; Apache-2.0; C++/Python | Large game/RL algorithm environment library | Heavy build/dependency footprint; general imperfect-information environments could inspire small exact testbed experiments, but not needed for current Mitsuke route | **Not installed**; reference only |

### Extracted methodology (not framework installation)

1. Separate **proposal** (LLM or human idea) from **bulk evaluation** (cheap,
   deterministic, local evaluator); never pay LLM inference per routine candidate
   when a local evaluator can score it.
2. Maintain a **candidate archive/population** with explicit selection pressure
   and reproducibility; mutate representation, not just numeric constants.
3. Define **correctness constraints** and an **independent validation set** before
   search; protect against evaluator overfitting and data leakage.
4. Keep search output as candidate code/heuristic until existing correctness,
   preregistration, seed, and champion gates pass.
5. Prefer small interpretable candidate families initially; use LLM reasoning for
   mechanism proposals and result interpretation, not bulk arithmetic.

## 2. skills.sh and skill registries

- `skills.sh` page inspected: `timpara/opencode-academic-research`
  (`deep-research` skill): described as a universal 13-agent-team academic
  research pipeline, v2.4/v3.9.2 routing, 101 GitHub stars, 50 installs, first
  seen Jun 6, 2026; page lists Gen Agent Trust Hub / Socket / Snyk “Pass” badges.
  **Not installed**: overlaps existing `paper-lookup`, `literature-review`,
  `peer-review`, and `scientific-critical-thinking`; introduces a multi-agent
  pipeline/commands unsuitable for the autonomous no-input route and allowance
  budget.
- Search coverage was bounded; no additional maintained skill was identified
  that fills first-principles math verification, cross-domain transfer, or
  stagnation triggering without duplicating installed capabilities.
- **Security caution:** search results include 2026 reporting (Snyk
  “LeaderboardCoup”, StepSecurity, JFrog, Xygeni) about a large malicious-skill
  campaign on skills.sh distributing Windows infostealer payloads. Registry
  badges/install counts are not proof of safety. This task installed **no**
  registry skill and ran no registry install command. Project-local skill was
  authored here from verified public methodology and reviewed source files.

## 3. Mathematical / computational tooling available locally

Checked with `mitsake/.venv/Scripts/python.exe` (Python 3.15.2):

| Package | Status | Version / license (metadata) | Use in this layer |
| --- | --- | --- | --- |
| `sympy` | **Installed** | 1.14.0, BSD | Symbolic algebra, exact simplification/derivation checks |
| `numpy` | **Installed** | 2.5.5, BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | Numeric verification, vectors, small matrix checks |
| `networkx` | **Installed** | 3.7, BSD-3-Clause | Small graphs, MDP/state-transition prototypes |
| `mpmath` | **Installed** | 1.3.0, BSD | High-precision numerical cross-checks |
| `torch` | Installed | 2.14.0+cpu, multiple permissive licenses | Not needed by this layer; no install change |
| `scipy` | **Absent** | GitHub metadata: BSD-3-Clause, 15,360 stars, pushed 2026-12-26 | Not installed (authorization + unnecessary for current exact/finite tools) |
| `z3` | **Absent** | Z3Prover/z3, MIT license file checked, 13,205 stars, pushed 2026-12-26 | Not installed; would need explicit authorization if SMT proofs become necessary |
| `ortools` | **Absent** | google/or-tools, Apache-2.0, 15,260 stars, pushed 2026-12-24 | Not installed; CP-SAT/optimization only if a concrete constrained problem justifies it |
| `hypothesis` | **Absent** | HypothesisWorks/hypothesis, MPL-2.0 license file checked, 9,468 stars, pushed 2026-12-26 | Not installed; use stdlib unittest/property loops for now |
| `pandas` / `statsmodels` / `pymc` / `jax` | **Absent** | Not installed; not required | Prefer existing stdlib/NumPy/SymPy or targeted scripts |

**Local tools added:** `docs/research/discovery/tools/discovery_tools.py`
(stdlib): exact rational Bayes, EV/CVaR, EVSI, proposal validator, trigger scan,
transfer-library search. Tests: 15 known-answer tests, all pass. No package was
installed and no external service was enabled.

## 4. Verified primary literature used in the transfer library

Metadata verified via OpenAlex/Crossref/arXiv on 2026-12-26:

- Romera-Paredes et al. (2024), *Mathematical discoveries from program search
  with large language models*, Nature 625, 468–475.
  DOI `10.1038/s41586-023-06924-6`.
- Davies et al. (2025), *AlphaEvolve: A coding agent for scientific and
  algorithmic discovery*, arXiv:2506.13131.
- Chen, Lin, Yücesan, Chick (2000), *Simulation Budget Allocation for Further
  Enhancing the Efficiency of Ordinal Optimization*, Discrete Event Dynamic
  Systems 10, 251–270. DOI `10.1023/A:1008349927281`.
- *Using Common Random Numbers for Indifference-Zone Selection and Multiple
  Comparisons in Simulation*, Management Science 41(12), 1935–1945 (1995).
  DOI `10.1287/mnsc.41.12.1935`.
- Howard (1966), *Information Value Theory*, IEEE Transactions on Systems Science
  and Cybernetics 2(1), 22–26. DOI `10.1109/TSSC.1966.300074`.
- Rockafellar & Uryasev (2000), *Optimization of conditional value-at-risk*,
  Journal of Risk 2(3), 21–42. DOI `10.21314/JOR.2000.038`.
- Kaelbling, Littman, Cassandra (1998), *Planning and acting in partially
  observable stochastic domains*, Artificial Intelligence 101, 99–134.
  DOI `10.1016/S0004-3702(98)00023-X`.
- Cowling, Powley, Whitehouse (2012), *Information Set Monte Carlo Tree Search*,
  IEEE TCIAIG 4(2), 120–143. DOI `10.1109/TCIAIG.2012.2200894`.
- Allis, van der Meulen, van den Herik (1994), *Proof-number search*, Artificial
  Intelligence 66, 91–124. DOI `10.1016/0004-3702(94)90004-3`.
- Sheppard (2002), *World-championship-caliber Scrabble*, Artificial
  Intelligence 134, 241–275. DOI `10.1016/S0004-3702(01)00166-7`.

These are source identities, not claims that the methods were reproduced in
Mitsake.
