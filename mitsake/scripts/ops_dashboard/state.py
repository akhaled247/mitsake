"""Aggregate repo state for the live ops dashboard (read-only)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import re
import subprocess
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
AI_VAULT = AI_VAULT_ROOT
# ENGINE_ROOT from repo_layout

LOOP_RE = re.compile(r"LOOP\|([^\n`]+)")
TASK_HEAD_RE = re.compile(r"^### Task (M-\d+):\s*(.+)$", re.MULTILINE)
CHECKBOX_RE = re.compile(r"^- \[( |x)\]", re.MULTILINE)
PHASE_ACTIVE_RE = re.compile(
    r"^## Phase ([^\n]+)\(ACTIVE\)\s*$", re.MULTILINE | re.IGNORECASE
)


@dataclass
class LoopFields:
    raw: str
    fields: dict[str, str]


@dataclass
class TaskRow:
    id: str
    title: str
    description: str
    acceptance_done: int
    acceptance_total: int
    scope: str | None
    is_next: bool
    is_done: bool


@dataclass
class TerminalRow:
    id: str
    cwd: str | None
    last_command: str | None
    active_command: str | None
    running: bool
    tail: list[str]


@dataclass
class NoteRow:
    path: str
    title: str
    mtime_iso: str
    kind: str


@dataclass
class BenchSummary:
    path: str
    experiment_id: str | None
    games_done: int
    games_scheduled: int
    mean_spread: float | None
    spread_ci95: list[float] | None
    git_revision: str | None
    mtime_iso: str


@dataclass
class BlogPostRow:
    id: str
    title: str
    date: str
    summary: str
    path: str


@dataclass
class DashboardState:
    generated_at: str
    loop: LoopFields | None
    agent_current: dict[str, str]
    phase_title: str | None
    tasks: list[TaskRow]
    lead_court: str | None
    git: dict[str, Any]
    terminals: list[TerminalRow]
    ops_status: dict[str, Any] | None
    latest_checkpoint: NoteRow | None
    recent_notes: list[NoteRow]
    latest_benches: list[BenchSummary]
    catalog_html: str | None
    ladder_supremacy_spec: str | None
    blog_posts: list[BlogPostRow]
    errors: list[str] = field(default_factory=list)


LADDER_SUPREMACY_SPEC = REPO_ROOT / "docs" / "spec" / "SPEC-mitsake-ladder-supremacy.md"
BLOG_MANIFEST = Path(__file__).resolve().parent / "blog" / "manifest.json"


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def parse_loop_line(text: str) -> LoopFields | None:
    m = LOOP_RE.search(text)
    if not m:
        return None
    raw = m.group(1).strip()
    fields: dict[str, str] = {}
    for part in raw.split("|"):
        if "=" in part:
            k, v = part.split("=", 1)
            fields[k.strip()] = v.strip()
    return LoopFields(raw=raw, fields=fields)


def parse_agent_current_table(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("|") and "|" in line[1:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 2 and cells[0] not in ("Field", "---", ""):
                out[cells[0]] = cells[1]
    return out


def _active_phase_slice(todo_text: str) -> str | None:
    m = PHASE_ACTIVE_RE.search(todo_text)
    if not m:
        return None
    start = m.start()
    rest = todo_text[start:]
    next_phase = re.search(r"\n## Phase ", rest[len(m.group(0)) :])
    if next_phase:
        return rest[: len(m.group(0)) + next_phase.start()]
    return rest


def parse_tasks(todo_text: str, next_id: str | None) -> tuple[str | None, list[TaskRow]]:
    phase_block = _active_phase_slice(todo_text)
    if not phase_block:
        return None, []
    phase_m = PHASE_ACTIVE_RE.search(phase_block)
    phase_title = phase_m.group(1).strip() if phase_m else None

    parts = TASK_HEAD_RE.split(phase_block)
    # split yields: [preamble, id, title, body, id, title, body, ...]
    rows: list[TaskRow] = []
    i = 1
    while i + 2 <= len(parts):
        tid, title = parts[i], parts[i + 1].strip()
        body = parts[i + 2]
        desc_m = re.search(r"\*\*Description:\*\*\s*(.+)", body)
        description = desc_m.group(1).strip() if desc_m else ""
        acc = CHECKBOX_RE.findall(body)
        acc_section = re.search(
            r"\*\*Acceptance criteria:\*\*(.*?)(?:\*\*Verification:\*\*|\*\*Dependencies:\*\*|\Z)",
            body,
            re.DOTALL,
        )
        if acc_section:
            acc = CHECKBOX_RE.findall(acc_section.group(1))
        done = sum(1 for c in acc if c == "x")
        total = len(acc)
        scope_m = re.search(r"\*\*Estimated scope:\*\*\s*(\S+)", body)
        scope = scope_m.group(1) if scope_m else None
        is_done = total > 0 and done >= total
        rows.append(
            TaskRow(
                id=tid,
                title=title,
                description=description,
                acceptance_done=done,
                acceptance_total=total,
                scope=scope,
                is_next=tid == next_id if next_id else False,
                is_done=is_done,
            )
        )
        i += 3
    return phase_title, rows


def parse_lead_court(plan_text: str) -> str | None:
    m = re.search(r"\*\*Lead court \(unchanged\):\*\*\s*(.+)", plan_text)
    if m:
        return m.group(1).strip()
    m = re.search(r"Lead court.*?\*\*(EX-\d+)\*\*", plan_text, re.IGNORECASE)
    if m:
        return m.group(0)
    return None


def git_snapshot() -> dict[str, Any]:
    out: dict[str, Any] = {"short": None, "dirty": False, "changed_count": 0}
    try:
        rev = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if rev.returncode == 0:
            out["short"] = rev.stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if status.returncode == 0:
            lines = [ln for ln in status.stdout.splitlines() if ln.strip()]
            out["changed_count"] = len(lines)
            out["dirty"] = bool(lines)
    except OSError as exc:
        out["error"] = str(exc)
    return out


def _parse_terminal_file(path: Path) -> TerminalRow:
    text = _read_text(path) or ""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    body_start = 0
    for idx, line in enumerate(lines[:15]):
        if line.startswith("---"):
            if body_start and line == "---":
                body_start = idx + 1
                break
            body_start = idx + 1
            continue
        if ":" in line and not line.startswith("..."):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    tail = lines[-40:] if len(lines) > 40 else lines
    active = meta.get("active_command") or meta.get("last_command")
    running = bool(meta.get("active_command"))
    return TerminalRow(
        id=path.stem,
        cwd=meta.get("cwd"),
        last_command=meta.get("last_command"),
        active_command=meta.get("active_command"),
        running=running,
        tail=tail,
    )


def discover_terminals(terminals_dir: Path | None) -> list[TerminalRow]:
    if not terminals_dir or not terminals_dir.is_dir():
        return []
    files = sorted(terminals_dir.glob("*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [_parse_terminal_file(p) for p in files[:8]]


def _note_kind(rel: str) -> str:
    if "session_checkpoints" in rel:
        return "checkpoint"
    if "preregistration" in rel:
        return "prereg"
    if "_scrun_results" in rel or "bench-external" in rel:
        return "results"
    if rel.startswith("experiments/M-"):
        return "memo"
    return "note"


def recent_vault_notes(limit: int = 12) -> list[NoteRow]:
    roots = [
        AI_VAULT / "session_checkpoints",
        AI_VAULT / "experiments",
    ]
    paths: list[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        paths.extend(root.rglob("*.md"))
    paths.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    rows: list[NoteRow] = []
    for p in paths[:limit]:
        rel = str(p.relative_to(AI_VAULT)).replace("\\", "/")
        title = p.stem.replace("-", " ")
        mtime = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
        rows.append(
            NoteRow(path=f"ai-vault-scrabble/AI_Vault/{rel}", title=title, mtime_iso=mtime, kind=_note_kind(rel))
        )
    return rows


def latest_checkpoint() -> NoteRow | None:
    ck = AI_VAULT / "session_checkpoints"
    if not ck.is_dir():
        return None
    files = sorted(ck.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        return None
    p = files[0]
    rel = str(p.relative_to(REPO_ROOT)).replace("\\", "/")
    mtime = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
    return NoteRow(path=rel, title=p.stem, mtime_iso=mtime, kind="checkpoint")


def latest_bench_json(limit: int = 5) -> list[BenchSummary]:
    bench = AI_VAULT / "experiments" / "bench-external"
    if not bench.is_dir():
        return []
    files = sorted(bench.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    out: list[BenchSummary] = []
    for p in files[:limit]:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        games_detail = data.get("games_detail") or []
        scheduled = data.get("scheduled_games")
        if isinstance(scheduled, (int, float)) and not isinstance(scheduled, bool):
            games_scheduled = int(scheduled)
        else:
            games = data.get("games")
            if isinstance(games, (list, dict)):
                games_scheduled = len(games)
            else:
                try:
                    games_scheduled = int(games or 0)
                except (TypeError, ValueError):
                    games_scheduled = 0
        rel = str(p.relative_to(REPO_ROOT)).replace("\\", "/")
        mtime = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
        out.append(
            BenchSummary(
                path=rel,
                experiment_id=data.get("experiment_id"),
                games_done=len(games_detail),
                games_scheduled=games_scheduled,
                mean_spread=data.get("mean_spread"),
                spread_ci95=data.get("spread_ci95"),
                git_revision=data.get("git_revision"),
                mtime_iso=mtime,
            )
        )
    return out


def load_blog_posts() -> list[BlogPostRow]:
    if not BLOG_MANIFEST.is_file():
        return []
    try:
        raw = json.loads(BLOG_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(raw, list):
        return []
    rows: list[BlogPostRow] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        path = str(item.get("path") or "").replace("\\", "/")
        if not path:
            continue
        full = (REPO_ROOT / path).resolve()
        try:
            full.relative_to(REPO_ROOT.resolve())
        except ValueError:
            continue
        if not full.is_file():
            continue
        rows.append(
            BlogPostRow(
                id=str(item.get("id") or full.stem),
                title=str(item.get("title") or full.stem),
                date=str(item.get("date") or ""),
                summary=str(item.get("summary") or ""),
                path=path,
            )
        )
    rows.sort(key=lambda r: r.date, reverse=True)
    return rows


def load_ops_status() -> dict[str, Any] | None:
    path = AI_VAULT / "ops" / "status.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def infer_experiment_from_terminals(terminals: list[TerminalRow]) -> dict[str, Any] | None:
    patterns = [
        re.compile(r"EX-(\d+)", re.I),
        re.compile(r"experiment_id[= ](\S+)", re.I),
        re.compile(r"run_(?:strength|bench)", re.I),
    ]
    for t in terminals:
        if not t.running:
            continue
        cmd = (t.active_command or t.last_command or "") + "\n".join(t.tail[-5:])
        if "pytest" in cmd.lower():
            return {"kind": "pytest", "command": t.active_command or t.last_command}
        for pat in patterns:
            if pat.search(cmd):
                return {"kind": "panel", "command": t.active_command or t.last_command}
    return None


def build_state(terminals_dir: Path | None) -> DashboardState:
    errors: list[str] = []
    generated_at = datetime.now(timezone.utc).isoformat()

    agent_path = AI_VAULT / "AGENT_CURRENT.md"
    todo_path = REPO_ROOT / "tasks" / "todo.md"
    plan_path = REPO_ROOT / "tasks" / "plan.md"

    agent_text = _read_text(agent_path)
    todo_text = _read_text(todo_path)
    plan_text = _read_text(plan_path)

    loop = parse_loop_line(agent_text or "") or parse_loop_line(todo_text or "")
    agent_table = parse_agent_current_table(agent_text or "") if agent_text else {}

    next_id = None
    if loop and "next" in loop.fields:
        next_id = loop.fields["next"]

    tasks: list[TaskRow] = []
    phase_title = None
    if todo_text:
        phase_title, tasks = parse_tasks(todo_text, next_id)
    else:
        errors.append("tasks/todo.md unreadable")

    lead = parse_lead_court(plan_text or "") if plan_text else None
    terminals = discover_terminals(terminals_dir)
    ops = load_ops_status()
    if ops is None and terminals:
        inferred = infer_experiment_from_terminals(terminals)
        if inferred:
            ops = {"inferred": inferred}

    catalog = AI_VAULT / "experiments" / "diagnostics" / "cap_hit_runs_catalog.html"
    catalog_rel = None
    if catalog.is_file():
        catalog_rel = str(catalog.relative_to(REPO_ROOT)).replace("\\", "/")

    ladder_spec_rel = None
    if LADDER_SUPREMACY_SPEC.is_file():
        ladder_spec_rel = str(LADDER_SUPREMACY_SPEC.relative_to(REPO_ROOT)).replace("\\", "/")

    return DashboardState(
        generated_at=generated_at,
        loop=loop,
        agent_current=agent_table,
        phase_title=phase_title,
        tasks=tasks,
        lead_court=lead,
        git=git_snapshot(),
        terminals=terminals,
        ops_status=ops,
        latest_checkpoint=latest_checkpoint(),
        recent_notes=recent_vault_notes(),
        latest_benches=latest_bench_json(),
        catalog_html=catalog_rel,
        ladder_supremacy_spec=ladder_spec_rel,
        blog_posts=load_blog_posts(),
        errors=errors,
    )


def state_to_json(state: DashboardState) -> dict[str, Any]:
    def ser(obj: Any) -> Any:
        if hasattr(obj, "__dataclass_fields__"):
            return {k: ser(v) for k, v in asdict(obj).items()}
        if isinstance(obj, list):
            return [ser(x) for x in obj]
        return obj

    return ser(state)
