#!/usr/bin/env python3
"""Read-only local token ledger over OpenCode session rows.

Reports agent turns, input/output/reasoning, cache reads, compaction counts,
and (optionally) grouped usage by session, day, phase, node id, or turn so
harness changes can be verified against real traces. No network or writes.

Examples:
  token_ledger.py --sessions 5
  token_ledger.py --session ses_xxx --by phase --json
  token_ledger.py --session ses_xxx --by node
  token_ledger.py --session ses_xxx --by turn --last-turns 20
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[2]
DEFAULT_DB = Path(os.environ.get("OPENCODE_DB", str(Path.home() / ".local" / "share" / "opencode" / "opencode.db")))
DEFAULT_TREE = ROOT_DEFAULT / "docs/research/orchestration/experiment_tree.json"

TOKEN_FIELDS = ("input", "output", "reasoning", "cache_read", "cache_write", "attended")


def iso_ms(ms: Any) -> str | None:
    if ms is None:
        return None
    try:
        return dt.datetime.fromtimestamp(int(ms) / 1000.0, tz=dt.timezone.utc).replace(microsecond=0).isoformat()
    except Exception:
        return None


def parse_since(value: str | None) -> int | None:
    if not value:
        return None
    s = value.strip()
    try:
        if len(s) == 10:
            d = dt.datetime.fromisoformat(s)
        else:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"invalid --since value: {value!r}") from exc
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return int(d.timestamp() * 1000)


def extract_tokens(data: dict[str, Any]) -> dict[str, int]:
    t = data.get("tokens") if isinstance(data.get("tokens"), dict) else {}
    cache = t.get("cache") if isinstance(t.get("cache"), dict) else {}
    inp = int(t.get("input") or 0)
    out = int(t.get("output") or 0)
    reas = int(t.get("reasoning") or 0)
    cr = int(cache.get("read") or 0)
    cw = int(cache.get("write") or 0)
    return {"input": inp, "output": out, "reasoning": reas,
            "cache_read": cr, "cache_write": cw, "attended": inp + cr + cw}


def add_tokens(dst: dict[str, int], src: dict[str, int]) -> None:
    for k in TOKEN_FIELDS:
        dst[k] = dst.get(k, 0) + int(src.get(k, 0))


def zero_tokens() -> dict[str, int]:
    return {k: 0 for k in TOKEN_FIELDS}


def connect_ro(db_path: Path) -> sqlite3.Connection:
    if not db_path.is_file():
        raise ValueError(f"OpenCode database not found: {db_path}")
    uri = db_path.resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def table_exists(con: sqlite3.Connection, name: str) -> bool:
    row = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()
    return bool(row)


def load_node_ids(tree_path: Path) -> list[str]:
    try:
        obj = json.loads(tree_path.read_text(encoding="utf-8-sig"))
        ids = [k for k in (obj.get("nodes") or {}) if len(k) >= 2]
        return sorted(ids, key=len, reverse=True)
    except Exception:
        return []


def classify_phase_and_node(parts: list[dict[str, Any]], node_ids: list[str]) -> tuple[str, str]:
    tool_names: list[str] = []
    snippets: list[str] = []
    for part in parts:
        try:
            d = json.loads(part["data"]) if isinstance(part.get("data"), str) else (part.get("data") or {})
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        kind = d.get("type") or part.get("type")
        if kind == "tool" or d.get("name"):
            name = str(d.get("name") or "")
            tool_names.append(name.lower())
            state = d.get("state") if isinstance(d.get("state"), dict) else {}
            inp = state.get("input") if isinstance(state.get("input"), dict) else (d.get("input") if isinstance(d.get("input"), dict) else {})
            if inp:
                for key in ("command", "filePath", "path", "pattern", "query", "description"):
                    if inp.get(key):
                        snippets.append(str(inp.get(key)))
            if name:
                snippets.append(name)
        elif kind == "text" and d.get("text"):
            snippets.append(str(d.get("text"))[:400])
    text = " ".join(snippets)
    low = text.lower()
    names = set(tool_names)
    # Node attribution: tokenize once and match against known tree node IDs.
    node = "unassigned"
    if node_ids:
        node_set = set(node_ids)
        counts: collections.Counter[str] = collections.Counter()
        for tok in re.findall(r"[A-Za-z][A-Za-z0-9_-]{1,31}", text):
            if tok in node_set:
                counts[tok] += 1
                continue
            base = tok.rstrip(".,;:)")
            if base in node_set:
                counts[base] += 1
        if counts:
            node = counts.most_common(1)[0][0]
    # Phase heuristics in priority order.
    if re.search(r"start-sleep|\bsleep\b|progress\.jsonl|turns\.jsonl|_panel\.json|completion\.json", low):
        if re.search(r"start-sleep|\bsleep\b|get-content|tail|cat ", low) or re.search(r"progress\.jsonl|turns\.jsonl", low):
            phase = "polling"
        else:
            phase = "execution"
    elif re.search(r"complete_node|experiment_lifecycle\.py.*complete|orchestrate\.py reply|experiment_tree\.py update|validate-staged|git commit", low):
        phase = "completion"
    elif re.search(r"experiment_brief|prepare_node|experiment_lifecycle\.py.*(?:brief|prepare)|experiment_tree\.py (?:next|summary|frontier|tree)", low):
        phase = "brief_prepare"
    elif names & {"edit", "write", "apply_patch", "patch", "multiedit"}:
        if re.search(r"\.md\b|discovery/", low):
            phase = "documentation"
        else:
            phase = "implementation"
    elif re.search(r"run_experiment|run_queue|pytest|cargo|maturin|ex043|early_rack|run_bench|benchmark|panel|python .*scripts|python .*discovery/tools", low):
        phase = "execution"
    elif re.search(r"experiment_tree\.py|experiment_lifecycle|git |orchestrate\.py|harness_support\.py|validate|commit|status", low):
        phase = "bookkeeping"
    elif re.search(r"discovery/|\.md\b", low):
        phase = "documentation"
    else:
        phase = "other"
    return phase, node


def fetch_sessions(con: sqlite3.Connection, session_ids: list[str] | None,
                   count: int, since_ms: int | None) -> list[dict[str, Any]]:
    if not table_exists(con, "session_v2"):
        raise ValueError("database lacks session_v2 table")
    cols = "id,title,directory,cost,tokens_input,tokens_output,tokens_reasoning,tokens_cache_read,tokens_cache_write,time_created,time_updated,agent,model,idle_outcome"
    if session_ids:
        rows = []
        for sid in session_ids:
            row = con.execute(f"SELECT {cols} FROM session_v2 WHERE id=?", (sid,)).fetchone()
            if row:
                rows.append(row)
    else:
        rows = con.execute(f"SELECT {cols} FROM session_v2 ORDER BY time_updated DESC LIMIT ?", (max(1, count),)).fetchall()
    names = [c.strip() for c in cols.split(",")]
    out = []
    for row in rows:
        d = dict(zip(names, row))
        if since_ms is not None and (d.get("time_updated") or 0) < since_ms:
            continue
        out.append(d)
    return out


def collect_session(con: sqlite3.Connection, session: dict[str, Any], since_ms: int | None,
                    with_parts: bool, node_ids: list[str]) -> dict[str, Any]:
    sid = session["id"]
    totals = zero_tokens()
    comp_tokens = zero_tokens()
    turns: list[dict[str, Any]] = []
    compactions = 0
    turns_without_tokens = 0
    msg_rows = []
    if table_exists(con, "session_message"):
        msg_rows = con.execute(
            "SELECT id,type,seq,time_created,data FROM session_message WHERE session_id=? ORDER BY time_created, seq, rowid",
            (sid,),
        ).fetchall()
    parts_by_msg: dict[str, list[dict[str, Any]]] = {}
    if with_parts and table_exists(con, "session_part"):
        for mid, ptype, pdata in con.execute(
                "SELECT message_id,type,data FROM session_part WHERE session_id=? ORDER BY message_id, ordinal", (sid,)):
            parts_by_msg.setdefault(mid, []).append({"type": ptype, "data": pdata})
    phases: dict[str, dict[str, Any]] = {}
    nodes: dict[str, dict[str, Any]] = {}
    days: dict[str, dict[str, Any]] = {}
    for mid, mtype, seq, created, raw in msg_rows:
        if since_ms is not None and (created or 0) < since_ms:
            continue
        try:
            data = json.loads(raw) if isinstance(raw, str) else (raw or {})
        except Exception:
            data = {}
        if mtype == "assistant":
            tokens = extract_tokens(data)
            has = bool(isinstance(data.get("tokens"), dict))
            if not has:
                turns_without_tokens += 1
            add_tokens(totals, tokens)
            tinfo = data.get("time") if isinstance(data.get("time"), dict) else {}
            duration_ms = (tinfo.get("completed") - tinfo.get("created")) if tinfo.get("completed") and tinfo.get("created") else None
            turn = {
                "message_id": mid,
                "time": iso_ms(created),
                "time_ms": created,
                "duration_s": round(duration_ms / 1000.0, 1) if duration_ms is not None else None,
                "tokens": tokens,
                "phase": None,
                "node": None,
            }
            if with_parts:
                phase, node = classify_phase_and_node(parts_by_msg.get(mid, []), node_ids)
                turn["phase"] = phase
                turn["node"] = node
                p = phases.setdefault(phase, {"turns": 0, "tokens": zero_tokens()})
                p["turns"] += 1
                add_tokens(p["tokens"], tokens)
                n = nodes.setdefault(node, {"turns": 0, "tokens": zero_tokens()})
                n["turns"] += 1
                add_tokens(n["tokens"], tokens)
            day = dt.datetime.fromtimestamp((created or 0) / 1000.0, tz=dt.timezone.utc).strftime("%Y-%m-%d")
            dg = days.setdefault(day, {"turns": 0, "compactions": 0, "tokens": zero_tokens(), "compaction_tokens": zero_tokens()})
            dg["turns"] += 1
            add_tokens(dg["tokens"], tokens)
            turns.append(turn)
        elif mtype == "compaction":
            compactions += 1
            add_tokens(comp_tokens, extract_tokens(data))
            day = dt.datetime.fromtimestamp((created or 0) / 1000.0, tz=dt.timezone.utc).strftime("%Y-%m-%d")
            if day in days:
                days[day]["compactions"] += 1
                add_tokens(days[day]["compaction_tokens"], extract_tokens(data))
            if with_parts:
                p = phases.setdefault("compaction", {"turns": 0, "tokens": zero_tokens(), "events": 0})
                p["events"] = p.get("events", 0) + 1
                add_tokens(p["tokens"], extract_tokens(data))
    attended_vals = [t["tokens"]["attended"] for t in turns if t["tokens"]["attended"]]
    max_attended = max(attended_vals) if attended_vals else 0
    avg_attended = int(sum(attended_vals) / len(attended_vals)) if attended_vals else 0
    summary = {
        "session_id": sid,
        "title": session.get("title"),
        "model": session.get("model"),
        "agent": session.get("agent"),
        "turns": len(turns),
        "turns_without_tokens": turns_without_tokens,
        "compactions": compactions,
        "tokens": totals,
        "compaction_tokens": comp_tokens,
        "max_attended_tokens": max_attended,
        "avg_attended_tokens": avg_attended,
        "elapsed_hours": round(((session.get("time_updated") or 0) - (session.get("time_created") or 0)) / 3_600_000.0, 2)
        if session.get("time_updated") and session.get("time_created") else None,
        "session_v2": {
            "input": int(session.get("tokens_input") or 0),
            "output": int(session.get("tokens_output") or 0),
            "reasoning": int(session.get("tokens_reasoning") or 0),
            "cache_read": int(session.get("tokens_cache_read") or 0),
            "cache_write": int(session.get("tokens_cache_write") or 0),
        },
        "turns_detail": turns,
        "by_phase": phases if with_parts else None,
        "by_node": nodes if with_parts else None,
        "by_day": days,
    }
    return summary


def fmt_num(n: Any) -> str:
    try:
        n = int(n)
    except Exception:
        return str(n)
    if abs(n) >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}B"
    if abs(n) >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if abs(n) >= 1_000:
        return f"{n / 1_000:.1f}k"
    return str(n)


def _session_detail_lines(sess: dict[str, Any]) -> list[str]:
    t = sess["tokens"]
    return [
        f"{sess['session_id']} [{sess.get('title') or ''}] turns={sess['turns']} "
        f"compactions={sess['compactions']} max_attended={fmt_num(sess['max_attended_tokens'])} "
        f"elapsed={sess.get('elapsed_hours')}h",
        f"  input={fmt_num(t['input'])} output={fmt_num(t['output'])} reasoning={fmt_num(t['reasoning'])} "
        f"cache_read={fmt_num(t['cache_read'])} cache_write={fmt_num(t['cache_write'])} "
        f"avg_attended={fmt_num(sess['avg_attended_tokens'])}",
    ]


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--tree", default=str(DEFAULT_TREE))
    ap.add_argument("--session", action="append", default=[], help="session id (repeatable)")
    ap.add_argument("--sessions", type=int, default=5, help="most recent sessions when --session omitted")
    ap.add_argument("--since", default=None, help="ISO date/datetime filter (UTC)")
    ap.add_argument("--by", choices=["session", "day", "phase", "node", "turn"], default="session")
    ap.add_argument("--last-turns", type=int, default=30)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        since_ms = parse_since(args.since)
        con = connect_ro(Path(args.db))
        try:
            sessions = fetch_sessions(con, args.session or None, args.sessions, since_ms)
            if not sessions:
                raise ValueError("no matching sessions")
            need_parts = args.by in ("phase", "node", "turn")
            node_ids = load_node_ids(Path(args.tree)) if need_parts else []
            data = [collect_session(con, s, since_ms, need_parts, node_ids) for s in sessions]
        finally:
            con.close()
        result: dict[str, Any] = {
            "schema": "mitsake-token-ledger/v1",
            "db": str(Path(args.db)),
            "since": args.since,
            "by": args.by,
            "sessions": [{k: v for k, v in d.items()
                          if k not in ("turns_detail", "by_phase", "by_node", "by_day")} for d in data],
        }
        if args.by == "day":
            merged: dict[str, dict[str, Any]] = {}
            for d in data:
                for day, row in d["by_day"].items():
                    if day not in merged:
                        merged[day] = {"turns": 0, "compactions": 0, "compaction_events": 0,
                                       "tokens": zero_tokens(), "compaction_tokens": zero_tokens()}
                    merged[day]["turns"] += row["turns"]
                    merged[day]["compactions"] += row["compactions"]
                    merged[day]["compaction_events"] += row.get("compactions", 0)
                    add_tokens(merged[day]["tokens"], row["tokens"])
                    add_tokens(merged[day]["compaction_tokens"], row["compaction_tokens"])
            result["groups"] = dict(sorted(merged.items()))
        elif args.by == "phase":
            merged = {}
            for d in data:
                for phase, row in (d.get("by_phase") or {}).items():
                    g = merged.setdefault(phase, {"turns": 0, "events": 0, "tokens": zero_tokens()})
                    g["turns"] += row.get("turns", 0)
                    g["events"] += row.get("events", 0)
                    add_tokens(g["tokens"], row["tokens"])
            result["groups"] = dict(sorted(merged.items(), key=lambda kv: -kv[1]["tokens"]["attended"]))
        elif args.by == "node":
            merged = {}
            for d in data:
                for node, row in (d.get("by_node") or {}).items():
                    g = merged.setdefault(node, {"turns": 0, "tokens": zero_tokens()})
                    g["turns"] += row.get("turns", 0)
                    add_tokens(g["tokens"], row["tokens"])
            result["groups"] = dict(sorted(merged.items(), key=lambda kv: -kv[1]["tokens"]["attended"])[: max(1, args.top)])
        elif args.by == "turn":
            turns = []
            for d in data:
                for t in d.get("turns_detail", [])[-max(1, args.last_turns):]:
                    turns.append({"session_id": d["session_id"], **t})
            result["turns"] = turns[-max(1, args.last_turns):]
        if args.json:
            print(json.dumps(result, separators=(",", ":")))
            return 0
        for d in data:
            for line in _session_detail_lines(d):
                print(line)
        if args.by == "day":
            for day, g in result.get("groups", {}).items():
                print(f"  {day}: turns={g['turns']} compactions={g['compactions']} "
                      f"input={fmt_num(g['tokens']['input'])} output={fmt_num(g['tokens']['output'])} "
                      f"reasoning={fmt_num(g['tokens']['reasoning'])} cache_read={fmt_num(g['tokens']['cache_read'])}")
        elif args.by in ("phase", "node"):
            label = "phase" if args.by == "phase" else "node"
            for key, g in result.get("groups", {}).items():
                t = g["tokens"]
                print(f"  {label}={key}: turns={g.get('turns', 0)} input={fmt_num(t['input'])} "
                      f"output={fmt_num(t['output'])} reasoning={fmt_num(t['reasoning'])} "
                      f"cache_read={fmt_num(t['cache_read'])} attended={fmt_num(t['attended'])}")
        elif args.by == "turn":
            for t in result.get("turns", []):
                tok = t["tokens"]
                print(f"  {t.get('time')} node={t.get('node')} phase={t.get('phase')} dur={t.get('duration_s')}s "
                      f"in={tok['input']} out={tok['output']} reas={tok['reasoning']} cache_read={fmt_num(tok['cache_read'])}")
        return 0
    except Exception as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, separators=(",", ":")), file=sys.stderr)
        else:
            print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
