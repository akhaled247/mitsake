#!/usr/bin/env python3
"""Rolling deterministic operational summary from local supervisor telemetry.

Stdlib-only, local-only, no LLM. Reads EXECUTION_METRICS.jsonl,
EXECUTION_STATE.json, optional CONTEXT_METRICS.jsonl, EXPERIMENTS.jsonl, and
OpenCode SQLite user-message timestamps. Writes OPERATIONS_SUMMARY.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sqlite3
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEFAULT_DB = Path(r"C:\GitHub\opencode-free-setup\data\opencode\opencode.db")
STATES = [
    "ACTIVE_RESEARCH", "WAITING_FOR_COMPUTATION", "READY_TO_CONTINUE", "COMPACTING",
    "RECOVERING", "WAITING_FOR_PROVIDER", "WAITING_FOR_QUOTA_RESET",
    "PAUSED_BY_USER", "BLOCKED_REQUIRING_USER", "STOPPED",
]


def iso_ms(ms):
    if ms is None:
        return None
    return dt.datetime.fromtimestamp(ms / 1000.0, tz=dt.timezone.utc).isoformat()


def read_jsonl(path: Path):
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--state-dir", default=str(HERE))
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--write", action="store_true", help="write OPERATIONS_SUMMARY.md")
    ap.add_argument("--min-interval-seconds", type=int, default=0, help="skip write if summary younger than this")
    ap.add_argument("--out", default=str(HERE / "OPERATIONS_SUMMARY.md"))
    args = ap.parse_args()
    sd = Path(args.state_dir)
    out_path = Path(args.out)
    if args.write and args.min_interval_seconds and out_path.exists():
        if (dt.datetime.now().timestamp() - out_path.stat().st_mtime) < args.min_interval_seconds:
            return 0

    now_ms = int(dt.datetime.now(tz=dt.timezone.utc).timestamp() * 1000)
    start_ms = now_ms - args.days * 24 * 3600 * 1000
    rows = [r for r in read_jsonl(sd / "EXECUTION_METRICS.jsonl") if (r.get("timestamp_ms") or 0) >= start_ms]
    rows.sort(key=lambda r: r.get("timestamp_ms") or 0)
    state = {}
    try:
        state = json.loads((sd / "EXECUTION_STATE.json").read_text(encoding="utf-8"))
    except Exception:
        pass

    durations = {s: 0.0 for s in STATES}
    unexpected = []
    transitions = []
    prev = None
    for r in rows:
        st = r.get("state")
        ts = r.get("timestamp_ms") or 0
        if prev is not None:
            dt_s = max(0, (ts - (prev.get("timestamp_ms") or ts)) / 1000.0)
            # cap gap (e.g., machine off / task disabled) so duration is observed supervisor time
            if dt_s > 300:
                dt_s = 0.0
            if prev.get("state") in durations:
                durations[prev["state"]] += dt_s
            if prev.get("state") != st:
                transitions.append({"timestamp": r.get("timestamp"), "from": prev.get("state"), "to": st, "reason": r.get("reason"), "action": r.get("action")})
                if prev.get("state") == "ACTIVE_RESEARCH" and st in ("READY_TO_CONTINUE", "RECOVERING", "WAITING_FOR_PROVIDER", "WAITING_FOR_QUOTA_RESET", "BLOCKED_REQUIRING_USER"):
                    unexpected.append({"timestamp": r.get("timestamp"), "to": st, "reason": r.get("reason")})
        prev = r

    active_ms = [r.get("timestamp_ms") or 0 for r in rows if r.get("state") == "ACTIVE_RESEARCH"]
    observed_span_h = round(((rows[-1].get("timestamp_ms") or 0) - (rows[0].get("timestamp_ms") or 0)) / 3600000.0, 2) if len(rows) >= 2 else 0.0
    states_h = {k: round(v / 3600.0, 2) for k, v in durations.items() if v > 0}

    # recovery latency: from first recovery/wait-provider/quota tick to next ACTIVE_RESEARCH
    rec_latencies = []
    rec_start = None
    for r in rows:
        st = r.get("state")
        ts = r.get("timestamp_ms") or 0
        if st in ("RECOVERING", "WAITING_FOR_PROVIDER", "WAITING_FOR_QUOTA_RESET"):
            if rec_start is None:
                rec_start = ts
        elif st == "ACTIVE_RESEARCH" and rec_start is not None:
            rec_latencies.append(round((ts - rec_start) / 1000.0, 1))
            rec_start = None

    # goal lifecycle changes
    goal_events = []
    prev_goal = None
    for r in rows:
        g = r.get("goal") or {}
        key = (g.get("status"), g.get("rounds"), g.get("reason"))
        if g and key != prev_goal and (prev_goal is None or (g.get("status"), g.get("rounds")) != (prev_goal[0], prev_goal[1])):
            goal_events.append({"timestamp": r.get("timestamp"), "status": g.get("status"), "rounds": g.get("rounds"), "maxRounds": g.get("maxRounds"), "reason": g.get("reason")})
        prev_goal = key

    failed_actions = []
    for r in rows:
        ar = r.get("action_result") or {}
        if ar.get("ok") is False:
            failed_actions.append({"timestamp": r.get("timestamp"), "action": r.get("action"), "result": ar})

    user_msgs = None
    try:
        if Path(args.db).exists():
            con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
            user_msgs = con.execute("select count(*) from session_message where type='user' and time_created>=?", (start_ms,)).fetchone()[0]
            con.close()
    except Exception:
        user_msgs = None

    # experiments/context metrics if present
    exp_rows = read_jsonl(ROOT / "docs" / "research" / "EXPERIMENTS.jsonl")
    exp_in_window = []
    for e in exp_rows:
        d = str(e.get("date") or "")
        try:
            ts = dt.datetime.fromisoformat(d[:10]).replace(tzinfo=dt.timezone.utc).timestamp() * 1000
        except Exception:
            continue
        if ts >= start_ms:
            exp_in_window.append(e)
    accepted_exp = [e for e in exp_in_window if str(e.get("outcome", "")).lower() in ("accepted", "statistically_validated", "supported")]

    ctx_rows = read_jsonl(ROOT / "docs" / "research" / "CONTEXT_METRICS.jsonl")
    ctx_in = [r for r in ctx_rows if (r.get("timestamp_ms") or 0) >= start_ms]
    latest_ctx = ctx_in[-1] if ctx_in else (ctx_rows[-1] if ctx_rows else None)
    cache_hit = None
    if latest_ctx:
        cache_hit = ((latest_ctx.get("cache") or {}).get("session") or {}).get("hit_weighted_pct")

    latest = rows[-1] if rows else {}
    counters = state.get("counters") or {}
    allowance = latest.get("allowance") or {}
    allowance_first = (rows[0].get("allowance") or {}) if rows else {}

    lines = []
    lines.append("# Rolling operational summary")
    lines.append("")
    lines.append(f"Generated (UTC): {dt.datetime.now(tz=dt.timezone.utc).isoformat()}  ")
    lines.append(f"Window: last {args.days} days; ticks recorded: {len(rows)}; observed span: {observed_span_h} h")
    lines.append("")
    lines.append("## Current state")
    lines.append("")
    lines.append(f"- State: `{state.get('state')}` — {state.get('reason')}")
    lines.append(f"- Session: `{state.get('session_id')}`; active: {state.get('active')}; inbox pending: {state.get('inbox_pending')}; jobs: {len(state.get('jobs') or [])}")
    lines.append(f"- Goal: {json.dumps(state.get('goal'))}")
    lines.append(f"- Checkpoint: {json.dumps(state.get('checkpoint'))}")
    lines.append(f"- User control: {json.dumps(state.get('control'))}")
    lines.append("")
    lines.append("## Observed state durations (supervisor sample intervals, gaps >5m excluded)")
    lines.append("")
    if states_h:
        for k, v in sorted(states_h.items(), key=lambda kv: -kv[1]):
            lines.append(f"- {k}: {v} h")
    else:
        lines.append("- Insufficient interval history yet (one tick).")
    lines.append("")
    lines.append("## Recovery / continuation")
    lines.append("")
    lines.append(f"- Auto continuations (state counter): {counters.get('automatic_continuations', 0)}")
    lines.append(f"- Recoveries attempted/succeeded: {counters.get('recoveries', 0)} / {counters.get('recoveries_succeeded', 0)}")
    lines.append(f"- Duplicate suppressions: {counters.get('duplicate_suppressed', 0)}; circuit breaker opens: {counters.get('circuit_breaker_opens', 0)}")
    lines.append(f"- Failed recovery actions in window: {len(failed_actions)}")
    lines.append(f"- Recovery latency samples (s): {rec_latencies[:20]}" + (f"; median={round(statistics.median(rec_latencies),1)}" if rec_latencies else ""))
    lines.append(f"- Unexpected non-active transitions observed: {len(unexpected)}")
    for x in unexpected[-10:]:
        lines.append(f"  - {x['timestamp']}: -> {x['to']} ({x['reason']})")
    lines.append("")
    lines.append("## Native goal / quota / context / allowance")
    lines.append("")
    lines.append(f"- Goal lifecycle events: {len(goal_events)}")
    for e in goal_events[-10:]:
        lines.append(f"  - {e['timestamp']}: status={e['status']} rounds={e['rounds']}/{e['maxRounds']} reason={e['reason']}")
    quota_ticks = sum(1 for r in rows if r.get("state") == "WAITING_FOR_QUOTA_RESET")
    prov_ticks = sum(1 for r in rows if r.get("state") == "WAITING_FOR_PROVIDER")
    lines.append(f"- Quota-wait ticks: {quota_ticks}; provider-wait ticks: {prov_ticks}")
    if allowance:
        vals = []
        for m in ("rolling", "weekly", "monthly"):
            a = allowance.get(m) or {}
            b = (allowance_first.get(m) or {})
            vals.append(f"{m}={a.get('percent')}% (start {b.get('percent')}%, limited={a.get('limited')}, reset={iso_ms(a.get('resetsAt'))})")
        lines.append("- Allowance: " + "; ".join(vals))
    else:
        lines.append("- Allowance: unavailable in latest tick")
    lines.append(f"- Context compactions: seen {counters.get('context_resets', 0)}; latest: {json.dumps(latest.get('context'))}")
    lines.append(f"- Latest weighted session cache hit (context telemetry): {cache_hit}%")
    lines.append("")
    lines.append("## Research / human / experiment telemetry")
    lines.append("")
    lines.append(f"- Human user messages in OpenCode DB window: {user_msgs if user_msgs is not None else 'unavailable'}")
    lines.append(f"- Experiments recorded in docs/research/EXPERIMENTS.jsonl window: {len(exp_in_window)}; accepted/validated records: {len(accepted_exp)}")
    lines.append("- Validated playing-strength improvements: not automatically inferable from these records; use canonical vault closeouts/registry (none asserted here).")
    lines.append("- Duplicate experiments: supervisor suppresses duplicate prompts while jobs/inbox active; direct experiment-duplication telemetry is unavailable locally (no duplicate launch observed by supervisor).")
    lines.append("")
    lines.append("## Transitions (recent)")
    lines.append("")
    for t in transitions[-15:]:
        lines.append(f"- {t['timestamp']}: {t['from']} -> {t['to']} ({t['reason']}; action={t['action']})")
    text = "\n".join(lines) + "\n"
    if args.write:
        tmp = out_path.with_suffix(".md.tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(out_path)
        print(f"wrote {out_path}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
