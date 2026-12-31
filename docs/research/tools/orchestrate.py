#!/usr/bin/env python3
"""File-backed Astra -> DeepSeek orchestration bridge (local, stdlib only).

Astra writes durable directives; the tool optionally delivers them into the
running OpenCode developer session (rev2) through the local HTTP API. DeepSeek
acknowledges/replies through the same CLI, preserving an auditable thread. Astra
polls the thread or waits for a reply; if an orchestrator session is configured,
replies can also be delivered there. No LLM/network calls outside localhost.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[2]
RESEARCH = HERE.parent
DEFAULT_SERVICE = Path(os.environ.get("OPENCODE_SERVICE_JSON", str(Path.home() / ".local" / "state" / "opencode" / "service.json")))
LOG_REL = "docs/research/orchestration/messages.jsonl"
ROLES_REL = "docs/research/orchestration/roles.json"
VALID_STATUSES = ("ack", "completed", "blocked", "failed")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def log_path(root: Path) -> Path:
    return root / LOG_REL


def roles_path(root: Path) -> Path:
    return root / ROLES_REL


def load_roles(root: Path) -> dict[str, Any]:
    p = roles_path(root)
    if p.is_file():
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
    return {"orchestrator": {"name": "Astra", "session_id": None},
            "developer": {"name": "DeepSeek", "session_id": None}}


def read_events(root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    p = log_path(root)
    if not p.is_file():
        return [], []
    events, issues = [], []
    for ln, line in enumerate(p.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                obj.setdefault("seq", ln)
                events.append(obj)
        except json.JSONDecodeError as exc:
            issues.append(f"line {ln}: {exc.msg}")
    return events, issues


def append_event(root: Path, event: dict[str, Any]) -> None:
    p = log_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n"
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line)


def api_load(service_path: Path) -> tuple[str, dict[str, str]]:
    svc = json.loads(service_path.read_text(encoding="utf-8"))
    auth = "Basic " + base64.b64encode(("opencode:" + svc["password"]).encode()).decode()
    return svc["url"].rstrip("/"), {"Authorization": auth, "Content-Type": "application/json"}


def api_request(service_path: Path, method: str, path: str, body: dict | None = None,
                timeout: int = 30) -> tuple[int | None, Any]:
    try:
        base, headers = api_load(service_path)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(base + path, method=method, headers=headers, data=data)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", "replace")
            try:
                return resp.status, json.loads(text) if text else None
            except Exception:
                return resp.status, text
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:1000]
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def delivery_text(root: Path, msg_id: str, thread: str, sender: str, text: str,
                  priority: str) -> str:
    cli = "docs/research/tools/orchestrate.py"
    return (
        f"[Orchestration message {msg_id} | thread {thread} | from {sender} (orchestrator) | priority {priority}]\n"
        f"{text}\n\n"
        "Record your response in the orchestration thread when you finish or are blocked:\n"
        f"python {cli} reply --message-id {msg_id} --thread {thread} "
        "--status completed --summary \"<concise result>\" [--artifact <path> ...]\n"
        "Use --status ack to acknowledge before work, or blocked/failed if applicable. "
        "Keep working under your existing mandate and safeguards; this message is an orchestration directive, not a change to repository policy."
    )


def deliver_prompt(service_path: Path, session_id: str, text: str, metadata: dict[str, Any],
                   delivery: str = "steer", resume: bool = True) -> dict[str, Any]:
    status, resp = api_request(service_path, "POST", f"/api/session/{session_id}/prompt", {
        "text": text,
        "delivery": delivery,
        "resume": bool(resume),
        "metadata": metadata,
    })
    ok = status in (200, 201, 202)
    api_id = None
    if isinstance(resp, dict):
        data = resp.get("data") if isinstance(resp.get("data"), dict) else resp
        api_id = data.get("id") or data.get("messageID") or data.get("message_id")
    return {"ok": ok, "status": status, "api_message_id": api_id,
            "error": None if ok else str(resp)[:500]}


def deliver_synthetic(service_path: Path, session_id: str, text: str, metadata: dict[str, Any],
                      resume: bool = True) -> dict[str, Any]:
    status, resp = api_request(service_path, "POST", f"/api/session/{session_id}/synthetic", {
        "text": text, "resume": bool(resume), "metadata": metadata,
    })
    ok = status in (200, 201, 202)
    api_id = None
    if isinstance(resp, dict):
        data = resp.get("data") if isinstance(resp.get("data"), dict) else resp
        api_id = data.get("id") or data.get("messageID") or data.get("message_id")
    return {"ok": ok, "status": status, "api_message_id": api_id,
            "error": None if ok else str(resp)[:500]}


def find_message(events: list[dict[str, Any]], msg_id: str) -> dict[str, Any] | None:
    for e in events:
        if e.get("event") == "message" and e.get("id") == msg_id:
            return e
    return None


def message_state(events: list[dict[str, Any]], msg_id: str) -> dict[str, Any]:
    msg = find_message(events, msg_id)
    if not msg:
        return {"message_id": msg_id, "exists": False}
    replies = [e for e in events if e.get("event") == "reply" and e.get("parent_message_id") == msg_id]
    deliveries = [e for e in events if e.get("event") == "delivery" and e.get("message_id") == msg_id]
    return {"message_id": msg_id, "exists": True, "thread": msg.get("thread"), "message": msg,
            "replies": replies, "deliveries": deliveries,
            "reply_status": replies[-1].get("status") if replies else None,
            "delivered": any(d.get("ok") for d in deliveries)}


def sender_arg(root: Path, role: str, override: str | None) -> str:
    if override:
        return override
    roles = load_roles(root)
    return str((roles.get(role) or {}).get("name") or role)


def session_arg(root: Path, role: str, override: str | None, env: str) -> str | None:
    if override:
        return override
    if os.environ.get(env):
        return os.environ.get(env)
    roles = load_roles(root)
    return (roles.get(role) or {}).get("session_id")


def cmd_send(root: Path, args: argparse.Namespace) -> int:
    events, _ = read_events(root)
    if args.reply_to:
        parent = find_message(events, args.reply_to)
        if not parent:
            print(json.dumps({"ok": False, "error": f"unknown --reply-to message: {args.reply_to}"}), file=sys.stderr)
            return 2
        thread = args.thread or parent.get("thread")
    else:
        thread = args.thread or f"THREAD-{stamp()}-{secrets.token_hex(2)}"
    msg_id = args.id or f"MSG-{stamp()}-{secrets.token_hex(3)}"
    if find_message(events, msg_id):
        print(json.dumps({"ok": False, "error": f"duplicate message id: {msg_id}"}), file=sys.stderr)
        return 2
    sender = sender_arg(root, "orchestrator", args.sender)
    recipient = args.recipient or sender_arg(root, "developer", None)
    event = {
        "schema": "mitsake-orchestration-event/v1", "event": "message",
        "id": msg_id, "thread": thread, "from": sender, "to": recipient,
        "from_role": "orchestrator", "to_role": "developer", "priority": args.priority,
        "text": args.text, "reply_to": args.reply_to, "created_at": utc_now(),
        "delivery": args.delivery, "resume": not args.no_resume,
    }
    append_event(root, event)
    result: dict[str, Any] = {"ok": True, "message_id": msg_id, "thread": thread,
                              "stored": True, "log": LOG_REL, "delivery": None}
    if not args.no_deliver:
        session_id = session_arg(root, "developer", args.developer_session, "MITSAKE_DEVELOPER_SESSION")
        if not session_id:
            result["delivery"] = {"ok": False, "error": "no developer session configured"}
            append_event(root, {"schema": "mitsake-orchestration-event/v1", "event": "delivery",
                                "message_id": msg_id, "thread": thread, "target": None,
                                "ok": False, "status": None, "api_message_id": None,
                                "error": "no developer session configured", "created_at": utc_now()})
        else:
            d = deliver_prompt(args.service_json, session_id, delivery_text(root, msg_id, thread, sender, args.text, args.priority),
                               {"source": "mitsake-orchestration", "message_id": msg_id, "thread": thread},
                               delivery=args.delivery, resume=not args.no_resume)
            d.update({"target": session_id})
            append_event(root, {"schema": "mitsake-orchestration-event/v1", "event": "delivery",
                                "message_id": msg_id, "thread": thread, "created_at": utc_now(), **d})
            result["delivery"] = d
            if not d.get("ok"):
                result["ok"] = False
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else
          (f"stored {msg_id} in {thread}" + (f"; delivered={result['delivery'].get('ok')} "
           f"(api={result['delivery'].get('status')})" if result.get("delivery") else "")))
    return 0 if result["ok"] else 1


def cmd_deliver(root: Path, args: argparse.Namespace) -> int:
    events, _ = read_events(root)
    msg = find_message(events, args.message_id)
    if not msg:
        print(json.dumps({"ok": False, "error": f"unknown message: {args.message_id}"}), file=sys.stderr)
        return 2
    session_id = session_arg(root, "developer", args.developer_session, "MITSAKE_DEVELOPER_SESSION")
    if not session_id:
        print(json.dumps({"ok": False, "error": "no developer session configured"}), file=sys.stderr)
        return 2
    d = deliver_prompt(args.service_json, session_id,
                       delivery_text(root, msg["id"], msg["thread"], msg["from"], msg["text"], msg.get("priority", "normal")),
                       {"source": "mitsake-orchestration", "message_id": msg["id"], "thread": msg["thread"]},
                       delivery=args.delivery, resume=not args.no_resume)
    d.update({"target": session_id})
    append_event(root, {"schema": "mitsake-orchestration-event/v1", "event": "delivery",
                        "message_id": msg["id"], "thread": msg["thread"], "created_at": utc_now(), **d})
    print(json.dumps({"ok": d.get("ok"), "message_id": msg["id"], "delivery": d}, indent=2) if args.json else
          f"delivery {'ok' if d.get('ok') else 'failed'} for {msg['id']} (api={d.get('status')})")
    return 0 if d.get("ok") else 1


def cmd_reply(root: Path, args: argparse.Namespace) -> int:
    events, _ = read_events(root)
    parent = find_message(events, args.message_id)
    if not parent:
        print(json.dumps({"ok": False, "error": f"unknown message: {args.message_id}"}), file=sys.stderr)
        return 2
    thread = args.thread or parent.get("thread")
    reply_id = args.id or f"REP-{stamp()}-{secrets.token_hex(3)}"
    event = {
        "schema": "mitsake-orchestration-event/v1", "event": "reply",
        "id": reply_id, "thread": thread, "parent_message_id": args.message_id,
        "from": sender_arg(root, "developer", args.sender), "to": sender_arg(root, "orchestrator", None),
        "from_role": "developer", "to_role": "orchestrator", "status": args.status,
        "summary": args.summary, "artifacts": args.artifact or [], "created_at": utc_now(),
    }
    append_event(root, event)
    result: dict[str, Any] = {"ok": True, "reply_id": reply_id, "thread": thread, "notified": None}
    if not args.no_notify:
        orch_session = session_arg(root, "orchestrator", args.orchestrator_session, "MITSAKE_ORCHESTRATOR_SESSION")
        if orch_session:
            text = (f"[Orchestration reply {reply_id} | thread {thread} | from DeepSeek (developer) | status {args.status}]\n"
                    f"{args.summary}\n"
                    + ("Artifacts: " + ", ".join(args.artifact or []) + "\n" if args.artifact else "")
                    + f"Inspect thread: python docs/research/tools/orchestrate.py thread {thread}")
            d = deliver_synthetic(args.service_json, orch_session, text,
                                  {"source": "mitsake-orchestration-reply", "reply_id": reply_id,
                                   "thread": thread, "parent_message_id": args.message_id}, resume=not args.no_resume)
            d.update({"target": orch_session})
            append_event(root, {"schema": "mitsake-orchestration-event/v1", "event": "notify",
                                "reply_id": reply_id, "thread": thread, "created_at": utc_now(), **d})
            result["notified"] = d
            if not d.get("ok"):
                result["ok"] = False
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else
          f"recorded {reply_id} ({args.status}) for {args.message_id}")
    return 0 if result["ok"] else 1


def _latest_by_message(events: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    states = {}
    for e in events:
        if e.get("event") == "message" and e.get("id"):
            states[e["id"]] = {"message": e, "reply": None}
        elif e.get("event") == "reply" and e.get("parent_message_id") in states:
            states[e["parent_message_id"]]["reply"] = e
    return states


def cmd_events(root: Path, args: argparse.Namespace) -> int:
    """Incremental event retrieval using a monotonic log cursor (seq)."""
    events, issues = read_events(root)
    rows = []
    for e in events:
        if int(e.get("seq") or 0) <= args.after_seq:
            continue
        if args.thread and e.get("thread") != args.thread:
            continue
        if args.role == "orchestrator" and e.get("event") != "reply":
            continue
        if args.role == "developer" and e.get("event") != "message":
            continue
        rows.append(e)
    rows.sort(key=lambda e: int(e.get("seq") or 0))
    returned = rows[:max(1, args.limit)]
    if returned:
        next_seq = int(returned[-1].get("seq") or args.after_seq)
    else:
        next_seq = max([args.after_seq] + [int(e.get("seq") or 0) for e in events])
    exported = []
    for e in returned:
        if args.full:
            exported.append(e)
        else:
            c = dict(e)
            for key in ("summary", "text"):
                if isinstance(c.get(key), str) and len(c[key]) > args.max_chars:
                    c[key] = c[key][:max(0, args.max_chars - 1)].rstrip() + "?"
            exported.append(c)
    result = {"schema": "mitsake-orchestration-events/v1", "role": args.role,
              "after_seq": args.after_seq, "next_seq": next_seq,
              "has_more": len(rows) > len(returned), "events": exported,
              "truncated": not args.full,
              "parse_issues": issues}
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for e in returned:
            ev = e.get("event")
            if ev == "reply":
                arts = (" artifacts=" + ",".join(e.get("artifacts") or [])) if e.get("artifacts") else ""
                print(f"seq={e.get('seq')} reply [{e.get('status')}] {e.get('thread')}: {str(e.get('summary',''))[:300]}{arts}")
            elif ev == "message":
                print(f"seq={e.get('seq')} message {e.get('thread')} {e.get('from')}->{e.get('to')}: {str(e.get('text',''))[:300].replace(chr(10),' ')}")
            else:
                print(f"seq={e.get('seq')} {ev} {e.get('thread') or ''} {e.get('message_id') or e.get('reply_id') or ''} ok={e.get('ok')}")
        print(f"next_seq={next_seq} has_more={result['has_more']}")
    return 0


def cmd_pending(root: Path, args: argparse.Namespace) -> int:
    events, _ = read_events(root)
    states = _latest_by_message(events)
    rows = []
    for mid, st in states.items():
        msg, reply = st["message"], st["reply"]
        if args.thread and msg.get("thread") != args.thread:
            continue
        if args.role == "developer":
            if reply is None or reply.get("status") == "ack":
                rows.append({"message": msg, "reply": reply})
        else:
            if reply is not None:
                rows.append({"message": msg, "reply": reply})
    rows.sort(key=lambda r: r["message"].get("created_at") or "")
    if args.json:
        print(json.dumps({"schema": "mitsake-orchestration-pending/v1", "role": args.role, "items": rows},
                         indent=2, ensure_ascii=False))
    else:
        for r in rows:
            m, rep = r["message"], r["reply"]
            print(f"{m['id']} [{m.get('thread')}] from={m.get('from')} status={(rep or {}).get('status', 'pending')} "
                  f"| {str(m.get('text',''))[:160].replace(chr(10),' ')}")
        if not rows:
            print("no pending orchestration messages")
    return 0


def cmd_thread(root: Path, args: argparse.Namespace) -> int:
    events, _ = read_events(root)
    rows = [e for e in events if e.get("thread") == args.thread]
    if args.json:
        print(json.dumps({"schema": "mitsake-orchestration-thread/v1", "thread": args.thread,
                          "events": rows}, indent=2, ensure_ascii=False))
    else:
        for e in rows:
            ev = e.get("event")
            if ev == "message":
                print(f"{e.get('created_at')} MESSAGE {e.get('id')} {e.get('from')}->{e.get('to')}: {str(e.get('text',''))[:250]}")
            elif ev == "reply":
                print(f"{e.get('created_at')} REPLY {e.get('id')} [{e.get('status')}] {e.get('from')}: {str(e.get('summary',''))[:250]}")
                if e.get("artifacts"):
                    print(f"  artifacts: {', '.join(e.get('artifacts'))}")
            elif ev == "delivery":
                print(f"{e.get('created_at')} DELIVERY {e.get('message_id')} ok={e.get('ok')} api={e.get('status')} id={e.get('api_message_id')}")
            elif ev == "notify":
                print(f"{e.get('created_at')} NOTIFY {e.get('reply_id')} ok={e.get('ok')} api={e.get('status')}")
        if not rows:
            print(f"no events for thread {args.thread}")
    return 0


def cmd_wait(root: Path, args: argparse.Namespace) -> int:
    deadline = time.time() + args.timeout
    last_seen_seq = args.after_seq
    while True:
        events, _ = read_events(root)
        replies = [e for e in events if e.get("event") == "reply" and e.get("thread") == args.thread
                   and e.get("status") in VALID_STATUSES
                   and int(e.get("seq") or 0) > args.after_seq]
        if replies:
            last = replies[-1]
            last_seen_seq = int(last.get("seq") or last_seen_seq)
            print(json.dumps({"ok": True, "thread": args.thread, "next_seq": last_seen_seq, "reply": last},
                             indent=2, ensure_ascii=False) if args.json else
                  f"reply {last.get('id')} [{last.get('status')}]: {last.get('summary')}")
            return 0
        if time.time() >= deadline:
            print(json.dumps({"ok": False, "thread": args.thread, "after_seq": args.after_seq,
                              "next_seq": max([args.after_seq] + [int(e.get("seq") or 0) for e in events]),
                              "error": "timeout waiting for reply"}, indent=2) if args.json else
                  f"timeout waiting for new reply on {args.thread} after seq {args.after_seq}")
            return 1
        time.sleep(max(0.2, args.poll))


def cmd_status(root: Path, args: argparse.Namespace) -> int:
    events, issues = read_events(root)
    states = _latest_by_message(events)
    pending_dev = []
    pending_orch = []
    for mid, st in states.items():
        rep = st["reply"]
        if rep is None or rep.get("status") == "ack":
            pending_dev.append(mid)
        if rep is not None:
            pending_orch.append({"message_id": mid, "thread": st["message"].get("thread"),
                                 "reply_status": rep.get("status"), "reply_id": rep.get("id")})
    roles = load_roles(root)
    summary = {
        "schema": "mitsake-orchestration-status/v1",
        "generated_at": utc_now(),
        "roles": roles,
        "log": LOG_REL,
        "events": len(events),
        "last_seq": max([0] + [int(e.get("seq") or 0) for e in events]),
        "parse_issues": issues,
        "pending_for_developer": pending_dev,
        "replies": pending_orch[-10:],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False) if args.json else
          f"orchestration events={len(events)} pending_developer={len(pending_dev)} replies={len(pending_orch)} log={LOG_REL}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    ap.add_argument("--service-json", default=str(DEFAULT_SERVICE))
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("send", help="store an orchestration directive and deliver it to DeepSeek")
    p.add_argument("--text", required=True)
    p.add_argument("--thread", default=None)
    p.add_argument("--id", default=None)
    p.add_argument("--reply-to", default=None, help="optional parent message id for a follow-up")
    p.add_argument("--sender", default=None)
    p.add_argument("--recipient", default=None)
    p.add_argument("--developer-session", default=None)
    p.add_argument("--priority", choices=["high", "normal", "low"], default="normal")
    p.add_argument("--delivery", choices=["queue", "steer"], default="steer")
    p.add_argument("--no-resume", action="store_true")
    p.add_argument("--no-deliver", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("deliver", help="retry delivery of a stored directive")
    p.add_argument("--message-id", required=True)
    p.add_argument("--developer-session", default=None)
    p.add_argument("--delivery", choices=["queue", "steer"], default="steer")
    p.add_argument("--no-resume", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("reply", help="record a DeepSeek reply to a directive")
    p.add_argument("--message-id", required=True)
    p.add_argument("--thread", default=None)
    p.add_argument("--id", default=None)
    p.add_argument("--sender", default=None)
    p.add_argument("--status", choices=VALID_STATUSES, required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--orchestrator-session", default=None)
    p.add_argument("--no-notify", action="store_true")
    p.add_argument("--no-resume", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("events", help="incremental events after a log sequence cursor")
    p.add_argument("--after-seq", type=int, default=0)
    p.add_argument("--role", choices=["any", "orchestrator", "developer"], default="any")
    p.add_argument("--thread", default=None)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--max-chars", type=int, default=500, help="truncate summary/text unless --full")
    p.add_argument("--full", action="store_true", help="include untruncated event payloads")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("pending", help="list orchestration messages")
    p.add_argument("--role", choices=["developer", "orchestrator"], default="developer")
    p.add_argument("--thread", default=None)
    p.add_argument("--include-ack", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("thread", help="show all events for a thread")
    p.add_argument("thread")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("wait", help="wait for a reply on a thread")
    p.add_argument("--thread", required=True)
    p.add_argument("--after-seq", type=int, default=0)
    p.add_argument("--timeout", type=float, default=600)
    p.add_argument("--poll", type=float, default=2)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("status", help="compact orchestration status")
    p.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    args.service_json = Path(args.service_json)
    try:
        if args.cmd == "send": return cmd_send(root, args)
        if args.cmd == "deliver": return cmd_deliver(root, args)
        if args.cmd == "reply": return cmd_reply(root, args)
        if args.cmd == "events": return cmd_events(root, args)
        if args.cmd == "pending": return cmd_pending(root, args)
        if args.cmd == "thread": return cmd_thread(root, args)
        if args.cmd == "wait": return cmd_wait(root, args)
        if args.cmd == "status": return cmd_status(root, args)
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
