"""Ops dashboard state parser smoke tests."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "ops_dashboard"))

from state import build_state, parse_loop_line, parse_tasks  # noqa: E402

REPO = ROOT.parent
DOCUMENTED_LOOP_RE = re.compile(
    r"\*\*LOOP:\*\*\s*`([^`]+)`\s*/\s*`([^`]+)`\s*/\s*`([^`]+)`"
)


def _documented_phase_from_agent_current() -> str:
    text = (REPO / "ai-vault-scrabble" / "AI_Vault" / "AGENT_CURRENT.md").read_text(
        encoding="utf-8"
    )
    match = DOCUMENTED_LOOP_RE.search(text)
    assert match is not None
    return match.group(2)


def test_parse_loop_from_todo_header():
    text = "```text\nLOOP|initiative=FOO|phase=BAR|next=M-130\n```"
    loop = parse_loop_line(text)
    assert loop is not None
    assert loop.fields["initiative"] == "FOO"
    assert loop.fields["next"] == "M-130"


def test_parse_tasks_active_loop_phase():
    todo = (REPO / "tasks" / "todo.md").read_text(encoding="utf-8")
    loop = parse_loop_line(todo)
    assert loop is not None
    documented_phase = _documented_phase_from_agent_current()
    assert documented_phase
    assert loop.fields.get("phase") == documented_phase
    status = loop.fields.get("status")
    assert status in ("ACTIVE", "DONE")
    next_id = loop.fields.get("next")
    assert next_id
    mark_next = next_id if next_id.startswith("M-") else None
    _, tasks = parse_tasks(todo, mark_next)
    if status == "ACTIVE" and mark_next:
        next_tasks = [t for t in tasks if t.is_next]
        assert len(next_tasks) == 1

    fixture = (
        f"LOOP|initiative=NWL23-MACONDO-ELITE|phase={documented_phase}"
        "|status=ACTIVE|next=M-1\n\n"
        "## Phase documented (ACTIVE)\n\n"
        "### Task M-1: Fixture next task\n"
        "**Description:** Parser marks LOOP next when it is an M-task.\n"
        "**Acceptance criteria:**\n"
        "- [ ] keep parse_tasks coverage\n"
    )
    fixture_loop = parse_loop_line(fixture)
    assert fixture_loop is not None
    assert fixture_loop.fields.get("phase") == documented_phase
    _, fixture_tasks = parse_tasks(fixture, "M-1")
    assert [t.id for t in fixture_tasks if t.is_next] == ["M-1"]


def test_build_state_links_ladder_supremacy_spec():
    state = build_state(None)
    assert state.ladder_supremacy_spec
    assert "SPEC-mitsake-ladder-supremacy.md" in state.ladder_supremacy_spec


def test_build_state_includes_blog_posts():
    state = build_state(None)
    assert state.blog_posts
    assert any(p.id == "after-ex-196" for p in state.blog_posts)
