# Plan: lossless AI-context compaction

Status: Phase 1 in progress (2026-12-05). Compaction-only; **not** the live engine route (`TASK.md` + `AGENT_CURRENT.md` govern that). Does **not** replace those files or `tasks/plan.md` / `tasks/todo.md`. Physical lossless bar is already specified in [`cleanup-agent-instructions.md`](cleanup-agent-instructions.md); this plan adds measured inventory, current agent-harness research, and an order of operations that can run beside engine work.

## Goal alignment

Project intent (`docs/intent/scrabble-ai.md`) and the integration mission (`docs/plan/mitsake-integration-efficiency-mission.md`): make **mitsake** beat pinned Macondo SIMMING on fair panels with lower thinking time. Compaction exists to make that work cheap for agents, **not** to rewrite science, weaken `CONSTRAINTS.md`, or change champion/defaults.

Two distinct outcomes (from the cleanup contract):

1. **Less default context** — routing + catalog + on-demand originals.
2. **Less working-tree storage** — reversible archives with byte-for-byte restore. Git pack size does **not** fall without history rewrite, which this repo forbids.

## Baseline (this checkout, `63e9026b`, clean `main`)

| Scope | Size / count |
| --- | --- |
| Working tree | ~4.1 GB |
| `mitsake/scrabble_native/target/` (gitignored) | ~1.24 GB |
| Tracked HEAD | ~835 MB across **18,084** files |
| `ai-vault-scrabble/` | **815.7 MB / 16,250 files** (~98% of tracked bytes) |
| `mitsake/` tracked | **17.5 MB / 1,755 files** (the actual engine) |
| `.git` pack | **474 MB** |
| Experiments dir | ~819 MB; **15,693** files (7,165 json, 3,004 jsonl, 2,695 log, 2,424 md) |
| Always-on markdown | `AGENT_CURRENT.md` 48 KB; `tasks/todo.md` 92 KB; `tasks/plan.md` 25 KB vs load-rule target ~25-line routing + 12k-char bootstrap |

Largest tracked objects are experiment dumps (22 MB txt, ~10 MB json, repeated ~8 MB `M-660_training_input_v*.zip`). No `.cursorignore` / `.cursorindexingignore`. `docs/context/` and `archives/` from the cleanup contract do not exist yet.

## Research (what to copy)

Sources: [AGENTS.md](https://agents.md/), [Agent Skills](https://agentskills.io/), [Adobe repo harness — progressive discovery](https://opensource.adobe.com/ai-repo-harness-guide/04-Harness-Components/), [Cursor ignore files](https://prod.cursor.com/docs/reference/ignore-file), [Cursor indexingignore vs ignore](https://eastondev.com/blog/en/posts/dev/20260115-cursor-codebase-index-optimization/), Git LFS / partial clone / sparse checkout (Atlassian LFS, Azure DevOps repo-scale labs).

| Technique | Use here | Do not |
| --- | --- | --- |
| **Storage ≠ retrieval** (already in `AGENT_LOAD_RULES.md`) | Enforce it. Slim always-on files; keep originals. | Treat a summary as the evidence. |
| **Progressive disclosure** | Root `AGENTS.md` (~200 lines) as a map; nested `mitsake/AGENTS.md` and `ai-vault-scrabble/AGENTS.md`; skills load body only when triggered. | Dump experiment history into rules. |
| **INVARIANTS vs operations** | Point `AGENTS.md` at existing `CONSTRAINTS.md`; do not duplicate gates. | Second copy of promotion rules. |
| **`.cursorindexingignore`** | Exclude `*.json`, `*.jsonl`, `*.log`, `*.npz`, `*.pt`, `*.zip` under experiments from the index; agents can still `@` or Read a named path. | `.cursorignore` on whole `experiments/` (hides evidence Agent may need). |
| **Skills, not encyclopedias** | Keep `scrabble-gated-dev` thin; EX/prereg procedure stays a skill + on-demand templates. | Always-applied rules that paste COMMS protocol or EX history. |
| **Git LFS (forward only)** | Track new bulky artifacts; repo already LFS-tracks NWL23 `.wmp`. | `git lfs migrate --everything` / filter-repo (rewrites SHAs; cleanup contract forbids). |
| **Partial clone + sparse checkout** | Optional developer/agent worktree: `mitsake/` + slim vault md, fetch experiment blobs on demand. | Claim the pack is smaller on disk for people who already cloned full history. |
| **Lossless archives (zip/7z + SHA-256)** | Closed, inactive experiment *groups* after restore rehearsal, per cleanup protocol. | Delete tracked files because a summary exists; wildcard `rm`; GC prune. |

Compression of JSON/JSONL with gzip/zstd is lossless for bytes **inside an archive**; it is not a substitute for keeping the original path in a restore map. Summarization of markdown is **not** lossless.

## Architecture decisions

1. **Do not touch `tasks/todo.md` / `tasks/plan.md` as SoT for M952.** Compaction is a parallel initiative. When the owner opens it, add a `LOOP` line or keep executing from this file + `docs/context/`.
2. **Cleanup contract remains the lossless definition.** Catalog + verified archive before any original leaves its path.
3. **Context first, disk second.** Navigation slim-down does not require moving 815 MB and can proceed while engine work continues, as long as live experiment streams are not archived.
4. **No history rewrite, no `git gc --prune`, no LFS prune.** Working-tree savings ≠ pack savings; report them separately.
5. **Keep experiment `*.md` (prereg, disposition, results) indexable.** Hide bulk telemetry from the index, not the scientific narrative.

## Task list

### Phase 0 — Freeze inventory (no mutation)

- [ ] Timestamp, `HEAD`, dirty/untracked, ignore/LFS rules (this session is a start; persist under `archives/manifests/baseline-YYYYMMDD.*`).
- [ ] Classify experiment dirs: **live / frozen-path-contract / closed-inactive**. Do not archive anything with an open panel, frozen harness path, or dirty writer.
- [ ] Record that `.git`, `target/`, `.venv`, `.tools/` are out of mutation scope.

**Verification:** manifest lists path, bytes, SHA-256 for a first closed batch candidate (e.g. one retired M-series with no live consumer). No files moved.

### Phase 1 — Default context only (reversible markdown/routing)

- [x] Restore `AGENT_CURRENT.md` to routing (~25 lines): LOOP, checkpoint path, mission link, “do not change defaults.” Move the appended experiment diary to `session_checkpoints/` with `agent_load: skip`.
- [x] Split `tasks/todo.md` / `tasks/plan.md` **only with owner confirmation** (M952 is active). Preferred: leave them; add `docs/context/README.md` as the agent map so bootstrap does not need the 92 KB todo body.
- [x] Add root `AGENTS.md` (map: engine cwd `mitsake/`, vault vs code, load-rule caps, links to `CONSTRAINTS.md`, this plan, `AGENT_LOAD_RULES.md`). Nested maps under `mitsake/` and `ai-vault-scrabble/`.
- [x] Add `.cursorindexingignore` for experiment bulk extensions; do **not** ignore `mitsake/` source or vault `*.md` results.
- [x] Tighten always-on Cursor rules if they still duplicate `COMMS_PROTOCOL` (keep `.cursor/rules/scrabble-comms.mdc` as packet syntax only). *(No change: comms rule is already packet-only.)*

**Verification (phase-1 historical):** then-target was bootstrap ≤ 6 files / ~12k chars. Live load rules no longer use those numeric caps; skip archives and bulk greps instead. `git diff` is markdown/ignore only. Pytest not required unless routing scripts change.

Phase 1 landed 2026-12-05: slim `AGENT_CURRENT.md` is 809 chars / 19 lines; five map files sum to 10,433 chars. Copy hash of pre-slim diary verified. `tasks/todo.md` unchanged.

### Phase 2 — Retrieval catalog (no original relocation)

- [x] `docs/context/README.md` as entry: current mission, constraints, champion/seeds pointers, “history is catalogued, not loaded.”
- [x] Machine catalog (CSV/JSONL) of M/EX ids → original paths, status, artifact types. Missing IDs recorded as missing; no invented results.
- [x] Spot-check retrieval (cleanup contract): current impl task; historical success; negative result; protocol failure; superseded instruction; rung-pass vs package-improvement.

**Verification:** seven lookups resolve to real paths; catalog never substitutes for opening the original.

Phase 2 landed 2026-12-05: `docs/context/build_catalog.py` indexed 15,693 experiment files / 994 ids (filename+bytes only). Spot-checks: `docs/context/spot-checks.md`. No originals relocated.

### Phase 3 — One lossless archive rehearsal

- [ ] Pick **one** closed inactive group. Create archive under `archives/` (gitignored unless owner wants tiny manifests tracked).
- [ ] Extract **every** member to a temp dir; compare path set, lengths, SHA-256, required metadata.
- [ ] Only then consider relocating originals: inactive, no frozen consumer at that path, rollback copy retained, restore command documented with spaces-safe paths.
- [ ] Default: **leave originals in git** after a successful rehearsal if there is any doubt; context savings from Phase 1–2 already land.

**Verification:** `reports/CLEANUP-REPORT.md` starts with this batch: before/after working-tree bytes, archive overhead, restore PASS/FAIL. No strength panel.

### Phase 4 — Scale closed batches + forward policy

- [ ] Repeat Phase 3 by experiment range (not one giant zip of the vault).
- [ ] `.gitattributes` LFS for **new** `*.npz`, `*.pt`, large `*.zip` if they must stay in git; prefer not committing raw jsonl progress files at all (write them under gitignored `artifacts/` with a pointer from `results.md`).
- [ ] Document developer clone: full clone vs `git clone --filter=blob:none` + sparse `mitsake/`.
- [ ] Optional later (owner gate): sibling artifact repo or submodule. Not required for AI-friendly sessions.

**Verification:** new experiments add md + small JSON summaries to git; bulk dumps stay ignored or LFS; restore of each archived batch still PASS.

### Checkpoint: done enough for AI-friendly engine work

- [ ] Index no longer treats 10k json/jsonl files as primary corpus.
- [ ] Agent bootstrap cannot ingest `AGENT_CURRENT` novel.
- [ ] Engine pytest gate unchanged (`CONSTRAINTS.md`).
- [ ] Every relocated original has a restore path; unmoved originals remain at original paths.
- [ ] No champion/default/seed/criterion change.

## Risks

| Risk | Mitigation |
| --- | --- |
| Archiving a live M952 / open panel path | Phase 0 live/frozen classification; skip anything with recent writers |
| `.cursorignore` hiding evidence | indexingignore only for bulk binaries/telemetry |
| Overwriting NWL23 todo mid-LOOP | Parallel docs; owner must confirm before splitting todo/plan |
| Claiming git clone is smaller | Report pack vs working tree separately; no rewrite |
| Catalog errors becoming “results” | Catalog is navigation; numbers only by citing original path |

## Out of scope

History rewrite, NASPA/rights, champion promotion, deleting failed experiments, summarizing JSON into “equivalent” tables, installing new runtimes just to compress.

## Suggested first execution slice (after owner ACK)

Phase 1 only: `AGENTS.md` + `.cursorindexingignore` + slim `AGENT_CURRENT.md` with diary moved to a skip checkpoint. Highest AI leverage, fully reversible, no archive tooling yet.
