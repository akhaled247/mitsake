#!/usr/bin/env python3
"""Lightweight local context + allowance dashboard for the Mitsake research loop.

Deterministic, stdlib-only, local-only. Reads the OpenCode background service
API (using the local service password from service.json) and the local OpenCode
SQLite database in read-only mode. No LLM calls, no network besides localhost.

Usage:
  python docs/research/context_dashboard.py [--session ID] [--record] [--json]
  python docs/research/context_dashboard.py --session ses_... --record

Defaults:
  session = $OPENCODE_SESSION_ID (or --session required if unset)
  project = repository root (parent of docs/research)
  records append to docs/research/CONTEXT_METRICS.jsonl and update CONTEXT_STATE.md
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = Path(__file__).resolve().parent
DEFAULT_SERVICE = Path(
    os.environ.get(
        "OPENCODE_SERVICE_JSON",
        r"C:\GitHub\opencode-free-setup\state\opencode\service.json",
    )
)
DEFAULT_DB = Path(
    os.environ.get(
        "OPENCODE_DB",
        r"C:\GitHub\opencode-free-setup\data\opencode\opencode.db",
    )
)


def iso_ms(ms):
    if ms is None:
        return None
    try:
        return dt.datetime.fromtimestamp(ms / 1000.0, tz=dt.timezone.utc).isoformat()
    except Exception:
        return None


def fmt_int(n):
    if n is None:
        return "n/a"
    return f"{int(n):,}"


def pct(a, b):
    if not b:
        return None
    return round(100.0 * a / b, 4)


def http_get(service, path, timeout=30):
    password = service.get("password", "")
    base = service.get("url", "").rstrip("/")
    auth = "Basic " + base64.b64encode(("opencode:" + password).encode()).decode()
    req = urllib.request.Request(base + path, headers={"Authorization": auth})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # report unavailability honestly
        return {"_error": f"{type(exc).__name__}: {exc}"}


def read_messages(db_path: Path):
    """Read assistant token records from the local OpenCode DB (read-only).

    Verified schema: session_message.data JSON has tokens {input, output,
    reasoning, cache:{read,write}} and time.created (ms).
    """
    rows = []
    if not db_path.exists():
        return rows
    try:
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = con.cursor()
        cur.execute(
            "SELECT session_id, data FROM session_message "
            "WHERE type='assistant' ORDER BY time_created DESC LIMIT 20000"
        )
        for sid, data in cur.fetchall():
            try:
                d = json.loads(data)
            except Exception:
                continue
            tok = d.get("tokens")
            t = (d.get("time") or {}).get("created")
            if not tok or not t:
                continue
            cache = tok.get("cache") or {}
            rows.append(
                {
                    "session_id": sid,
                    "time": t,
                    "input": int(tok.get("input") or 0),
                    "output": int(tok.get("output") or 0),
                    "reasoning": int(tok.get("reasoning") or 0),
                    "cache_read": int(cache.get("read") or 0),
                    "cache_write": int(cache.get("write") or 0),
                }
            )
        con.close()
    except Exception:
        return rows
    return rows


def aggregate(rows, now_ms, window_ms, session_id=None):
    total = {
        "messages": 0,
        "uncached_input": 0,
        "cache_read": 0,
        "cache_write": 0,
        "output": 0,
        "reasoning": 0,
    }
    since = now_ms - window_ms
    for r in rows:
        if session_id is not None and r["session_id"] != session_id:
            continue
        if r["time"] < since:
            continue
        total["messages"] += 1
        total["uncached_input"] += r["input"]
        total["cache_read"] += r["cache_read"]
        total["cache_write"] += r["cache_write"]
        total["output"] += r["output"]
        total["reasoning"] += r["reasoning"]
    denom = total["uncached_input"] + total["cache_read"] + total["cache_write"]
    total["total_input"] = denom
    total["cache_hit_weighted_pct"] = (
        round(100.0 * total["cache_read"] / denom, 4) if denom else None
    )
    return total


def read_checkpoint():
    p = RESEARCH / "SESSION_CHECKPOINT.md"
    if not p.exists():
        return {"path": str(p), "exists": False}
    text = p.read_text(encoding="utf-8", errors="replace")
    fields = {}
    patterns = {
        "objective": r"\*\*Objective:\*\*\s*(.+)",
        "active_experiment": r"\*\*Active experiment(?:\(s\))?:\*\*\s*(.+)",
        "next_action": r"\*\*(?:Immediate )?next action(?:s)?:\*\*\s*(.+)",
        "last_verified": r"\*\*Last verified:\*\*\s*(.+)",
    }
    for key, pat in patterns.items():
        m = re.search(pat, text)
        if m:
            fields[key] = m.group(1).strip()
    fields["path"] = str(p)
    fields["exists"] = True
    fields["mtime_iso"] = iso_ms(p.stat().st_mtime * 1000)
    fields["mtime_ms"] = int(p.stat().st_mtime * 1000)
    return fields


def load_metric_history(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
    return rows


def meter_projection(history, meter, now_ms):
    """Approximate projection from local allowance snapshots (never fabricated)."""
    pts = []
    for row in history:
        try:
            sec = row["allowance"]["go"][meter]
            p = float(sec["percent"])
            t = row.get("timestamp_ms")
            if t is not None:
                pts.append((int(t), p))
        except Exception:
            continue
    if len(pts) < 2:
        return None
    pts.sort()
    # use the oldest snapshot within the last 24h as a simple local rate estimate
    window_start = now_ms - 24 * 3600 * 1000
    candidates = [p for p in pts if p[0] >= window_start]
    if len(candidates) < 2:
        candidates = pts[-2:]
    t0, p0 = candidates[0]
    t1, p1 = candidates[-1]
    dt_h = (t1 - t0) / 3600000.0
    if dt_h <= 0 or p1 <= p0:
        return {"rate_pct_per_hour": 0.0, "eta_hours": None, "window_hours": round(dt_h, 3)}
    rate = (p1 - p0) / dt_h
    remaining = max(0.0, 100.0 - p1)
    return {
        "rate_pct_per_hour": round(rate, 4),
        "eta_hours": round(remaining / rate, 2) if rate > 0 else None,
        "window_hours": round(dt_h, 3),
    }


def build_snapshot(args):
    service = json.loads(Path(args.service_json).read_text(encoding="utf-8"))
    sid = args.session or os.environ.get("OPENCODE_SESSION_ID")
    if not sid:
        raise SystemExit("No session id: pass --session or set OPENCODE_SESSION_ID")
    now_ms = int(dt.datetime.now(tz=dt.timezone.utc).timestamp() * 1000)
    project = str(Path(args.project_dir).resolve())

    usage = http_get(service, f"/api/experimental/session/{sid}/context/usage")
    info = http_get(service, f"/api/session/{sid}")
    q = urllib.parse.urlencode({"location[directory]": project})
    limits = http_get(service, f"/api/experimental/usage/limits?{q}")
    active = http_get(service, "/api/session/active")

    snap = {
        "timestamp": iso_ms(now_ms),
        "timestamp_ms": now_ms,
        "session_id": sid,
        "project_directory": project,
        "available": {},
        "model": None,
        "context": {},
        "cache": {},
        "prompt_breakdown": {},
        "tokens": {"session": {}, "all_local_sessions": {}},
        "allowance": {},
        "checkpoint": read_checkpoint(),
        "compaction": {},
        "active_sessions": None,
        "recommended_action": None,
    }

    if isinstance(info, dict) and "data" in info:
        d = info["data"]
        snap["available"]["session_info"] = True
        snap["title"] = d.get("title")
        snap["model"] = d.get("model")
        snap["session_token_totals_rpc"] = d.get("tokens")
        snap["session_cost"] = d.get("cost")
    else:
        snap["available"]["session_info"] = False

    if isinstance(usage, dict) and "data" in usage:
        u = usage["data"]
        w = u.get("window", {})
        c = u.get("cache", {})
        measured = w.get("measured")
        limit = w.get("limit")
        estimated = u.get("estimatedTotal")
        util = round(100.0 * estimated / limit, 2) if limit and estimated is not None else None
        snap["context"] = {
            "measured": measured,
            "estimated_total": estimated,
            "limit": limit,
            "utilization_measured_pct": round(100.0 * measured / limit, 2) if limit and measured is not None else None,
            "utilization_estimated_pct": util,
            "compaction_trigger": w.get("compactionTrigger"),
            "reserve": w.get("reserve"),
            "headroom_to_limit": (limit - estimated) if limit and estimated is not None else None,
            "headroom_to_trigger": (w.get("compactionTrigger") - estimated) if w.get("compactionTrigger") and estimated is not None else None,
            "last_output": w.get("lastOutput"),
            "last_reasoning": w.get("lastReasoning"),
            "model": w.get("model"),
            "through_seq": u.get("throughSeq"),
            "compacted": u.get("compacted"),
            "compaction_count": u.get("compactionCount"),
        }
        last = c.get("last") or {}
        sess = c.get("session") or {}
        last_in = int(last.get("input") or 0)
        last_cr = int(last.get("cacheRead") or 0)
        last_cw = int(last.get("cacheWrite") or 0)
        sess_in = int(sess.get("input") or 0)
        sess_cr = int(sess.get("cacheRead") or 0)
        sess_cw = int(sess.get("cacheWrite") or 0)
        snap["cache"] = {
            "last": {"input": last_in, "cache_read": last_cr, "cache_write": last_cw,
                     "hit_weighted_pct": pct(last_cr, last_in + last_cr + last_cw)},
            "session": {"input": sess_in, "cache_read": sess_cr, "cache_write": sess_cw,
                        "hit_weighted_pct": pct(sess_cr, sess_in + sess_cr + sess_cw)},
            "misses": c.get("misses"),
        }
        buckets = u.get("buckets") or []
        snap["prompt_breakdown"] = {
            "system_tokens": sum(int(x.get("tokens") or 0) for x in (u.get("prompt", {}).get("system") or [])),
            "tool_def_tokens": sum(int(x.get("tokens") or 0) for x in (u.get("prompt", {}).get("tools") or [])),
            "buckets": [{"id": b.get("id"), "tokens": b.get("tokens"), "count": b.get("count")} for b in buckets],
        }
        snap["available"]["context_usage"] = True
    else:
        snap["available"]["context_usage"] = False
        if isinstance(usage, dict) and "_error" in usage:
            snap["context_error"] = usage["_error"]

    if isinstance(limits, dict) and "data" in limits:
        data = limits["data"] or {}
        go = data.get("go") or {}
        out = {}
        for m in ("rolling", "weekly", "monthly"):
            sec = go.get(m)
            if sec:
                out[m] = {
                    "percent": sec.get("percent"),
                    "limited": sec.get("limited"),
                    "resets_at": iso_ms(sec.get("resetsAt")),
                    "resets_in_hours": round(max(0, sec.get("resetsAt", 0) - now_ms) / 3600000.0, 2) if sec.get("resetsAt") else None,
                }
        snap["allowance"] = {"go": out, "budgets": data.get("budgets"), "workspace": data.get("workspace")}
        snap["available"]["allowance"] = True
    else:
        snap["available"]["allowance"] = False
        if isinstance(limits, dict) and "_error" in limits:
            snap["allowance_error"] = limits["_error"]

    rows = read_messages(Path(args.db))
    windows = {"1h": 3600000, "5h": 5 * 3600000, "24h": 24 * 3600000, "7d": 7 * 24 * 3600000}
    for label, ms in windows.items():
        snap["tokens"]["session"][label] = aggregate(rows, now_ms, ms, session_id=sid)
        snap["tokens"]["all_local_sessions"][label] = aggregate(rows, now_ms, ms, session_id=None)

    if isinstance(active, dict) and "data" in active:
        snap["active_sessions"] = active["data"]
        snap["available"]["active_sessions"] = True
    else:
        snap["available"]["active_sessions"] = False

    # Try to read compaction events if the event table is populated; otherwise report
    # the API compaction count and mark event history unavailable.
    compaction_events = None
    try:
        if Path(args.db).exists():
            con = sqlite3.connect(f"file:{Path(args.db)}?mode=ro", uri=True)
            cur = con.cursor()
            cur.execute(
                "SELECT type, created FROM event WHERE type LIKE 'session.compaction.%' ORDER BY created DESC LIMIT 10"
            )
            ev = cur.fetchall()
            con.close()
            compaction_events = [{"type": t, "created": iso_ms(c)} for t, c in ev]
    except Exception:
        compaction_events = None
    snap["compaction"] = {
        "compaction_count_api": snap["context"].get("compaction_count"),
        "events": compaction_events,
        "history_available": compaction_events is not None,
    }

    history = load_metric_history(RESEARCH / "CONTEXT_METRICS.jsonl")
    proj = {}
    if snap.get("allowance", {}).get("go"):
        for m in ("rolling", "weekly", "monthly"):
            proj[m] = meter_projection(history, m, now_ms)
    snap["allowance_projection"] = proj

    # Recommended action from utilization + allowance + cache signals.
    util = snap["context"].get("utilization_estimated_pct")
    rec = []
    if util is None:
        rec.append("Context utilization unavailable; inspect OpenCode API/DB before acting.")
    elif util >= 90:
        rec.append("Above 90%: avoid large new tasks; checkpoint and recover/compact at safe boundary.")
    elif util >= 85:
        rec.append("85-90%: prioritize durable checkpoint and context recovery; coordinate with auto-compaction.")
    elif util >= 75:
        rec.append("75-85%: refresh checkpoint; evaluate selective pruning or controlled compaction at a safe experiment boundary.")
    elif util >= 65:
        rec.append("65-75%: prepare durable checkpoint and identify removable/reference-only context.")
    elif util >= 50:
        rec.append("50-65%: watch context growth and redundant context; preserve cache-friendly structure.")
    else:
        rec.append("0-50%: normal operation; preserve cache stability and local-compute discipline.")

    go = snap.get("allowance", {}).get("go") or {}
    if go:
        limited = [m for m, v in go.items() if v.get("limited")]
        if limited:
            rec.append(f"Allowance limited ({','.join(limited)}): use authorized free fallback or wait for reset; never enable paid inference.")
        else:
            vals = [float(v.get("percent") or 0) for v in go.values()]
            if vals and max(vals) >= 80:
                rec.append("One or more Go allowance meters >=80%: reduce waste before downgrading effort; check reset timers.")
    hit = snap.get("cache", {}).get("session", {}).get("hit_weighted_pct")
    if hit is not None and hit < 80:
        rec.append(f"Session weighted cache hit is {hit}% (<80%): inspect prefix changes, model/effort switches, or compaction.")
    snap["recommended_action"] = " ".join(rec)

    # Report unavailable interfaces honestly
    snap["unavailable"] = [
        "Per-request opencode.allowance value: documented for Go responses but not exposed in inspected local DB/API/logs; only aggregate meters + resets available.",
        "Exact provider prompt-cache TTL/retention and cache routing internals: provider-managed; not exposed locally.",
        "Compaction event history: only API compactionCount when event table is empty; session.compaction.* events may not persist.",
    ]
    return snap


def render_markdown(snap):
    c = snap.get("context", {})
    model = snap.get("model") or {}
    ca = snap.get("cache", {})
    lines = []
    lines.append("# Context and allowance state")
    lines.append("")
    lines.append(f"Generated (UTC): {snap.get('timestamp')}  ")
    lines.append(f"Session: `{snap.get('session_id')}` — {snap.get('title') or 'untitled'}  ")
    lines.append(f"Model: `{model.get('providerID')}/{model.get('id')}#{model.get('variant')}`  ")
    lines.append(f"Project: `{snap.get('project_directory')}`")
    lines.append("")
    lines.append("## Context utilization")
    lines.append("")
    lines.append(f"- Measured: **{fmt_int(c.get('measured'))} / {fmt_int(c.get('limit'))}** "
                 f"({c.get('utilization_measured_pct')}%); estimated total: **{fmt_int(c.get('estimated_total'))}** "
                 f"({c.get('utilization_estimated_pct')}%).")
    lines.append(f"- Auto-compaction trigger: {fmt_int(c.get('compaction_trigger'))}; reserve: {fmt_int(c.get('reserve'))}; "
                 f"headroom to trigger: {fmt_int(c.get('headroom_to_trigger'))}; to limit: {fmt_int(c.get('headroom_to_limit'))}.")
    lines.append(f"- Compaction: compacted={c.get('compacted')}, compactionCount={c.get('compaction_count')}; "
                 f"last output={fmt_int(c.get('last_output'))}, last reasoning={fmt_int(c.get('last_reasoning'))}.")
    lines.append("")
    lines.append("## Cache (verified semantics: hit = cacheRead / (uncached input + cacheRead + cacheWrite))")
    lines.append("")
    s = ca.get("session", {}) or {}
    last = ca.get("last", {}) or {}
    lines.append(f"- Session weighted hit: **{s.get('hit_weighted_pct')}%** "
                 f"(cacheRead={fmt_int(s.get('cache_read'))}, uncached input={fmt_int(s.get('input'))}, cacheWrite={fmt_int(s.get('cache_write'))}; misses={ca.get('misses')}).")
    lines.append(f"- Last request weighted hit: {last.get('hit_weighted_pct')}% "
                 f"(input={fmt_int(last.get('input'))}, cacheRead={fmt_int(last.get('cache_read'))}, cacheWrite={fmt_int(last.get('cache_write'))}).")
    lines.append("")
    lines.append("## Token use (local SQLite assistant message records, UTC rolling windows)")
    lines.append("")
    for scope in ("session", "all_local_sessions"):
        t = snap.get("tokens", {}).get(scope, {})
        if not t:
            continue
        lines.append(f"### {scope}")
        lines.append("")
        lines.append("| Window | msgs | uncached input | cache read | cache write | weighted hit | output | reasoning |")
        lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for w in ("1h", "5h", "24h", "7d"):
            x = t.get(w, {})
            lines.append(f"| {w} | {x.get('messages', 0)} | {fmt_int(x.get('uncached_input'))} | {fmt_int(x.get('cache_read'))} | "
                         f"{fmt_int(x.get('cache_write'))} | {x.get('cache_hit_weighted_pct')}% | {fmt_int(x.get('output'))} | {fmt_int(x.get('reasoning'))} |")
        lines.append("")
    al = snap.get("allowance", {})
    lines.append("## OpenCode Go allowance meters (from /api/experimental/usage/limits)")
    lines.append("")
    if al.get("go"):
        lines.append("| Meter | reported percent | limited | resets (UTC) | resets in (h) | local snapshot rate (%/h) | approx ETA (h) |")
        lines.append("| --- | ---: | --- | --- | ---: | ---: | ---: |")
        for m in ("rolling", "weekly", "monthly"):
            x = al["go"].get(m, {})
            p = (snap.get("allowance_projection") or {}).get(m) or {}
            lines.append(f"| {m} | {x.get('percent')} | {x.get('limited')} | {x.get('resets_at')} | {x.get('resets_in_hours')} | "
                         f"{p.get('rate_pct_per_hour')} | {p.get('eta_hours')} |")
        lines.append("")
        lines.append("Docs semantics: rolling 5-hour limit = 20% of monthly allowance; weekly limit = 50% of monthly allowance, "
                     "resets Monday 00:00 UTC; monthly resets on billing cycle. Meters are reported percentages; exact rounding is provider-defined. "
                     "Rates/ETAs are local-snapshot estimates and require >=2 snapshots; absent values mean not yet measurable.")
    else:
        lines.append("- Allowance endpoint unavailable; no fabricated values.")
    lines.append("")
    lines.append("## Checkpoint / research state")
    lines.append("")
    cp = snap.get("checkpoint", {})
    if cp.get("exists"):
        lines.append(f"- Last checkpoint file mtime: {cp.get('mtime_iso')} (`{cp.get('path')}`)")
        for k in ("objective", "active_experiment", "last_verified", "next_action"):
            if cp.get(k):
                lines.append(f"- {k}: {cp.get(k)}")
    else:
        lines.append("- SESSION_CHECKPOINT.md missing — create one before compaction/reset.")
    lines.append("")
    lines.append("## Active sessions")
    lines.append("")
    lines.append(f"- {json.dumps(snap.get('active_sessions'))}")
    lines.append("")
    lines.append("## Recommended action")
    lines.append("")
    lines.append(f"**{snap.get('recommended_action')}**")
    lines.append("")
    lines.append("## Unavailable / uncertain metrics (do not fabricate)")
    lines.append("")
    for x in snap.get("unavailable", []):
        lines.append(f"- {x}")
    lines.append("")
    return "\n".join(lines)


def atomic_write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=".md")
    try:
        os.write(fd, text.encode("utf-8"))
        os.close(fd)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--session", default=None, help="OpenCode session id (default $OPENCODE_SESSION_ID)")
    ap.add_argument("--project-dir", default=str(ROOT), help="project directory for location-scoped API")
    ap.add_argument("--service-json", default=str(DEFAULT_SERVICE))
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--record", action="store_true", help="append CONTEXT_METRICS.jsonl and update CONTEXT_STATE.md")
    ap.add_argument("--json", action="store_true", help="print snapshot JSON instead of markdown")
    args = ap.parse_args()

    snap = build_snapshot(args)
    md = render_markdown(snap)

    if args.record:
        metrics_path = RESEARCH / "CONTEXT_METRICS.jsonl"
        with metrics_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(snap, ensure_ascii=False, separators=(",", ":")) + "\n")
        atomic_write(RESEARCH / "CONTEXT_STATE.md", md)
        print(f"recorded snapshot -> {metrics_path}")
        print(f"updated state -> {RESEARCH / 'CONTEXT_STATE.md'}")

    if args.json:
        print(json.dumps(snap, indent=2, ensure_ascii=False))
    else:
        print(md)


if __name__ == "__main__":
    main()
