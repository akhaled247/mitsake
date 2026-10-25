"""Ops dashboard state parser smoke tests."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "ops_dashboard"))

from state import build_state, parse_loop_line, parse_tasks  # noqa: E402


def test_parse_loop_from_todo_header():
    text = "```text\nLOOP|initiative=FOO|phase=BAR|next=M-130\n```"
    loop = parse_loop_line(text)
    assert loop is not None
    assert loop.fields["initiative"] == "FOO"
    assert loop.fields["next"] == "M-130"


def test_parse_tasks_active_loop_phase():
    todo = (ROOT.parent / "tasks" / "todo.md").read_text(encoding="utf-8")
    loop = parse_loop_line(todo)
    assert loop is not None
    assert loop.fields.get("phase") == "S-TIER-B-POMDP-CORE"
    status = loop.fields.get("status")
    assert status in ("ACTIVE", "DONE")
    next_id = loop.fields.get("next")
    assert next_id
    _, tasks = parse_tasks(todo, next_id if next_id.startswith("M-") else None)
    if status == "ACTIVE":
        next_tasks = [t for t in tasks if t.is_next]
        assert len(next_tasks) == 1
    tier_a_ids = {f"M-{n}" for n in range(145, 154)}
    assert all(t.is_done for t in tasks if t.id in tier_a_ids)


def test_build_state_links_ladder_supremacy_spec():
    state = build_state(None)
    assert state.ladder_supremacy_spec
    assert "SPEC-mitsake-ladder-supremacy.md" in state.ladder_supremacy_spec


def test_build_state_includes_blog_posts():
    state = build_state(None)
    assert state.blog_posts
    assert any(p.id == "after-ex-196" for p in state.blog_posts)
