#!/usr/bin/env python3
"""Deterministic research evidence, seed-ledger, and compact status lookup.

Builds a local SQLite FTS5 index from authoritative repository artifacts (no
manual duplicates, no network, no LLM calls). Intended to replace repeated full
reads of large logs/ledgers with compact, attributable evidence retrieval.

Examples
--------
python docs/research/tools/research_evidence.py build
python docs/research/tools/research_evidence.py search "paired sampling"
python docs/research/tools/research_evidence.py related M1468
python docs/research/tools/research_evidence.py closed "depth-2"
python docs/research/tools/research_evidence.py ledger --experiment M1472
python docs/research/tools/research_evidence.py status
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Iterable

ROOT_DEFAULT = Path(__file__).resolve().parents[3]
ID_RE = re.compile(r"(?<![A-Za-z0-9])M[-_]?(\d{3,4}[A-Za-z]?)(?![0-9])", re.I)
STOP = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with", "by",
    "from", "that", "this", "is", "are", "was", "were", "be", "as", "at", "it",
    "as", "using", "via", "into", "than", "then", "not", "no", "per", "vs",
    "m", "experiment", "experiments", "result", "results", "test", "tests",
}


def canonical_exp(value: Any) -> str | None:
    if value is None:
        return None
    m = ID_RE.search(str(value))
    return f"M{m.group(1).upper()}" if m else None


def canon_text(text: str) -> str:
    return ID_RE.sub(lambda m: f"M{m.group(1).upper()}", text or "")


def read_text(path: Path, limit: int | None = None) -> str | None:
    try:
        if limit:
            with path.open("r", encoding="utf-8-sig", errors="replace") as f:
                return f.read(limit)
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def load_discovery_helper(root: Path):
    p = root / "docs" / "research" / "discovery" / "tools" / "discovery_tools.py"
    if not p.exists():
        return None
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_mitsake_discovery_tools_ev", str(p))
        if not spec or not spec.loader:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def classify_outcome(text: Any, helper=None) -> str:
    if helper is not None:
        try:
            return helper.classify_outcome(text)
        except Exception:
            pass
    t = str(text or "").lower()
    if not t:
        return "unrecorded"
    if any(k in t for k in ("integrity stop", "infrastructure failure", "aborted", "blocked /")):
        return "invalid_or_aborted"
    if any(k in t for k in ("screen gate passed", "screen passed", "confirmation only",
                            "confirmation required", "advance to confirmation", "pending validation")):
        return "pending_validation"
    if any(k in t for k in ("confirmation gate failed", "screen gate failed", "gate failed",
                            "no advance", "no gain", "did not replicate", "not supported",
                            "regressed", "rejected")):
        return "no_advance"
    if any(k in t for k in ("accepted", "adopted", "promoted")) and not any(
        k in t for k in ("no adoption", "no default", "not accepted", "not adopted")
    ):
        return "accepted"
    if "inconclusive" in t:
        return "inconclusive"
    if any(k in t for k in ("diagnostic", "postmortem", "retrospective", "feasibility",
                            "activation", "preflight", "verification", "audit", "observational",
                            "integrity defect", "failure mode")):
        return "diagnostic"
    return "recorded"


def infer_direction(record: dict[str, Any], helper=None) -> str:
    if helper is not None:
        try:
            return helper.infer_direction(record)[0]
        except Exception:
            pass
    text = " ".join(str(record.get(k) or "") for k in ("mechanism", "hypothesis", "config")).lower()
    rules = [
        ("paired_sampling", r"common[-_ ]rack|paired[-_ ]trial|trial[-_ ]sampling|pair[-_ ]trial|paired sample|common random|\bcrn\b|shared[-_ ]prefix"),
        ("depth2_search", r"depth[-_ ]?2|\bd2\b|full depth|focused depth"),
        ("trial_budget", r"6x16|16 trials|16x|trial budget|trials?\s*=\s*(8|16)"),
        ("opponent_leave", r"opponent[-_ ]leave|opponent leave"),
        ("canonical_order", r"canonical.*unseen|unseen.*order|deterministic.*order|hidden.*order"),
        ("endgame", r"endgame|bag[-_ ]empty|pre[-_ ]endgame|rackout|witness|bag[-_ ]zero"),
        ("spatial_learned_proposal", r"spatial|contrastive|log[-_ ]likelihood|predictor|teacher|learned|proposal"),
        ("candidate_width", r"top[-_ ]12|candidate support|candidates?\s+12|candidate.*width|equity.*floor|lead_floor|candidate.*pool|score.*root|root.*replacement|root[-_ ]error"),
        ("leave_or_utility", r"leave|utility|equity.*eval|evaluation function|refill"),
        ("sampling_or_variance", r"sampling|variance|monte carlo|rollout|particle|determiniz|multifidelity|regret racing"),
    ]
    for name, pattern in rules:
        if re.search(pattern, text):
            return name
    return "unspecified"


def tokens(text: str) -> set[str]:
    out = set()
    for w in re.findall(r"[a-z0-9]+", canon_text(str(text or "")).lower()):
        if len(w) >= 3 and w not in STOP and not re.fullmatch(r"m\d{3,4}[a-z]?", w):
            out.add(w)
    return out


def iter_json_objects(text: str):
    out, issues = [], []
    dec = json.JSONDecoder()
    i = 0
    line = 1
    while i < len(text):
        if text[i].isspace():
            if text[i] == "\n":
                line += 1
            i += 1
            continue
        try:
            obj, end = dec.raw_decode(text, i)
            if isinstance(obj, dict):
                out.append(obj)
            line += text.count("\n", i, end)
            i = end
        except json.JSONDecodeError as exc:
            nl = text.find("\n", i)
            issues.append(f"line {line}: {exc.msg}")
            i = len(text) if nl < 0 else nl + 1
            line += 1
    return out, issues


def chunk_text(text: str, max_chars: int = 6000) -> list[str]:
    text = str(text or "").strip()
    if len(text) <= max_chars:
        return [text] if text else []
    chunks, current = [], []
    size = 0
    for para in re.split(r"\n\s*\n", text):
        p = para.strip()
        if not p:
            continue
        if size + len(p) > max_chars and current:
            chunks.append("\n\n".join(current))
            current, size = [], 0
        if len(p) > max_chars:
            for i in range(0, len(p), max_chars):
                chunks.append(p[i:i + max_chars])
        else:
            current.append(p)
            size += len(p) + 2
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def normalize_fts(text: str) -> str:
    t = canon_text(str(text or "")).lower()
    t = re.sub(r"[_\-/\\]+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t


# ---------------------------------------------------------------------------
# Index building
# ---------------------------------------------------------------------------

def source_signature(root: Path) -> str:
    """Cheap signature of the paths indexed by build_index; used for auto-refresh."""
    items: list[str] = []
    key_files = (
        "docs/research/EXPERIMENTS.jsonl", "docs/plan/benchmark-seeds.md",
        "ai-vault-scrabble/AI_Vault/RESEARCH_LOG.md", "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
        "docs/research/discovery/transfer_library.jsonl",
    )
    for relp in key_files:
        fp = root / relp
        if fp.is_file():
            st = fp.stat(); items.append(f"{relp}:{st.st_mtime_ns}:{st.st_size}")
    globs = (
        ("ai-vault-scrabble/AI_Vault/experiments", "*.md"),
        ("mitsake/scripts", "*.py"), ("mitsake/scrabble_engine", "*.py"),
        ("docs/research/tools", "*.py"), ("observability", "*.py"),
        ("docs/research/reliability/records", "*.json"),
        ("docs/research/reliability/matrices", "*.json"),
    )
    for relp, pattern in globs:
        d = root / relp
        if not d.is_dir():
            items.append(f"{relp}:{pattern}:0:missing")
            continue
        files = sorted(d.glob(pattern))
        # Include count and digest of names/mtimes/sizes; catches additions, deletions and edits.
        stat_list = []
        for fp in files:
            try:
                st = fp.stat(); stat_list.append((fp.name, st.st_mtime_ns, st.st_size))
            except OSError:
                pass
        if not stat_list:
            items.append(f"{relp}:{pattern}:0:missing")
            continue
        digest = hashlib.sha256(repr(stat_list).encode("utf-8", errors="replace")).hexdigest()[:16]
        items.append(f"{relp}:{pattern}:{len(stat_list)}:{digest}")
    return hashlib.sha256("|".join(items).encode("utf-8", errors="replace")).hexdigest()


def build_index(root: Path, index_path: Path) -> dict[str, Any]:
    started = time.perf_counter()
    sig = source_signature(root)
    helper = load_discovery_helper(root)
    docs: dict[str, dict[str, Any]] = {}
    seed_rows: list[dict[str, Any]] = []
    parse_issues: list[str] = []

    def add_doc(doc_id: str, kind: str, body: str, *, experiment_id: str | None = None,
                path: str = "", title: str = "", status: str = "", metadata: dict | None = None):
        if doc_id in docs:
            return
        body = str(body or "").strip()
        if not body and not title:
            return
        docs[doc_id] = {
            "doc_id": doc_id, "kind": kind, "experiment_id": experiment_id,
            "path": path, "title": (title or doc_id)[:240], "status": status or "record",
            "body": body, "metadata": metadata or {},
        }

    # 1. Structured experiment register
    exp_jsonl = root / "docs" / "research" / "EXPERIMENTS.jsonl"
    if exp_jsonl.is_file():
        text = read_text(exp_jsonl) or ""
        objs, issues = iter_json_objects(text)
        parse_issues.extend(f"EXPERIMENTS.jsonl: {x}" for x in issues)
        for rec in objs:
            exp = canonical_exp(rec.get("experiment") or rec.get("id") or rec.get("experiment_id"))
            if not exp:
                continue
            outcome = rec.get("outcome")
            status = classify_outcome(outcome, helper)
            direction = infer_direction(rec, helper)
            meta = dict(rec)
            meta["experiment"] = exp
            meta["outcome_class"] = status
            meta["direction"] = direction
            body = json.dumps(rec, ensure_ascii=False, sort_keys=True)
            add_doc(f"experiment:{exp}:register", "experiment", body, experiment_id=exp,
                    path=rel(root, exp_jsonl), title=f"{exp} {str(rec.get('hypothesis') or '')[:140]}",
                    status=status, metadata=meta)

    # 2. Seed ledger table rows (read-only parse; never modifies ledger)
    ledger = root / "docs" / "plan" / "benchmark-seeds.md"
    if ledger.is_file():
        for ln, line in enumerate((read_text(ledger) or "").splitlines(), start=1):
            if not line.lstrip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4 or not cells[0].isdigit():
                continue
            try:
                start = int(cells[0])
                count = int(cells[1]) if cells[1].isdigit() else None
                end = int(cells[2]) if cells[2].isdigit() else (start + count - 1 if count else start)
            except ValueError:
                continue
            status = cells[3]
            desc = " | ".join(cells[4:]) if len(cells) > 4 else ""
            exp = canonical_exp(desc)
            seed_rows.append({"seed_start": start, "seed_end": end, "seed_count": count,
                              "status": status, "experiment_id": exp, "description": desc,
                              "path": rel(root, ledger), "line_no": ln})
            add_doc(f"seedrow:{start}:{end}:{ln}", "seed_row",
                    f"seeds {start} {end} count {count} status {status} {desc}",
                    experiment_id=exp, path=rel(root, ledger),
                    title=f"seeds {start}-{end} {status} {exp or ''}".strip(),
                    status=status or "seed", metadata=seed_rows[-1])

    # 3. Vault narrative artifacts (closeout/results/preregistration/etc.)
    vault = root / "ai-vault-scrabble" / "AI_Vault"
    exp_dir = vault / "experiments"
    if exp_dir.is_dir():
        key_re = re.compile(r"(closeout|results|preregistration|protocol_amendment|disposition)", re.I)
        for p in sorted(exp_dir.glob("*.md")):
            if not key_re.search(p.name):
                continue
            try:
                if p.stat().st_size > 300_000:
                    continue
            except OSError:
                continue
            text = read_text(p)
            if text is None:
                continue
            exp = canonical_exp(p.name)
            name_l = p.name.lower()
            if "closeout" in name_l:
                kind = "closeout"
            elif "results" in name_l:
                kind = "results"
            elif "preregistration" in name_l:
                kind = "preregistration"
            elif "disposition" in name_l:
                kind = "disposition"
            else:
                kind = "artifact"
            if kind in ("closeout", "results"):
                head = text[:1600]
                status = classify_outcome(head, helper)
                if status in ("recorded", "unrecorded") and exp:
                    status = "record"
            else:
                status = "preregistration" if kind == "preregistration" else "record"
            first = next((ln.strip() for ln in text.splitlines() if ln.strip()), p.name)
            add_doc(f"vault:{p.name}", kind, text, experiment_id=exp, path=rel(root, p),
                    title=first.lstrip("# ").strip()[:220], status=status,
                    metadata={"filename": p.name})

    # 4. Vault research log lines containing experiment IDs
    rlog = vault / "RESEARCH_LOG.md"
    if rlog.is_file():
        for ln, line in enumerate((read_text(rlog) or "").splitlines(), start=1):
            exp = canonical_exp(line)
            if not exp:
                continue
            status = classify_outcome(line[:1200], helper)
            add_doc(f"research_log:{ln}", "research_log", line, experiment_id=exp,
                    path=rel(root, rlog), title=line[:180], status=status,
                    metadata={"line_no": ln})

    # 5. AGENT_CURRENT state lines with experiment IDs
    ac = vault / "AGENT_CURRENT.md"
    if ac.is_file():
        for ln, line in enumerate((read_text(ac) or "").splitlines(), start=1):
            if len(line.strip()) < 30:
                continue
            exp = canonical_exp(line)
            if not exp:
                continue
            add_doc(f"agent_current:{ln}", "agent_current", line, experiment_id=exp,
                    path=rel(root, ac), title=line.strip()[:180],
                    status="state", metadata={"line_no": ln})

    # 6. Reliability matrices / verification records
    rel_dir = root / "docs" / "research" / "reliability"
    for sub, kind in (("matrices", "reliability_matrix"), ("records", "verification_record")):
        d = rel_dir / sub
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.json")):
            text = read_text(p)
            if text is None:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError as exc:
                parse_issues.append(f"{rel(root, p)}: {exc}")
                continue
            exp = canonical_exp(obj.get("experiment_id") or obj.get("experiment") or p.name)
            add_doc(f"{kind}:{p.name}", kind, json.dumps(obj, ensure_ascii=False, sort_keys=True),
                    experiment_id=exp, path=rel(root, p),
                    title=f"{exp or ''} {obj.get('hypothesis') or p.name}"[:200],
                    status="record", metadata={"filename": p.name})

    # 7. Transfer library
    tlib = root / "docs" / "research" / "discovery" / "transfer_library.jsonl"
    if tlib.is_file():
        objs, issues = iter_json_objects(read_text(tlib) or "")
        parse_issues.extend(f"transfer_library.jsonl: {x}" for x in issues)
        for o in objs:
            tid = str(o.get("id") or "")
            if not tid:
                continue
            add_doc(f"transfer:{tid}", "transfer", json.dumps(o, ensure_ascii=False, sort_keys=True),
                    experiment_id=None, path=rel(root, tlib),
                    title=f"{tid} {o.get('title','')}"[:220], status=str(o.get("status", "record")),
                    metadata=o)

    # 8. Guidance / literature / negative results
    guidance = [
        ("docs/research/NEGATIVE_RESULTS.md", "negative_results"),
        ("docs/research/LITERATURE.md", "literature"),
        ("docs/research/RESEARCH_ROADMAP.md", "guidance"),
        ("docs/research/RELIABILITY_RECORDS.md", "guidance"),
        ("docs/research/reliability/RELIABILITY_RECORDS.md", "guidance"),
        ("docs/research/reliability/TESTING_TOOLING.md", "guidance"),
        ("docs/research/discovery/PROTOCOL.md", "guidance"),
        ("docs/research/discovery/TRANSFER_LIBRARY.md", "guidance"),
        ("docs/research/discovery/CAPABILITY_AUDIT.md", "guidance"),
        ("docs/research/discovery/EXTERNAL_RESOURCES.md", "guidance"),
        ("docs/research/humanities/EXPERTISE_AND_HUMANITIES_REVIEW.md", "guidance"),
        ("docs/research/humanities/APPLICATIONS.md", "guidance"),
        ("docs/research/humanities/README.md", "guidance"),
        ("ai-vault-scrabble/AI_Vault/CROSS_GAME_INSIGHTS.md", "literature"),
        ("ai-vault-scrabble/AI_Vault/STRENGTH_CROSS_DISCIPLINE_NOTES.md", "guidance"),
        ("ai-vault-scrabble/AI_Vault/ENGINEERING_LESSONS.md", "guidance"),
        ("ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md", "guidance"),
        ("ai-vault-scrabble/AI_Vault/RESEARCH_INDEX.md", "literature"),
    ]
    for relp, kind in guidance:
        p = root / relp
        if not p.is_file():
            continue
        text = read_text(p)
        if text is None:
            continue
        chunks = chunk_text(text)
        first = next((ln.strip() for ln in text.splitlines() if ln.strip()), p.name)
        for idx, ch in enumerate(chunks):
            add_doc(f"guidance:{relp}#{idx}", kind, ch, path=rel(root, p),
                    title=f"{first.lstrip('# ').strip()[:150]} [{idx}]", status="guidance",
                    metadata={"source": relp, "chunk": idx})

    # 9. Script/source-location metadata (filenames only; no source code copied)
    for pattern, base in (
        ("*.py", root / "mitsake" / "scripts"),
        ("*.py", root / "mitsake" / "scrabble_engine"),
        ("*.py", root / "docs" / "research" / "tools"),
        ("*.py", root / "observability"),
    ):
        if not base.is_dir():
            continue
        for p in sorted(base.glob(pattern)):
            exp = canonical_exp(p.name)
            body = f"{p.name} {rel(root, p)}"
            add_doc(f"script:{rel(root, p)}", "script", body, experiment_id=exp,
                    path=rel(root, p), title=p.name, status="source",
                    metadata={"filename": p.name})

    # Write database atomically
    index_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix="research_index_", suffix=".sqlite", dir=str(index_path.parent))
    os.close(fd)
    tmp = Path(tmp_name)
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(str(tmp))
    try:
        con.executescript("""
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
            CREATE TABLE docs(doc_id TEXT PRIMARY KEY, kind TEXT NOT NULL, experiment_id TEXT,
                              path TEXT, title TEXT, status TEXT, body TEXT, metadata TEXT);
            CREATE INDEX idx_docs_exp ON docs(experiment_id);
            CREATE INDEX idx_docs_kind ON docs(kind);
            CREATE INDEX idx_docs_status ON docs(status);
            CREATE VIRTUAL TABLE docs_fts USING fts5(content, doc_id UNINDEXED,
                                                      kind UNINDEXED, experiment_id UNINDEXED,
                                                      tokenize='unicode61');
            CREATE TABLE seed_rows(seed_start INTEGER, seed_end INTEGER, seed_count INTEGER,
                                   status TEXT, experiment_id TEXT, description TEXT,
                                   path TEXT, line_no INTEGER);
            CREATE INDEX idx_seed_exp ON seed_rows(experiment_id);
        """)
        for d in sorted(docs.values(), key=lambda x: x["doc_id"]):
            cur = con.execute(
                "INSERT INTO docs(doc_id,kind,experiment_id,path,title,status,body,metadata) VALUES(?,?,?,?,?,?,?,?)",
                (d["doc_id"], d["kind"], d["experiment_id"], d["path"], d["title"],
                 d["status"], d["body"], json.dumps(d["metadata"], ensure_ascii=False, sort_keys=True)),
            )
            content = normalize_fts(f"{d['doc_id']} {d['experiment_id'] or ''} {d['title']} {d['body']}")
            con.execute(
                "INSERT INTO docs_fts(rowid,content,doc_id,kind,experiment_id) VALUES(?,?,?,?,?)",
                (cur.lastrowid, content, d["doc_id"], d["kind"], d["experiment_id"]),
            )
        for s in seed_rows:
            con.execute(
                "INSERT INTO seed_rows(seed_start,seed_end,seed_count,status,experiment_id,description,path,line_no) "
                "VALUES(?,?,?,?,?,?,?,?)",
                (s["seed_start"], s["seed_end"], s["seed_count"], s["status"],
                 s["experiment_id"], s["description"], s["path"], s["line_no"]),
            )
        # deterministic docs metadata: seed rows represented as docs above too
        meta = {
            "schema": "mitsake-research-evidence-v1",
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "root": str(root),
            "docs": len(docs),
            "seed_rows": len(seed_rows),
            "parse_issues": parse_issues,
            "source_signature": sig,
            "kinds": sorted({d["kind"] for d in docs.values()}),
        }
        for k, v in meta.items():
            con.execute("INSERT INTO meta(key,value) VALUES(?,?)", (k, json.dumps(v) if isinstance(v, (list, dict)) else str(v)))
        con.commit()
    finally:
        con.close()
    tmp.replace(index_path)
    meta["build_seconds"] = round(time.perf_counter() - started, 3)
    meta["index_path"] = str(index_path)
    return meta


def ensure_db(root: Path, index_path: Path, *, auto_refresh: bool = True) -> bool:
    """Build if missing; with auto_refresh rebuild when indexed sources changed."""
    if not index_path.is_file():
        build_index(root, index_path)
        return True
    if not auto_refresh:
        return False
    try:
        con = sqlite3.connect(f"file:{index_path}?mode=ro", uri=True)
        row = con.execute("select value from meta where key='source_signature'").fetchone()
        con.close()
        if row and row[0] == source_signature(root):
            return False
    except Exception:
        pass
    build_index(root, index_path)
    return True


def connect(index_path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{index_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


# ---------------------------------------------------------------------------
# Queries
# ---------------------------------------------------------------------------

def fts_query(q: str) -> tuple[str, str]:
    qn = canon_text(q or "")
    terms = []
    for t in re.findall(r"[A-Za-z0-9]+", qn.lower()):
        if t not in terms:
            terms.append(t)
    if not terms:
        return "", "or"
    and_q = " AND ".join(f'"{t}"' for t in terms[:12])
    or_q = " OR ".join(f'"{t}"' for t in terms[:12])
    return and_q, or_q


def search_docs(con: sqlite3.Connection, query: str, *, limit: int = 8,
                kind: str | None = None, experiment: str | None = None,
                status: str | None = None) -> list[dict[str, Any]]:
    and_q, or_q = fts_query(query)
    if not and_q:
        return []
    exp = canonical_exp(experiment) if experiment else None
    filters, params = [], []
    if kind:
        filters.append("docs.kind = ?")
        params.append(kind)
    if exp:
        filters.append("docs.experiment_id = ?")
        params.append(exp)
    if status:
        filters.append("docs.status = ?")
        params.append(status)
    where_extra = (" AND " + " AND ".join(filters)) if filters else ""
    base = (
        "SELECT docs.doc_id, docs.kind, docs.experiment_id, docs.path, docs.title, docs.status, "
        "docs.metadata, snippet(docs_fts, 0, '[', ']', '…', 16) AS snippet, bm25(docs_fts) AS score "
        "FROM docs_fts JOIN docs ON docs.rowid = docs_fts.rowid "
        "WHERE docs_fts MATCH ?" + where_extra + " ORDER BY score LIMIT ?"
    )
    rows = con.execute(base, [and_q, *params, limit]).fetchall()
    if len(rows) < min(3, limit):
        try:
            rows2 = con.execute(base, [or_q, *params, limit]).fetchall()
            seen = {r["doc_id"] for r in rows}
            rows.extend(r for r in rows2 if r["doc_id"] not in seen)
            rows = rows[:limit]
        except sqlite3.OperationalError:
            pass
    out = []
    for r in rows:
        meta = {}
        try:
            meta = json.loads(r["metadata"] or "{}")
        except Exception:
            pass
        snip = re.sub(r"\s+", " ", str(r["snippet"] or "")).strip()
        out.append({
            "doc_id": r["doc_id"], "kind": r["kind"], "experiment_id": r["experiment_id"],
            "path": r["path"], "title": r["title"], "status": r["status"],
            "snippet": snip[:420], "score": round(float(r["score"]), 2) if r["score"] is not None else None,
            "metadata": meta,
        })
    return out


def format_search(results: list[dict[str, Any]], query: str) -> str:
    if not results:
        return f"No evidence matches for {query!r}."
    lines = [f"Evidence matches for {query!r} ({len(results)}):"]
    for r in results:
        exp = f" {r['experiment_id']}" if r["experiment_id"] else ""
        lines.append(f"- {r['kind']}{exp} | {r['status']} | {r['doc_id']} | {r['path']}")
        lines.append(f"  {r['title'][:160]}")
        if r["snippet"]:
            lines.append(f"  {r['snippet'][:300]}")
    return "\n".join(lines)


def _load_experiment_meta(con: sqlite3.Connection, exp: str) -> dict[str, Any] | None:
    row = con.execute("SELECT metadata FROM docs WHERE doc_id = ?", (f"experiment:{exp}:register",)).fetchone()
    if row:
        try:
            return json.loads(row["metadata"] or "{}")
        except Exception:
            return None
    return None


def related_evidence(con: sqlite3.Connection, exp_raw: str, limit: int = 5) -> dict[str, Any]:
    exp = canonical_exp(exp_raw)
    if not exp:
        return {"ok": False, "error": f"invalid experiment id: {exp_raw!r}"}
    records = [dict(r) for r in con.execute(
        "SELECT doc_id,kind,experiment_id,path,title,status,metadata FROM docs "
        "WHERE experiment_id = ? ORDER BY kind, doc_id", (exp,)).fetchall()]
    if not records and not con.execute("SELECT 1 FROM docs_fts WHERE docs_fts MATCH ? LIMIT 1", (f'"{exp.lower()}"',)).fetchone():
        return {"ok": False, "error": f"no evidence found for {exp}"}
    meta = _load_experiment_meta(con, exp)
    if meta is None:
        # fallback: parse any register-like doc or title
        meta = {}
    status = meta.get("outcome_class") or next((r["status"] for r in records if r["kind"] == "experiment"), "unknown")
    outcome = meta.get("outcome") or ""
    artifacts = []
    reg_artifact = meta.get("artifact")
    if isinstance(reg_artifact, str):
        for piece in re.split(r"[;\n]", reg_artifact):
            piece = piece.strip()
            if piece:
                artifacts.append(piece)
    for r in records:
        if r["kind"] in ("vault", "artifact", "closeout", "results", "preregistration", "reliability_matrix", "verification_record", "disposition"):
            if r["path"] and r["path"] not in artifacts:
                artifacts.append(r["path"])
    # de-duplicate while keeping order
    seen = set()
    artifacts = [a for a in artifacts if not (a in seen or seen.add(a))][:16]

    seeds = [dict(r) for r in con.execute(
        "SELECT seed_start,seed_end,seed_count,status,experiment_id,description,path,line_no "
        "FROM seed_rows WHERE experiment_id = ? ORDER BY seed_start", (exp,)).fetchall()]
    transfer = []
    for r in con.execute("SELECT doc_id,title,status,metadata,path FROM docs WHERE kind='transfer'").fetchall():
        try:
            m = json.loads(r["metadata"] or "{}")
        except Exception:
            m = {}
        ev = [canonical_exp(x) for x in (m.get("evaluated_in") or [])]
        if exp in ev:
            transfer.append({"id": m.get("id"), "title": m.get("title"), "status": m.get("status"),
                             "path": r["path"]})

    # Related experiments: same direction first, then token overlap.
    target_tokens = tokens(" ".join(str(meta.get(k) or "") for k in ("hypothesis", "mechanism", "config")))
    target_dir = meta.get("direction")
    related = []
    for r in con.execute("SELECT metadata FROM docs WHERE kind='experiment'").fetchall():
        try:
            m = json.loads(r["metadata"] or "{}")
        except Exception:
            continue
        oid = canonical_exp(m.get("experiment"))
        if not oid or oid == exp:
            continue
        ot = tokens(" ".join(str(m.get(k) or "") for k in ("hypothesis", "mechanism", "config")))
        overlap = len(target_tokens & ot)
        same_dir = bool(target_dir and m.get("direction") == target_dir and target_dir != "unspecified")
        score = overlap + (4 if same_dir else 0)
        if score > 0:
            related.append((score, oid, m.get("outcome_class") or "recorded",
                            m.get("direction"), (m.get("outcome") or "")[:180],
                            (m.get("artifact") or "")[:180], m.get("next_action") or ""))
    related.sort(key=lambda x: (-x[0], x[1]))
    # Related evidence docs via experiment ID/register tokens
    more = search_docs(con, f"{exp} {meta.get('mechanism') or ''}", limit=max(limit, 4))
    warnings = []
    reconsideration = {
        "scope": "candidate_or_cohort_on_tested_conditions",
        "mechanism_exhausted": False,
        "requires_material_difference_or_new_evidence": False,
        "material_difference_options": [
            "different representation/information state/objective",
            "different evaluator/search architecture or training distribution",
            "different activation or complementary mechanism combination",
            "corrected foundational/integrity defect",
            "different computational allocation/approximation/optimization",
        ],
        "note": "Historical verdict remains about the tested configuration/cohort; not automatic proof the underlying mechanism is exhausted. See docs/research/METHODOLOGY.md.",
    }
    if status in ("no_advance", "invalid_or_aborted"):
        reconsideration["requires_material_difference_or_new_evidence"] = True
        warnings.append(
            f"candidate/cohort closed on tested conditions ({status}); this is not mechanism exhaustion. "
            "Do not merely retune the same configuration on the same cohort; reconsider only with a recorded "
            "material difference (representation/objective/evaluator/activation/foundation fix/complement) "
            "or genuinely new evidence, then use fresh independent evidence for confirmation.")
    if not meta:
        warnings.append("no structured EXPERIMENTS.jsonl record found; inspect vault artifacts")
    return {
        "ok": True, "experiment_id": exp, "status": status, "direction": target_dir,
        "research_stage": meta.get("research_stage") or "historical_unspecified",
        "reconsideration": reconsideration,
        "date": meta.get("date"), "hypothesis": meta.get("hypothesis"), "mechanism": meta.get("mechanism"),
        "config": meta.get("config"), "outcome": outcome,
        "outcome_class": status, "primary_metric": meta.get("primary_metric"),
        "metrics": meta.get("metrics"), "uncertainty": meta.get("uncertainty"),
        "next_action": meta.get("next_action"),
        "artifacts": artifacts,
        "seeds": [{
            "range": f"{s['seed_start']}-{s['seed_end']}", "count": s["seed_count"],
            "status": s["status"], "description": (s["description"] or "")[:200],
            "path": s["path"], "line": s["line_no"],
        } for s in seeds],
        "reliability": [{"kind": r["kind"], "path": r["path"], "title": r["title"]}
                        for r in records if r["kind"] in ("reliability_matrix", "verification_record")],
        "transfer": transfer,
        "related_experiments": [{
            "id": x[1], "outcome_class": x[2], "direction": x[3], "outcome": x[4],
            "artifact": x[5], "next_action": x[6], "score": x[0],
        } for x in related[:limit]],
        "other_evidence": [{"kind": r["kind"], "doc_id": r["doc_id"], "path": r["path"],
                            "snippet": r["snippet"][:260]} for r in more[:max(3, limit - 2)]],
        "warnings": warnings,
    }


def format_related(card: dict[str, Any]) -> str:
    if not card.get("ok"):
        return json.dumps(card, ensure_ascii=False)
    lines = [
        f"{card['experiment_id']} [{card['status']}] direction={card.get('direction') or '?'} date={card.get('date') or '?'}",
        f"Hypothesis: {str(card.get('hypothesis') or '')[:260]}",
        f"Outcome: {str(card.get('outcome') or '')[:260]}",
    ]
    if card.get("next_action"):
        lines.append(f"Next: {str(card['next_action'])[:220]}")
    if card.get("warnings"):
        lines.append("Warnings: " + "; ".join(card["warnings"]))
    rec = card.get("reconsideration") or {}
    if rec.get("scope"):
        lines.append("Reconsideration: historical closure is candidate/cohort-scoped, not proof of mechanism exhaustion; "
                     "material difference + fresh confirmation evidence needed (docs/research/METHODOLOGY.md).")
    if card.get("seeds"):
        lines.append("Seeds:")
        for s in card["seeds"]:
            lines.append(f"  - {s['range']} ({s['status']}): {s['description'][:130]}")
    if card.get("artifacts"):
        lines.append("Artifacts: " + "; ".join(card["artifacts"][:10]))
    if card.get("reliability"):
        lines.append("Reliability: " + "; ".join(r["path"] for r in card["reliability"][:4]))
    if card.get("transfer"):
        lines.append("Transfer: " + "; ".join(f"{t['id']} ({t['status']})" for t in card["transfer"]))
    if card.get("related_experiments"):
        lines.append("Related:")
        for x in card["related_experiments"]:
            lines.append(f"  - {x['id']} [{x['outcome_class']}] {str(x['outcome'])[:130]}")
    return "\n".join(lines)


def closed_evidence(con: sqlite3.Connection, topic: str, limit: int = 6) -> list[dict[str, Any]]:
    results = search_docs(con, topic, limit=max(limit * 4, 20))
    by_exp: dict[str, dict[str, Any]] = {}
    for r in results:
        exp = r["experiment_id"] or canonical_exp(r["title"]) or canonical_exp(r["snippet"])
        if not exp:
            continue
        meta = _load_experiment_meta(con, exp) or {}
        cls = meta.get("outcome_class") or classify_outcome(meta.get("outcome") or r["status"])
        if cls not in ("no_advance", "invalid_or_aborted", "pending_validation"):
            continue
        if exp in by_exp:
            continue
        by_exp[exp] = {
            "id": exp, "outcome_class": cls, "outcome": (meta.get("outcome") or r["title"])[:220],
            "artifact": (meta.get("artifact") or next((x["path"] for x in results if x["experiment_id"] == exp), ""))[:220],
            "next_action": (meta.get("next_action") or "")[:180],
            "snippet": r["snippet"][:220], "path": r["path"],
            "research_stage": meta.get("research_stage") or "historical_unspecified",
            "closure_scope": "candidate_or_cohort_on_tested_conditions",
            "reconsideration_note": "Not mechanism exhaustion; material difference or new evidence may justify staged exploration/development.",
        }
        if len(by_exp) >= limit:
            break
    return list(by_exp.values())


def format_closed(rows: list[dict[str, Any]], topic: str) -> str:
    if not rows:
        return f"No closed/pending experiments match {topic!r}."
    lines = [f"Closed/pending evidence matching {topic!r} (candidate/cohort closures, not automatic mechanism exhaustion):"]
    for r in rows:
        lines.append(f"- {r['id']} [{r['outcome_class']}] {r['outcome'][:190]}")
        if r["next_action"]:
            lines.append(f"  next: {r['next_action'][:160]}")
        if r.get("reconsideration_note"):
            lines.append(f"  reconsideration: {r['reconsideration_note']}")
        if r["artifact"]:
            lines.append(f"  artifact: {r['artifact']}")
    return "\n".join(lines)


def ledger_rows(con: sqlite3.Connection, *, experiment: str | None, seed: int | None,
                status: str | None) -> list[dict[str, Any]]:
    clauses, params = [], []
    if experiment:
        exp = canonical_exp(experiment)
        clauses.append("upper(experiment_id) = ?")
        params.append(exp)
    if seed is not None:
        clauses.append("seed_start <= ? AND seed_end >= ?")
        params.extend([seed, seed])
    if status:
        clauses.append("upper(status) = ?")
        params.append(status.upper())
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    rows = con.execute(
        "SELECT seed_start,seed_end,seed_count,status,experiment_id,description,path,line_no "
        "FROM seed_rows" + where + " ORDER BY seed_start, line_no", params).fetchall()
    return [dict(r) for r in rows]


def format_ledger(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "No matching seed-ledger rows."
    lines = [f"Seed ledger ({len(rows)} rows):"]
    for r in rows:
        desc = re.sub(r"\s+", " ", r["description"] or "")
        lines.append(f"- {r['seed_start']}-{r['seed_end']} (n={r['seed_count']}) [{r['status']}] "
                     f"{r['experiment_id'] or '?'} | {r['path']}:{r['line_no']} | {desc[:170]}")
    return "\n".join(lines)


def progress_status(root: Path, index_path: Path | None = None) -> dict[str, Any]:
    state_path = root / "docs" / "research" / "persistence" / "EXECUTION_STATE.json"
    state = {}
    if state_path.is_file():
        try:
            state = json.loads(read_text(state_path) or "{}")
        except Exception:
            state = {}
    jobs = [j for j in (state.get("jobs") or []) if isinstance(j, dict)]
    running = [j for j in jobs if str(j.get("status", "")).lower() == "running"]
    vault = root / "ai-vault-scrabble" / "AI_Vault" / "experiments"
    arms = []
    now = time.time()
    if vault.is_dir():
        try:
            entries = list(os.scandir(vault))
        except OSError:
            entries = []
        files = []
        for e in entries:
            if not e.is_file() or not e.name.endswith("_progress.jsonl"):
                continue
            m = re.match(r"^(M\d+[A-Za-z]?)_(.+?)_progress\.jsonl$", e.name)
            if not m:
                continue
            try:
                age = now - e.stat().st_mtime
            except OSError:
                continue
            if age > 6 * 3600:
                continue
            files.append((e.stat().st_mtime, e.path, m.group(1), m.group(2), e.name))
        for _, path, exp, arm, name in sorted(files, reverse=True)[:6]:
            expected = completed = errors = 0
            last_type = None
            try:
                with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
                    for line in f:
                        try:
                            o = json.loads(line)
                        except Exception:
                            continue
                        rt = str(o.get("record_type", ""))
                        last_type = rt or last_type
                        if rt == "panel_start":
                            expected = int(o.get("games") or expected)
                        elif rt == "game_complete":
                            completed += 1
                        elif "error" in rt.lower() or "error" in str(o.get("error", "")).lower():
                            errors += 1
                age = round(now - os.path.getmtime(path), 1)
            except OSError:
                continue
            arms.append({
                "experiment_id": exp, "arm": arm, "file": name,
                "expected_games": expected, "completed_games": completed,
                "errors": errors, "age_seconds": age,
                "complete": expected > 0 and completed >= expected,
                "last_record_type": last_type,
            })
    active_arms = [a for a in arms if not a["complete"] and a["age_seconds"] <= 3600]
    timing_sensitive = bool(running and (
        any("ex043" in str(j.get("title", "")).lower() or "panel" in str(j.get("title", "")).lower() for j in running)
        or any(a["age_seconds"] < 300 for a in active_arms)
    ))
    return {
        "ok": True,
        "state": state.get("state"), "reason": state.get("reason"),
        "running_jobs": len(running),
        "inbox_pending": state.get("inbox_pending"),
        "updated_at": state.get("updated_at"),
        "recent_arms": arms,
        "active_arms": active_arms,
        "timing_sensitive_active": timing_sensitive,
        "advisory": ("avoid CPU-heavy harness work while a timing-sensitive panel is active"
                     if timing_sensitive else "no timing-sensitive active panel detected"),
    }


def format_status(st: dict[str, Any]) -> str:
    lines = [f"state={st.get('state')} reason={st.get('reason')} app_jobs={st.get('running_jobs')} "
             f"inbox_pending={st.get('inbox_pending')} timing_sensitive={st.get('timing_sensitive_active')}"]
    for a in st.get("recent_arms") or []:
        lines.append(f"  {a['experiment_id']} {a['arm']}: {a['completed_games']}/{a['expected_games']} "
                     f"errors={a['errors']} age={a['age_seconds']}s complete={a['complete']} last={a['last_record_type']}")
    lines.append(f"advisory: {st.get('advisory')}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def add_common(ap: argparse.ArgumentParser):
    ap.add_argument("--root", default=os.environ.get("MITSAKE_ROOT", str(ROOT_DEFAULT)))
    ap.add_argument("--index", default=None, help="SQLite index path (default: docs/research/tools/index/research_index.sqlite)")


def resolve_paths(args) -> tuple[Path, Path]:
    root = Path(args.root).resolve()
    index = Path(args.index).resolve() if args.index else root / "docs" / "research" / "tools" / "index" / "research_index.sqlite"
    return root, index


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build", help="rebuild/refresh local evidence index")
    add_common(p)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("search", help="search indexed evidence")
    add_common(p)
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--kind")
    p.add_argument("--experiment")
    p.add_argument("--status")
    p.add_argument("--refresh", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("related", help="compact evidence card for one experiment (or 'closed')")
    add_common(p)
    p.add_argument("experiment")
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--json", action="store_true")
    p.add_argument("--refresh", action="store_true")

    p = sub.add_parser("closed", help="search closed/pending experiments before proposing a route")
    add_common(p)
    p.add_argument("topic")
    p.add_argument("--limit", type=int, default=6)
    p.add_argument("--json", action="store_true")
    p.add_argument("--refresh", action="store_true")

    p = sub.add_parser("ledger", help="query seed ledger rows (read-only)")
    add_common(p)
    p.add_argument("--experiment")
    p.add_argument("--seed", type=int)
    p.add_argument("--status")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("status", help="compact active-job/progress/resource advisory")
    add_common(p)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("stats", help="index counts/freshness")
    add_common(p)
    p.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    root, index = resolve_paths(args)
    try:
        if args.cmd == "build":
            meta = build_index(root, index)
            print(json.dumps(meta, indent=2, ensure_ascii=False) if args.json else
                  f"indexed docs={meta['docs']} seed_rows={meta['seed_rows']} "
                  f"seconds={meta['build_seconds']} path={meta['index_path']}")
            return 0
        if args.cmd == "status":
            st = progress_status(root)
            print(json.dumps(st, indent=2, ensure_ascii=False) if args.json else format_status(st))
            return 0
        if args.cmd == "ledger":
            ensure_db(root, index)
            con = connect(index)
            try:
                rows = ledger_rows(con, experiment=args.experiment, seed=args.seed, status=args.status)
            finally:
                con.close()
            print(json.dumps(rows, indent=2, ensure_ascii=False) if args.json else format_ledger(rows))
            return 0
        if args.cmd == "stats":
            ensure_db(root, index)
            con = connect(index)
            try:
                meta = {r["key"]: r["value"] for r in con.execute("SELECT key,value FROM meta")}
                kinds = [dict(r) for r in con.execute("SELECT kind, COUNT(*) n FROM docs GROUP BY kind ORDER BY n DESC")]
                statuses = [dict(r) for r in con.execute("SELECT status, COUNT(*) n FROM docs GROUP BY status ORDER BY n DESC LIMIT 15")]
            finally:
                con.close()
            out = {"index": str(index), "meta": meta, "kinds": kinds, "statuses": statuses,
                   "size_bytes": index.stat().st_size if index.exists() else 0}
            if args.json:
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                print(f"index {index} size={out['size_bytes']} docs={meta.get('docs')} built={meta.get('built_at')}")
                print("kinds: " + ", ".join(f"{x['kind']}={x['n']}" for x in kinds))
            return 0
        if getattr(args, "refresh", False):
            build_index(root, index)
        else:
            ensure_db(root, index)
        con = connect(index)
        try:
            if args.cmd == "search":
                rows = search_docs(con, args.query, limit=max(1, args.limit), kind=args.kind,
                                   experiment=args.experiment, status=args.status)
                print(json.dumps(rows, indent=2, ensure_ascii=False) if args.json else format_search(rows, args.query))
                return 0
            if args.cmd == "related":
                if args.experiment.lower() == "closed":
                    rows = closed_evidence(con, "closed", limit=args.limit)
                    print(json.dumps(rows, indent=2, ensure_ascii=False) if args.json else format_closed(rows, "closed"))
                    return 0
                card = related_evidence(con, args.experiment, limit=max(1, args.limit))
                if not card.get("ok"):
                    print(json.dumps(card, ensure_ascii=False), file=sys.stderr)
                    return 2
                print(json.dumps(card, indent=2, ensure_ascii=False) if args.json else format_related(card))
                return 0
            if args.cmd == "closed":
                rows = closed_evidence(con, args.topic, limit=max(1, args.limit))
                print(json.dumps(rows, indent=2, ensure_ascii=False) if args.json else format_closed(rows, args.topic))
                return 0
        finally:
            con.close()
    except Exception as exc:
        if isinstance(exc, sqlite3.Error):
            print(json.dumps({"ok": False, "error": f"index error: {exc}"}), file=sys.stderr)
            return 3
        raise
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
