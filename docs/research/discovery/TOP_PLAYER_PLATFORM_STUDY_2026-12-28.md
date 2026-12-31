# Top-player public platform study (2026-12-28)

**Status:** exploration / retrospective archival descriptive study. **No engine
code, defaults, seeds, experiment-tree nodes, active experiment queue, or
official strength claims were changed or created.** This report and its derived
artifacts are observational inputs for research questions, not confirmation or
promotion evidence.

**Study directory:** `docs/research/discovery/TOP_PLAYER_PLATFORM_STUDY_2026-12-28/`
**Raw data cache (untracked, not committed):** local temp cache
`%LOCALAPPDATA%/Temp/opencode/top_player_study/raw` (fetch scripts accept
`--cache-dir`). Only derived tables, summaries, report, and scripts are committed.

## 1. Summary

We collected public annotated Scrabble game records for Nigel Richards and
comparison groups, verified identity labels before aggregation, parsed GCG
records into derived game/turn features, and compared descriptive behavioral
signatures. No restricted lexicon was read: lexical features are orthographic,
rack-composition, and board-geometry proxies only.

Key retrospective findings (95% game-cluster bootstrap intervals; descriptive):

- **Corpus coverage:** 1,264 unique Cross-tables annotated games selected from
  Woogles metadata: all 580 metadata-identified Nigel Richards games plus
  deterministic samples of five other elite players and 250 non-focal control
  games. **1,264/1,264 GCGs were retrieved**, with 0 fetch failures, 12/12
  stratified Woogles-vs-Cross-tables verification checks matching both move
  lines and lexicon labels. After header-identity reconciliation, **575 games**
  contain parsed Nigel Richards turns; the remaining 5 of 580 metadata Nigel
  games have mismatched/generic headers and are excluded (Section 2). The main
  corpus totals **29,989 valid play turns** across its 1,264 games (30,289
  valid play turns if the 15 separate native audit games are included).
- **Score vs leave composition:** Nigel's mean points per play is close to
  other elite players (all lexicons: 37.09 vs 37.37, diff -0.28 [-1.10, +0.54];
  modern CSW15+: 37.12 vs 38.07, diff -0.95 [-2.03, +0.21]). Compared with
  other elites he has a **lower bingo rate** (all: 17.7% vs 18.9%, diff -1.2 pp
  [-2.4, -0.1]; CSW15+: 16.7% vs 19.4%, diff -2.7 pp [-4.3, -1.0]) but a
  **higher bingo score** (+2.15 points, CI +0.77 to +3.47; CSW15+ +2.62) and
  **higher leave-face value** (+0.56, CI +0.34 to +0.78; CSW15+ +0.64) and
  nonbonus-score-plus-leave proxy (+0.87, CI +0.30 to +1.41; CSW15+ +1.04).
  He retains a higher share of S on plays (49.7% vs 46.3% when holding S;
  CSW15+ 51.2% vs 45.3%, diff +6.0 pp [+0.5, +11.2]) and a somewhat higher
  blank-retention rate (43.3% vs 38.9%; CI overlaps zero).
- **Defensive geometry / opponent reply:** after a Nigel play, the opponent's
  next-play score averages **1.74 points lower** than after other elites
  (CI -2.54 to -0.92; CSW15+ -1.51 [-2.57, -0.40]). Nigel's post-play boards
  have fewer lexicon-free open bingo lanes (-0.36 lanes, CI -0.62 to -0.11;
  CSW15+ -0.59), smaller lane increase (-0.10; CSW15+ -0.14) and fewer open
  premium squares (-0.25, CI -0.48 to -0.03; CSW15+ -0.34), consistent with
  tighter board control. The parallel-to-opening-axis play rate is essentially
  identical across groups (~53%; no axis signal).
- **Opening policy:** conditional on making the opening play, Nigel's opening
  words are shorter (4.63 vs 4.88 tiles, diff -0.25 [-0.53, 0.00]; CSW15+
  -0.43), score less on average (30.6 vs 33.9, CI overlaps), leave more face
  value (3.12 vs 2.50; CSW15+ 3.22 vs 2.54), and are less often 7-tile bingos
  (12.4% vs 19.8%, diff -7.4 pp [-14.4, -0.3]; CSW15+ not conclusive). Overall
  first-turn exchange rates are 9.2% (Nigel), 11.4% (other elite), and 13.8%
  (control), with overlapping intervals. `TheScrabblePlayer100` is a
  self-reported profile name and its native sample is not merged.
- **Exchange / pass / endgame:** top players exchange rarely (turns: Nigel
  1.2%, other elite 1.9%, control 2.7%). Nigel's exchanges are smaller/slightly
  higher-face by type and occur at less-negative mean margins (-6.6 vs -16.6
  other elite, -22.3 control; small n=87). Nigel has a higher **endgame rackout
  rate** (41.6% vs 37.4% other elite, diff +4.2 pp [+0.3, +8.3]; vs 35.5%
  control, +6.1 pp [+3.0, +9.4]) and a higher endgame play score (24.8 vs 23.4
  other elite, CI -0.3 to +3.2; vs 21.5 control, +3.4 [+1.7, +4.9]). The
  local M1476 Search reference shows much lower endgame rackout (23.1%), lower
  leave-one-in-bag rate (9.6% vs 22.4% for Nigel), and 7.5% endgame passes;
  this is a frozen local reference against Macondo, not a strength comparison.
- **Lexicon sensitivity:** the leave-face / bingo-score / lower-exchange /
  lower-opponent-reply pattern persists in the CSW15+ subset. Score differences
  vs other elite become less favourable and remain uncertain. The control
  sample is mostly North American lexicons (NWL-family 5,313 turns vs 841 CSW),
  so control contrasts confound lexicon/era/player selection and are treated as
  descriptive context only.

## 2. Sources, provenance, and compliance

| Source | URL / API method | Use / retrieval | Retrieved (UTC) | Terms / license notes | Redistribution |
|---|---|---|---|---|---|
| Woogles public ConnectRPC/JSON API | `POST https://woogles.io/api/crosstables_service.CrossTablesService/ListAnnotatedGames`; `/GetAnnotatedGame`; `user_service.ProfileService/GetProfile`; `game_service.GameMetadataService/GetRecentGames`; `/GetGCG` | Metadata lists, identity checks, 12-game GCG verification sample, separate 15-game native-account check. Unauthenticated paced requests (~6.2 s minimum spacing); HTTP 429 `Retry-After` honoured. | 2026-12-29 02:06:56Z – 02:29:20Z (annotated/identity); 02:29:36Z – 02:31:06Z (native sample) | Public Woogles API; liwords server code is AGPL-3.0; user-annotated GCG text is third-party content. No API key used. | Raw JSON/GCG cached locally only; **not redistributed**. Derived tables/summaries only. |
| Cross-tables.com public annotated GCG | `GET https://www.cross-tables.com/annotatedselfgcg.php?u=<id>` | Raw GCG for the 1,264 selected annotated games; polite ~0.45 s pacing; 1,264/1,264 successful. | 2026-12-29 02:10:59Z – 02:28:05Z | Public page; `robots.txt` permits the path for `*` but sets `Content-Signal: ai-train=no` and disallows named AI crawlers. Used for observational analysis only; no training/redistribution. | Raw GCGs cached locally only; **not redistributed**. |
| elbbarcs.com Nigel endgame archive | `GET https://elbbarcs.com/en/EndGame/statistics.htm`; `/description.htm`; inspected `RawData.zip` link only | Public context check; raw archive not downloaded. Excluded from quantitative corpus to avoid restricted dictionary assets and unverified reuse terms. | Inspected during session | No raw redistribution; no restricted lexicon read. | None |
| Published WSC/WESPAC/event pages | Not separately scraped | Some event/date/title context exists in annotated metadata/notes; systematic event coverage not claimed. | n/a | Event pages vary; no raw redistribution. | None |
| Local M1476 reference export | `ai-vault-scrabble/AI_Vault/experiments/M1476_main_control_turns.jsonl` (repository file, read-only) | Frozen local Search-vs-Macondo control turns (200 games, 2,391 Search plays) parsed into matching derived features as a **descriptive engine reference only**. | Existing artifact | Local experiment artifact; not public-tournament evidence; no official/strength claim. | Derived features only; raw file unchanged. |

Retrieval date label is 2026-12-29 UTC (session date 2026-12-28 local). The
local raw-cache manifest records endpoint, request body, timestamp, byte count,
SHA-256, and cache path for every request; it is intentionally untracked.
Manifest status summary: Woogles 43 × HTTP 200; Cross-tables 1264 × HTTP 200;
native Woogles 15 × HTTP 200. Initial pacing probes had observed HTTP 429 rate
limiting, so all retrieval used conservative spacing and `Retry-After` handling.
No raw note/description text was committed.

### Identity verification and exclusions

- **Nigel Richards (focal corpus):** exact full-name metadata filter on
  `player_names` (case-insensitive) from `ListAnnotatedGames`. Near-name players
  such as Nigel Peltier and Nigel Roy were excluded by exact filter. Header
  variants `NIGEL RICHARDS`, `nigel richards`, and compact `NigelRichards` were
  reconciled to the canonical name only when the metadata record also identified
  Nigel Richards.
- **Header/metadata audit:** Of 580 metadata Nigel records, 575 were parsed with
  verified header identity. Five metadata Nigel records were **not** aggregated:
  - id 15920: metadata says Nigel Richards, but header/description is Tuoyo
    Mayuku vs Sammy Okosagha (mismatch).
  - id 21322 and id 55706: metadata says Nigel Richards/Jim Kramer or Nigel
    Richards/Brandon Randall, but header is `Quackle` vs `New_Player_1`
    (computer/generic mismatch).
  - id 55228: metadata says Cooper Komatsu vs Nigel Richards, but header uses
    generic `Player_1`/`Player_2` (identity not verifiable from record).
  - id 26848: metadata says Nigel Richards vs David Eldar, but header uses
    aliases `nig`/`deld` only (identity not independently verified).
- **Other elite names:** Adam Logan, Wellington Jighere, Ganesh Asirvatham,
  David Eldar, Hubert Wee; metadata lists matched exact names. Game samples:
  all 580 Nigel metadata records; systematic samples up to 120 each for Adam
  (120/423), Wellington (120/190), Ganesh (25/25), David (120/181), Hubert
  (109/109). Unique selected games: **1,264** after deduplication of overlapping
  focal games.
- **Control pool:** 10 evenly spaced catalogue pages across 513 pages (pages
  1, 58, 115, 172, 229, 285, 342, 399, 456, 513), 949 metadata rows retrieved,
  931 remaining after removing focal names, deterministic sample of 250.
- **`TheScrabblePlayer100` (limited account):** Woogles `GetProfile` returned
  self-reported `first_name: Nigel`, `last_name: Richards`, `full_name: Nigel
  Richards`, `country_code: my`, `user_id: HShy4fjNmFdrZJ63qkECET`. The distinct
  profile `thescrabbleplayer` had blank name and was excluded. The 15 recent
  Woogles-native games for `TheScrabblePlayer100` (2025-03-23 to 2025-03-25,
  14 CSW24 + 1 RD28, 6 resigned, 9 standard; opponents include `1728Scrabble`,
  `Clacker`, `cvhddrtfhgdrtfhdrgh`, etc.) were retrieved separately. Because
  the name is self-reported only and the scores include extreme/atypical results
  (e.g. 1076–4, 41–2344, 610–17, and one 0–0 RD28 game with no turns), this
  sample is **not merged into the Nigel corpus and excluded from all formal
  contrasts**; it is retained only as an identity-caveated coverage note.
  Fourteen of 15 games have turns (186 turns, 184 valid plays); raw metrics are
  present separately in `behavior_metrics.json` for audit transparency.

## 3. Corpus, parsing, and derived data

### Selection and coverage

| Group | Games with turns | Valid turns | Play turns | Challenged plays | Exchanges | Passes | Missing/inconsistent leave | Opponent names |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nigel Richards | 575 | 7,008 | 6,906 | 7 | 87 | 15 | 6 | 186 |
| Other elite (5 players) | 490 | 5,866 | 5,739 | 33 | 114 | 13 | 6 | 139 |
| Control (non-focal) | 250 | 6,467 | 6,237 | 82 | 175 | 55 | 4 | 263 |
| `TheScrabblePlayer100` account turns (unverified, separate) | 14 | 186 | 184 | 1 | 2 | 0 | 0 | 10 |
| M1476 Search reference | 200 | 2,412 | 2,391 | 0 | 0 | 21 | 0 | 1 |
| **Main corpus total (all actors; before engine)** | **1,264** | **30,708** | **29,989 valid plays** | **273 challenged attempts** | **585** | **134** | **26** | — |

Coverage/gate checks for the 1,264 main games (plus 15 native audit games where
noted): 1,264 selected IDs parsed, 0 fetch failures, 0 parse errors, 0 parser
warnings; 68 games carry `#incomplete`; 624 games have annotated notes (counts
only committed, no note text); structured clock/time fields are absent from GCG
(0 turns). Two play turns have board conflicts consistent with source
transcription anomalies, and 26 of 29,989 valid main-corpus play turns (0.09%)
have missing or inconsistent rack/leave accounting. All are retained in derived
counts with flags rather than silently imputed. Including the 15 native audit
games adds 305 play events (300 valid, 5 challenged), 370 turns, and 0 missing
leave records.

### Lexicon mix (by turns; family and version)

| Group | CSW-family turns | NWL-family turns | WOW turns | other/blank | Notable versions (games) |
|---|---:|---:|---:|---:|---|
| Nigel | 5,512 | 1,268 | 160 | 75 | CSW07 115, CSW12 125, CSW15 91, CSW19 47, CSW21 24, CSW24 46; TWL06 63, NWL23 17 |
| Other elite | 5,244 | 449 | 0 | 206 | CSW07 43, CSW12 49, CSW15 108, CSW19 68, CSW21 94, CSW24 72; TWL06 21 |
| Control | 841 | 5,313 | 197 | 198 | TWL06 78, TWL98 27, NWL18 47, NWL23 27, TWL15 21, CSW24 17 |
| Native unverified | 187 | 0 | 0 | 0 | CSW24 14 games; RD28 1 |

Lexicon versions are not mixed silently: aggregate all-lexicon tables are
reported with the mismatch caveat, and CSW-family and modern CSW15+ scopes are
reported separately (`behavior_metrics.json` scopes `all`, `csw`, `csw15_plus`;
`contrasts.csv`; `group_metrics.csv`; `phase_metrics.csv`). Annotated games are
a non-random convenience sample of publicly annotated games, not a random
sample of all tournament games; era, event type, annotator selection, and
opponent/player identity are confounders.

### Parsing conventions and derived schema

- GCG parser handles normal plays, exchanges (including unknown-exchange counts
  such as `-4`), passes, challenged phony withdrawals (`--`), challenge bonuses
  `(challenge)`, time penalties `(time)`, end-of-game rack credits/debits, and
  `#lexicon`/player headers. Challenged phony plays are flagged and excluded
  from ordinary play metrics; 278 challenged attempts were detected.
- **Coordinate normalization:** 472/1,264 main-corpus games (37.3%) were
  recorded in a vertical-first coordinate convention; the board and premium
  layout are symmetric under transpose. For cross-game orientation metrics
  only, each game is transposed when its first play is vertical so that all
  plays are expressed relative to the first-play axis (`parallel_axis_rate` =
  same orientation as first play; the opening itself is normalized horizontal).
  Raw opening orientation (H 686, V 412 among the 1,098 main games with a
  turn-0 play) is retained in `behavior_metrics.json` and is **not**
  interpreted as a behavioral axis preference.
- **Endgame scoring convention:** in the main corpus, 1,201 records use the
  legacy single-line `(RACK) +2×value` credit convention without a separate
  opponent debit line; 35 use explicit two-line credits/debits; 3 are other;
  25 have no adjustment (incomplete/terminal record). Final margins and
  win/loss are preserved under both formats, but absolute final totals can be
  inflated in the single-line convention. Margin-context variables use
  recorded cumulative scores and are approximate in those records; no silent
  reconstruction of hidden totals is claimed.
- **Lexicon-free features:** board occupied/frontier/open-premium counts,
  maximal empty row/column segments ≥7 adjacent to a tile (`open_bingo_lanes`),
  crosses, premium multiplier/counts, opening length/center balance/symmetry,
  word length/blank/high-value/vowel composition, rack/leave length/face,
  balanced leave, blank/S retention, exchange size/face/blank, reply and
  after-bingo context, endgame bag-0 flags, rackout and leave-one-in-bag flags.
  No word validity, dictionary stem/hook, or lexicon asset is used.
- **Tidy outputs:** `derived/games.csv.gz`, `derived/turns_features.csv.gz`
  (all events with `is_turn`/flags, raw rack/word/notes columns deliberately
  omitted), `derived/engine_m1476_search_features.csv.gz`,
  `derived/player_summary.csv`, `derived/behavior_metrics.json`,
  `derived/provenance.json`, and flattened metric CSVs. Raw GCG/JSON stay in
  the local temp cache.
- **Verification sample:** 12 stratified IDs fetched independently from Woogles
  `GetAnnotatedGame` matched the Cross-tables GCG move lines exactly in 12/12
  cases and matched `#lexicon` in 12/12 cases (ID/lexicon list in
  `provenance.json`). This verifies mirror consistency, not the truth of
  individual annotations.

## 4. Descriptive behavioral findings

All values below are per-turn or per-play means with 95% game-cluster bootstrap
intervals (2,000 replicates, fixed seed 20261228), unless stated otherwise.
Intervals quantify sampling variability conditional on this selected annotated
corpus; they do not include annotation-selection or causal uncertainty.

### 4.1 Scoring, bingo, leave, and board geometry (all lexicons)

| Metric | Nigel (n) | Other elite (n) | Control (n) | M1476 Search (n) | Nigel − other elite [95% CI] |
|---|---:|---:|---:|---:|---:|
| Points/play | 37.09 (6,906) | 37.37 (5,739) | 32.45 (6,237) | 34.50 (2,391) | -0.28 [-1.10, +0.54] |
| Bingo rate | 17.7% (6,906) | 18.9% (5,739) | 14.8% (6,237) | 14.1% (2,391) | -1.2 pp [-2.4, -0.1] |
| Bingo mean score | 79.70 (1,221) | 77.55 (1,084) | 76.01 (925) | 78.18 (338) | +2.15 [+0.77, +3.47] |
| Leave face | 3.47 (6,900) | 2.91 (5,733) | 2.25 (6,233) | 4.47 (2,391) | +0.56 [+0.34, +0.78] |
| Nonbonus + leave face | 31.71 (6,900) | 30.84 (5,733) | 27.29 (6,233) | 31.89 (2,391) | +0.87 [+0.30, +1.41] |
| Balanced leave | 85.3% (6,900) | 87.2% (5,733) | 90.0% (6,233) | 78.9% (2,391) | -1.9 pp [-3.6, -0.3] |
| Keeps blank (when held) | 43.3% (928) | 38.9% (782) | 33.0% (694) | 54.1% (364) | +4.4 pp [-1.0, +9.7] |
| Keeps S (when held) | 49.7% (1,946) | 46.3% (1,496) | 42.6% (1,520) | 59.4% (742) | +3.5 pp [-0.1, +7.0] |
| Play on premium square | 91.9% (6,906) | 93.6% (5,739) | 91.4% (6,237) | 92.6% (2,391) | -1.7 pp [-2.6, -0.7] |
| Open bingo lanes after | 14.66 (6,906) | 15.02 (5,739) | 14.80 (6,237) | 15.15 (2,391) | -0.36 [-0.62, -0.11] |
| Δ open lanes | +0.23 (6,906) | +0.33 (5,739) | +0.29 (6,237) | +0.42 (2,391) | -0.10 [-0.19, -0.003] |
| Open premium squares | 11.31 (6,906) | 11.56 (5,739) | 11.51 (6,237) | 10.91 (2,391) | -0.25 [-0.48, -0.03] |
| Cross-play rate | 60.8% | 61.2% | 58.6% | 60.9% | -0.5% [-2.1%, +1.2%] |
| Parallel-to-opening axis | 53.0% | 52.9% | 52.9% | 51.7% | +0.1 pp [-1.8, +1.9] |

CSW15+ sensitivity: Nigel vs other elite retains higher leave face (+0.64
[+0.33, +0.96]), higher nonbonus+leave (+1.04 [+0.25, +1.74]), higher bingo
score (+2.62 [+0.80, +4.54]), lower bingo rate (-2.7 pp [-4.3, -1.0]), higher S
retention (+6.0 pp [+0.5, +11.2]), lower premium usage (-2.3 pp [-3.8, -0.8]),
fewer open lanes after play (-0.59 [-0.97, -0.20]), smaller lane increase
(-0.14 [-0.27, -0.01]), and fewer open premium squares (-0.34 [-0.68, -0.02]).
The CSW15+ per-play score difference is -0.95 [-2.03, +0.21].

Per-elite actor descriptive summary (all lexicons; `derived/player_summary.csv`):
self-selected individual heterogeneity is large (e.g. Adam Logan leave face
2.18 vs Wellington Jighere 3.40; Ganesh has only 25 games), so pooled
`elite_other` contrasts should not be read as a uniform “elite style.”

### 4.2 Opening, axis, and first-turn exchange behavior

Opening metrics below use turn-0 play events only (conditional on making a
first-turn play; games beginning with an opening exchange/pass are represented
in `opening_turn_exchange_rate`/`opening_turn_pass_rate` instead).

| Metric | Nigel (n) | Other elite (n) | Control (n) | M1476 Search (n) | Nigel − other elite [95% CI] |
|---|---:|---:|---:|---:|---:|
| Opening games | 250 | 202 | 210 | 100 | — |
| Opening score | 30.60 (250) | 33.87 (202) | 29.34 (210) | 29.32 (100) | -3.27 [-7.63, +0.52] |
| Opening word length | 4.63 (250) | 4.88 (202) | 4.50 (210) | 4.85 (100) | -0.25 [-0.53, 0.00] |
| Opening leave face | 3.12 (250) | 2.50 (202) | 1.85 (209) | 4.13 (100) | +0.62 [+0.02, +1.20] |
| Symmetric opening rate | 13.2% (250) | 15.3% (202) | 21.9% (210) | 5.0% (100) | -2.1 pp [-8.5, +4.2] |
| Center imbalance (tiles) | 2.44 (250) | 2.60 (202) | 2.28 (210) | 3.21 (100) | -0.17 [-0.46, +0.13] |
| Open lanes immediately after | 13.75 (250) | 14.24 (202) | 13.46 (210) | 14.41 (100) | -0.50 (CI spans) |
| Frontier after | 11.26 (250) | 11.76 (202) | 10.99 (210) | 11.70 (100) | -0.51 (CI spans) |
| Opening bingo rate | 12.4% (250) | 19.8% (202) | 13.8% (210) | 14.0% (100) | -7.4 pp [-14.4, -0.3] |
| First-turn exchange rate | 9.2% (282) | 11.4% (228) | 13.8% (247) | 0.0% (100) | -2.2 pp [-7.3, +3.0] |
| First-turn pass rate | 2.1% (282) | 0.0% (228) | 1.2% (247) | 0.0% (100) | — |
| Opening-reply score | 36.38 (278) | 35.26 (253) | 32.17 (232) | 31.84 (100) | +1.12 (CI spans) |
| Opening-reply bingo rate | 24.5% (278) | 20.9% (253) | 19.8% (232) | 17.0% (100) | +3.6 pp (CI spans) |
| Opening-reply parallel rate | 53.2% (278) | 55.3% (253) | 48.3% (232) | 52.0% (100) | -2.1 pp [-10.4, +6.6] |

CSW15+ opening sensitivity: Nigel vs other elite opening word length -0.43
[-0.80, -0.05], opening leave face +0.67 [-0.12, +1.49] (CI spans zero),
opening bingo rate -7.4 pp [-16.2, +2.0]; opening center imbalance -0.40
[-0.82, +0.01]. Axis findings show no group separation; opening geometry
differences are small relative to interval widths and annotator/era confounding.

### 4.3 Exchange, pass, reply, margin, and opponent-strength adaptation

- **Exchanges:** exchange rate per turn is 1.2% (Nigel), 1.9% (other elite),
  2.7% (control); CSW15+ 1.2%, 2.0%, 2.1%. Nigel exchange events average size
  4.24, face 9.30, leave face 3.21, with mean pre-exchange margin -6.61;
  other elite size 4.67, face 8.56, leave face 2.46, margin -16.62; control
  margin -22.33. Exchanges occurred while trailing in 36.8% of Nigel exchanges
  vs 50.9% other elite and 58.3% control (n=87/114/175; wide intervals).
- **Passes:** rare in elite groups (0.2% of turns; 15 Nigel, 13 other elite),
  versus 0.9% control. M1476 Search has 21 passes (0.9%) and zero exchanges in
  these 200 games, consistent with prior local observations that Search rarely
  chooses exchanges in this frozen configuration; not a general engine claim.
- **After opponent bingo:** Nigel's own bingo rate is 19.1% after opponent
  bingos vs 23.3% other elite (diff -4.2 pp [-7.8, -0.7]) and 17.1% control;
  post-bingo points/play are 42.0 vs 43.4 elite (CI spans zero). CSW15+ post-
  bingo bingo-rate difference is -3.3 pp [-7.8, +1.2].
- **Margin adaptation:** all groups score more when trailing (>20 behind) than
  when leading (>20 ahead): per-play 38.2 vs 35.8 (Nigel), 38.6 vs 35.7 (other
  elite), 32.9 vs 31.4 (control). Bingo rates are similarly higher when trailing
  (20.0% vs 14.5% Nigel; 21.3% vs 14.5% other elite; 15.6% vs 12.2% control).
  This descriptive pattern is common across groups and pooled across game states;
  no unique Nigel-specific adaptation claim is made.
- **Opponent strength:** Nigel scores 38.15/play vs elite opponents (n=999) and
  36.91 vs non-elite opponents (n=5,895); other elite score 36.91 vs elite
  opponents (n=1,064) and 37.48 vs non-elite (n=4,675). Opponent-mix selection
  and lexicon/era confounding prevent causal reading. Opponent next-play score
  is lower after Nigel (34.63 vs 36.37; see above), while opponent bingo rate
  after Nigel is 17.4% vs 18.1% other elite (CI spans zero).

### 4.4 Endgame and phase profile

| Metric | Nigel | Other elite | Control | M1476 Search |
|---|---:|---:|---:|---:|
| Endgame plays/score (bag=0) | 891 / 24.84 | 671 / 23.41 | 755 / 21.47 | 260 / 21.48 |
| Endgame rackout rate | 41.6% | 37.4% | 35.5% | 23.1% |
| Endgame bingo rate | 4.8% | 3.7% | 3.3% | 2.7% |
| Endgame pass rate | 0.4% | 0.4% | 1.7% | 7.5% |
| Leave-one-in-bag rate (bag 2–8) | 22.4% (n=531) | 21.3% (n=464) | 20.7% (n=513) | 9.6% (n=188) |
| Any rack leave-one rate | 4.7% (n=6,900) | 4.9% (n=5,733) | 3.4% (n=6,233) | 6.6% (n=2,391) |

Phase means (all lexicons; score / bingo rate / leave face):

| Phase | Nigel | Other elite | Control | M1476 Search |
|---|---|---|---|---|
| Opening | 33.6 / 18.8% / 3.26 | 34.6 / 20.4% / 2.77 | 30.8 / 17.0% / 1.89 | 30.6 / 15.5% / 4.26 |
| Early | 41.3 / 23.6% / 3.41 | 41.8 / 25.6% / 2.60 | 36.2 / 19.8% / 2.03 | 37.5 / 16.9% / 4.57 |
| Mid | 40.9 / 19.8% / 3.53 | 40.8 / 21.1% / 2.89 | 35.4 / 16.8% / 2.11 | 37.4 / 16.1% / 4.47 |
| Late | 34.5 / 13.9% / 3.97 | 35.2 / 14.3% / 3.60 | 30.1 / 11.1% / 2.69 | 34.5 / 13.0% / 4.88 |
| Endgame | 24.8 / 4.8% / 2.81 | 23.4 / 3.7% / 2.58 | 21.5 / 3.3% / 2.57 | 21.5 / 2.7% / 3.50 |

The local M1476 reference shows higher raw leave face and blank/S retention
than human elites, lower bingo frequency in early/mid phases, more open lanes
after plays, and lower endgame rackout/leave-one rates. These are descriptive
differences under different opponents/lexicon/configurations, not evidence that
changing one feature improves strength.

## 5. Cross-reference to P1–P6 and live research nodes

No tree nodes were edited. The following maps descriptive evidence to current
areas and live nodes; every engine action remains gated by `TASK.md`,
`CONSTRAINTS.md`, `docs/research/METHODOLOGY.md`, and existing node gates.

| Priority / live nodes | Descriptive finding (sample, interval) | Confounders / limits | Supports or challenges current assumption | Concrete bounded proposal & gate / disconfirmers |
|---|---|---|---|---|
| **P1 early/midgame evaluation** — E01–E04, RENEW, RENEW-TURN, RENEW-INNER, A101–A103, A139–A141, G01, SLATE | Nigel vs other elite: leave face +0.56 [+0.34,+0.78], nonbonus+leave +0.87 [+0.30,+1.41], bingo score +2.15 [+0.77,+3.47], bingo rate -1.2 pp [-2.4,-0.1]; M1476 Search has higher leave face (4.47) but lower balanced leave (78.9% vs 85.3%) and lower bingo/score. CSW15+ keeps leave/bingo-score pattern. | Observational; rack/leave proxies not true leave equity; bingo samples n=1,221/1,084; lexicon/era/opponent mix; selected annotated games. | **Supports** a nuanced evaluation split: leave quality and bingo value are distinct from bingo frequency and raw leave-face sum. Does **not** test whether Mitsake's static leave table is mispriced; M1476 reference differences are hypothesis-generating only. | **Proposal P1-A (diagnostic, no default):** on frozen public M1476/archived public-view prefixes, quantify whether candidate score ranking changes when adding only lexicon-free leave-balance/S-blank retention and bingo-score-vs-frequency diagnostic terms; report natural disagreement incidence and paired public-simulation effect with deal-cluster 95% lower bound. Gate: >=5% eligible early/mid turns disagree, positive lower bound on a fresh local block, no hidden-rack use, no clock harm. Disconfirmers: <5% disagreement, CI lower bound <=0, or gain vanishes in exact holdout / opponent-transfer. |
| **P2 opponent-response modeling** — MENU, MENU-CHOICE, MENU-SPEND, MENU-RETURN, MARGIN, MARGIN-REPLACE, A201–A240, ACCESS | After Nigel plays, opponent next-play score -1.74 [-2.54,-0.92]; Nigel post-play open lanes -0.36 [-0.62,-0.11], Δlanes -0.10 [-0.19,-0.003], open premium -0.25 [-0.48,-0.03]; opponent reply bingo rate difference spans zero. After opponent bingo, Nigel's bingo rate -4.2 pp [-7.8,-0.7]. | Opponent identity/mix correlates with actor group; annotated sample selection; board geometry counts are coarse lexicon-free proxies; reply context uses observed next turn, not counterfactual worlds. | **Supports** testing board-geometry/opportunity features in opponent reply models (MENU-RETURN / A231–A240) rather than only score/leave; **challenges** assuming raw opponent-score response is independent of post-play geometry. Does not identify a causal defensive strategy. | **Proposal P2-A:** on frozen M1476 and public-prefix logs, fit and evaluate a held-out prediction task: does a candidate board-geometry signature (open lanes/Δlanes/open premium/frontier/crosses) predict opponent next-play score beyond own score/leave/context? Pre-register split by game/deal; require incremental CV/out-of-sample improvement with cluster CI >0 and then a separate prospective mechanism test (MENU-RETURN). Disconfirmers: no incremental predictive gain after leave/spend/score controls, unstable across CSW15+/NWL subset, or no actionable policy effect. |
| **P3 search architecture / clock** — S/CLOCK, CREDIT, CREDIT-BATCH, CREDIT-RECOURSE, TRIAL-YIELD | This study has **no clock fields** in public GCG and cannot measure thinking time; M1476 only supplies decision elapsed fields from local logs, not tournament clock. | No structured clock coverage; archival annotations are not matched-time comparisons. | **Challenges** using public archival behavior to justify clock/inference allocation directly; supports only diagnostic use of local M1476 with proper clock accounting. | **Proposal P3-A (deferred):** if P1/P2 diagnostics show state-dependent action disagreement, use existing CREDIT/TRIAL-YIELD gates to test whether selective deeper search on those disagreements changes choices within matched clock; no clock claim from this study. Disconfirmers: no disagreement localization or no clock-positive procedural gain. |
| **P4 opening policy / exchange / leave** — A401–A420, CENTER-401–420, AXIS, AXIS-ENTRY, AXIS-REPLY, AXIS-TRADE, FIRSTKEEP, RESERVE, INIT-411–420 | Nigel opening: shorter word (-0.25 tiles), higher opening leave face (+0.62), lower opening bingo (-7.4 pp [-14.4,-0.3]), fewer open lanes after opening (-0.50, CI spans) vs elite; opening exchange 9.2% vs 11.4%; axis-parallel ~53% everywhere (null axis signal); M1476 Search 0% opening exchanges. | Conditional on turn-0 play (250 Nigel openings); raw coordinate convention normalized; opening geometry proxy and lexicon/era mismatch; opening exchange counts small/partial games. | **Supports** opening trade-off nodes (A401/A405/A406/A411/A416, AXIS-TRADE) as plausible diagnostics, especially leave-vs-length and exchange-decision natural incidence; **challenges** a simple horizontal/vertical or symmetry-axis policy story (no signal). | **Proposal P4-A:** rank/rescore frozen opening positions from local logs using only public own rack + empty board, comparing offset/leave/lane-opening variants for disagreements; first verify in current tree whether existing A401–A420 covers each; gate natural incidence and paired public-simulation gain; disconfirmers: null effect, tiny activation, or no difference after opening score/leave controls. |
| **P5 evaluation & transfer infrastructure** — A501–A515, MEASURE, BRIDGE, TRIAL, A507, A514 | Exact mirror verification 12/12; 1,264/1,264 retrieved; 473 games required transpose normalization; 2% lexicon/annotation anomalies; 26 missing leave records; control lexicon skew; public corpus selection bias; per-player heterogeneity. | Observational only; not a matched external panel; no official seeds. | **Supports** adding transparent public-data provenance/schema checks (lexicon version, coordinate convention, challenged-play flags, missingness) to diagnostic intake; **challenges** pooling lexicons or treating archival signatures as labels without controlling selection. | **Proposal P5-A:** keep derived schema + bootstrap scripts as reusable exploratory diagnostic; require future observational studies to report lexicon scope, missingness, identity exclusions, and cluster intervals before citing a behavior. Disconfirmers: schema fails to capture annotation anomalies or cannot link to fresh public/private-independent samples. |
| **P6 endgame exact/hybrid/bag-empty** — A601–A605, PROOF/CERTIFY/RESIDUES/SEPARATOR, A507 | Nigel endgame rackout 41.6% vs 37.4% elite (+4.2 pp [+0.3,+8.3]) and 35.5% control; endgame score 24.84 vs 23.41 elite (CI spans) and 21.47 control; M1476 Search rackout 23.1%, leave-one-in-bag 9.6% vs 22.4%, endgame pass 7.5% vs 0.4% human. CSW15+ Nigel rackout 41.7% vs 39.0% (CI spans). | Endgame events n=891/671/755; bag-before derived from recorded tile plays; single-line endgame scoring conventions; opponent mix and lexicon; M1476 local config not tournament. | **Challenges** assuming endgame bag-empty/leave-one behavior is negligible: human elite sequences reach leave-one-in-bag states ~21–22% of bag-2–8 plays and rackout ~37–42% at bag 0, while M1476 reference differs; **does not** justify reopening closed unconditional endgame branches. | **Proposal P6-A (natural-history audit):** using existing public prefix logs, measure natural incidence of bag 2–8 leave-one states, tied/rackout endgames, and endgame pass/tie lines separately by seat; if incidence is non-negligible, test a bounded diagnostic adapter on natural roots under existing exact-budget gates (A604/A601 or CERTIFY only if within proof budget); explicitly do not reopen unconditional endgame extension without fresh natural reach/cost evidence. Disconfirmers: low natural reach, proof cost > budget, no external action change, or overlap with closed M805/M1291/M1484 evidence. |

## 6. Ranked next steps (proposals only; no active queue growth)

1. **P2-A / MENU-RETURN board-geometry reply prediction audit** — highest
   priority because the archival opponent-reply and lane/premium signal is
   consistent across all-lexicon and CSW15+ scopes and directly tests an
   existing live opponent-response branch without changing engine defaults.
   Gate: incremental out-of-sample prediction on game-split public logs;
   disconfirmers in Section 5.
2. **P1-A / leave-quality vs bingo-value diagnostic** — test on frozen public
   prefixes whether a lexicon-free leave-balance/S-blank/bingo-value
   disagreement produces actionable changes; complements existing E/RENEW/SLATE
   work without assuming the archival signature is a target to imitate.
3. **P4-A / opening trade-off and exchange-incidence diagnostic** — specifically
   tie to existing A401–A420 / AXIS-TRADE checks; verify whether opening
   length-vs-leave or opening exchange states have natural reach; no simple
   axis-preference claim (our normalized data show no signal).
4. **P6-A / endgame natural-history audit** — only as an audit of natural
   incidence/cost, not a request to reopen closed endgame branches; useful if
   leave-one/rackout rate is high in current public/live distributions.
5. **P5-A / reusable public-observation protocol** — maintain provenance,
   coordinate normalization, challenged-play flags, and lexicon/selection
   reporting; supports all above without a strength claim.

## 7. Limitations and open gaps

- Annotation corpus is not a random sample; famous-player games, exhibition
  games, selected tournaments, and annotated “interesting” games dominate. The
  Nigel sample is corpus-complete within the Woogles/Cross-tables annotated
  catalogue, not tournament-complete.
- Five metadata Nigel games were excluded after header identity mismatch;
  alias-rich/unverified accounts and generic `Player_1` headers require explicit
  curation. `TheScrabblePlayer100` is self-reported identity only and is not
  aggregated; its recent native games have unusual score distributions and are
  not evidence of Nigel's play.
- Lexicon versions vary across eras and groups; control is NWL-heavy. CSW15+
  sensitivities narrow the issue but leave era/event/opponent confounding.
- No clock/time-budget data in public GCGs; timing adaptation cannot be tested.
- Lexicon-free behavior proxies cannot establish word validity, hook/stem
  availability, or true leave equity; retrospective racks are archival
  descriptors only and must not become production/hidden-information inputs.
- GCG endgame and challenge adjustment conventions are heterogeneous; margin
  and win/loss are anchored to recorded cumulative scores, with documented
  legacy-inflation caveats. Two board conflicts and 26 missing/inconsistent
  leave records remain flagged at parse time.
- No causal effect, no external panel, no official seeds, no promotion, no
  default change. Any future engine adoption still requires the full
  confirmation/promotion contract.

## 8. Reproduction

The study was run with `mitsake/.venv/Scripts/python.exe` from the repository
root. Set `CACHE` to the local untracked raw cache directory (defaults to
`%LOCALAPPDATA%/Temp/opencode/top_player_study/raw` on Windows):

```powershell
$cache = "$env:LOCALAPPDATA\Temp\opencode\top_player_study\raw"
mitsake\.venv\Scripts\python.exe docs\research\discovery\TOP_PLAYER_PLATFORM_STUDY_2026-12-28\tools\fetch_top_player_study.py --cache-dir $cache
mitsake\.venv\Scripts\python.exe docs\research\discovery\TOP_PLAYER_PLATFORM_STUDY_2026-12-28\tools\fetch_native_sample.py --cache-dir $cache
mitsake\.venv\Scripts\python.exe docs\research\discovery\TOP_PLAYER_PLATFORM_STUDY_2026-12-28\tools\analyze_top_player_study.py --cache-dir $cache
mitsake\.venv\Scripts\python.exe docs\research\discovery\TOP_PLAYER_PLATFORM_STUDY_2026-12-28\tools\summarize_players.py
```

`fetch_top_player_study.py --plan-only` regenerates the deterministic selection
plan without network GCG downloads. The raw cache is not committed; derived
outputs are deterministic conditional on the cached input files (fixed
bootstrap seed 20261228, 2,000 replicates).

### Artifact hashes (SHA-256, this commit)

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `derived/behavior_metrics.json` | 456,603 | `03384ef89566b532f4a090ff594522c90ec8939e59608d80cbf6f5bfef21ec30` |
| `derived/contrasts.csv` | 106,279 | `66c8d000dc37f96db16f2a89a6ed3ba74f8b777f4da721c5b7d37d58cc904528` |
| `derived/engine_m1476_search_features.csv.gz` | 138,049 | `62af68facca07912e730107edffded7c29b67415135ec1e3a9b98217283d612e` |
| `derived/games.csv.gz` | 37,063 | `b0343a55f15adc10aa723fd70daf4b97dc70a8e91155d09fb1b4b296a7edf084` |
| `derived/group_metrics.csv` | 97,711 | `d065d26987466cc88868485586ca582e671e66f9b7781358784273de7b68e156` |
| `derived/phase_metrics.csv` | 34,346 | `c49f745233f044913361fe5410b6918f3d76c3f77406d4345d5d082fbc5b5d17` |
| `derived/player_summary.csv` | 3,734 | `b32f7b751f5b35f81158ead98e1a96a19f852bba1a44ff7d144138e65b636d25` |
| `derived/provenance.json` | 7,532 | `6f3be10d75d90c207841938c95a511b8e02fef73f2f67bf269861237c5e6f227` |
| `derived/turns_features.csv.gz` | 2,191,989 | `004701ff4bccbfe9dbab3cdfb9b3df5899b50d09e0fda62bc23de66871df79d2` |
| `tools/analyze_top_player_study.py` | 90,500 | `deb358b971d4585c8574a3b58a4eedaebe0e3db5a0d1aa4def17d12eb0f89b7f` |
| `tools/fetch_native_sample.py` | 6,742 | `91fa75383d58d96694da0a2f5670be8708cf9267c0991b54fc39452f388b5598` |
| `tools/fetch_top_player_study.py` | 14,627 | `115b643be25cd0def837f41d01f2ee0c4b4684d2dcda84364c87199193047492` |
| `tools/summarize_players.py` | 4,627 | `0ec5b05589be118b822fc5e56e668fa493a6248c890513ede6708589cc487b4f` |

## 9. Machine-readable artifact map

- `derived/behavior_metrics.json` — full nested metrics, group counts,
  bootstrapped CIs, scopes, contrasts, opening distributions, phase tables,
  provenance summary, coverage/gate audit.
- `derived/games.csv.gz` — one row per game: metadata, sources, final scores,
  margins, endgame adjustment style/leftover face, coordinate normalization
  flags, parse/incomplete/note flags.
- `derived/turns_features.csv.gz` — derived event/turn table (no raw rack/word/
  notes/description); filter `is_turn == True` for turns and `is_challenged` flag.
- `derived/engine_m1476_search_features.csv.gz` — matching derived table for
  the local M1476 Search reference turns only.
- `derived/group_metrics.csv`, `derived/contrasts.csv`,
  `derived/phase_metrics.csv`, `derived/player_summary.csv` — flat tables for
  reuse; `derived/provenance.json` — source, timing, terms, identity evidence,
  verification and raw-cache policy.
