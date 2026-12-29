#!/usr/bin/env python3
"""Deterministic experiment lifecycle for Mitsake.

Keeps mechanical work out of the model loop: compact node briefs, prepared run
workspaces with fresh local seed blocks and frozen hashes, background panel
execution with compact status/completion payloads, one-command verdict
completion (tree update, generated closeout/result JSON, explicit-path commit,
optional orchestration reply), and a simple batch queue.

Stdlib only; no network or LLM calls. Does not edit engine code or defaults.

Primary commands:
  experiment_lifecycle.py brief --node A123
  experiment_lifecycle.py prepare --node A123 --plan plan.json
  experiment_lifecycle.py run --node A123 --tier 1 --background
  experiment_lifecycle.py status --node A123
  experiment_lifecycle.py complete --node A123 --verdict verdict.json
  experiment_lifecycle.py queue --queue queue.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import experiment_tree as et  # noqa: E402
import harness_support as hs  # noqa: E402

ROOT_DEFAULT = HERE.parents[2]
TREE_REL = "docs/research/orchestration/experiment_tree.json"
DISCOVERY_REL = "docs/research/discovery"
RUNS_REL = "docs/research/tools/index/lifecycle"
PROTOCOL_VERSION = "mitsake-lifecycle/v1"
PLAN_SCHEMA = "mitsake-node-plan/v1"
RESULT_SCHEMA = "mitsake-node-result/v1"
QUEUE_SCHEMA = "mitsake-node-queue/v1"
NODE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
SEED_RE = re.compile(r"(?<!\d)(1\d{9})(?!\d)")
SEED_BAND_MIN = 1_600_000_000
SEED_BAND_MAX = 1_999_999_999
OFFICIAL_BAND = (20_300_000, 20_399_999)


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def today_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def atomic_write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp-{os.getpid()}")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp-{os.getpid()}")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    tmp.replace(path)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def valid_node_id(node_id: str) -> bool:
    return bool(NODE_RE.fullmatch(node_id or ""))


def tree_path(root: Path) -> Path:
    return root / TREE_REL


def load_tree(root: Path) -> dict[str, Any]:
    p = tree_path(root)
    if not p.is_file():
        raise ValueError(f"experiment tree not found: {p}")
    return et.load_tree(p)


def run_dir_for(root: Path, node_id: str) -> Path:
    return root / RUNS_REL / node_id


def rel_path(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except Exception:
        return path.as_posix()


def resolve_under_root(root: Path, value: str | Path, *, must_exist: bool = False) -> Path:
    p = Path(value)
    if not p.is_absolute():
        p = root / p
    p = p.resolve()
    try:
        p.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"path escapes repository root: {value}") from exc
    if must_exist and not p.exists():
        raise ValueError(f"path does not exist: {rel_path(root, p)}")
    return p


def truncate(text: Any, limit: int) -> str:
    s = str(text or "").strip()
    if len(s) <= limit:
        return s
    return s[: max(0, limit - 3)].rstrip() + "..."


def compact_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


# ---------------------------------------------------------------------------
# Brief
# ---------------------------------------------------------------------------

def build_brief(root: Path, node_id: str, max_artifacts: int = 12) -> dict[str, Any]:
    tree = load_tree(root)
    nodes = tree["nodes"]
    if node_id not in nodes:
        raise ValueError(f"unknown node: {node_id}")
    node = nodes[node_id]
    ancestors = []
    cur = node.get("parent")
    seen = set()
    while cur and cur in nodes and cur not in seen:
        seen.add(cur)
        p = nodes[cur]
        ancestors.append({"id": cur, "status": p.get("status"), "title": p.get("title")})
        cur = p.get("parent")
    ancestors.reverse()
    children = [nodes[c] for c in node.get("children", []) if c in nodes]
    open_children = [
        {"id": c["id"], "status": c.get("status"), "title": c.get("title")}
        for c in children if c.get("status") in ("proposed", "running")
    ][:12]
    artifacts = list(node.get("artifacts") or [])
    run_dir = run_dir_for(root, node_id)
    return {
        "schema": "mitsake-node-brief/v1",
        "generated_at": utc_now(),
        "node": {
            "id": node["id"],
            "parent": node.get("parent"),
            "kind": node.get("kind"),
            "area": node.get("area"),
            "status": node.get("status"),
            "tier": node.get("tier"),
            "title": node.get("title"),
            "hypothesis": truncate(node.get("hypothesis"), 1200),
            "gate": truncate(node.get("gate"), 1200),
            "branch_reason": truncate(node.get("branch_reason"), 500),
            "summary": truncate(node.get("summary"), 1800),
            "artifacts_total": len(artifacts),
            "artifacts_recent": artifacts[-max_artifacts:],
            "children_total": len(children),
            "children_open": open_children,
        },
        "ancestors": ancestors,
        "paths": {
            "tree": TREE_REL,
            "run_dir": rel_path(root, run_dir),
            "protocol": "docs/research/harness/EXPERIMENT_LIFECYCLE_PROTOCOL.md",
        },
        "protocol": [
            "Tier 0: feasibility/activation/parity/clock checks; no strength claim.",
            "Tier 1: bounded fresh-sample futility/promotion screen; no CI-lower>0 requirement; cannot mark success.",
            "Tier 2: full powered matched-clock Macondo panel only after Tier-1 promotion.",
            "Deterministic path: experiment_brief -> prepare_node -> run_experiment (background) -> complete_node.",
            "Do not hand-write boilerplate or poll long jobs in the model loop; inspect artifacts by path/summary only.",
        ],
        "suggested_commands": [
            f"experiment_brief.py --node {node_id}",
            f"prepare_node.py --node {node_id} --plan <plan.json>",
            f"run_experiment.py --node {node_id} --tier 1 --background",
            f"complete_node.py --node {node_id} --verdict <verdict.json>",
        ],
    }


def format_session_prompt(data: dict[str, Any]) -> str:
    n = data["node"]
    return (
        f"You are a fresh Mitsake experiment session assigned to experiment-tree node {n['id']}.\n"
        "Work only this node under AGENTS.md, CONSTRAINTS.md, and TASK.md; do not read the\n"
        "full experiment tree, large artifacts, or logs. Use the deterministic lifecycle tools:\n"
        "- Read the brief below, inspect only the relevant source files.\n"
        "- Write a compact plan JSON and run prepare_node.py --node "
        f"{n['id']} --plan plan.json --json.\n"
        "- Run stages with run_experiment.py --node "
        f"{n['id']} --tier <0|1|2|all> --background --json; do not sleep/poll.\n"
        "- Record the verdict with complete_node.py --node "
        f"{n['id']} --verdict verdict.json --json and reply on the assigned orchestrator\n"
        "  message if one was provided.\n"
        "Tier 1 promotion keeps the node running; Tier 1 cannot mark success; Tier 2 only\n"
        "marks success/final fail. Keep replies under 300 tokens; never weaken gates/seeds.\n\n"
        "--- NODE BRIEF ---\n" + format_brief(data) + "\n"
    )


def format_brief(data: dict[str, Any]) -> str:
    n = data["node"]
    lines = [
        f"Node {n['id']} [{n.get('status')}{' @ T' + str(n.get('tier')) if n.get('tier') is not None else ''}] "
        f"{n.get('title') or ''} ({n.get('area')})",
        f"Parent: {n.get('parent')} | Children: {n.get('children_total')} total, {len(n.get('children_open') or [])} open"
        + (" (" + ", ".join(c["id"] for c in n["children_open"]) + ")" if n.get("children_open") else ""),
        f"Hypothesis: {n.get('hypothesis') or '-'}",
        f"Gate: {n.get('gate') or '-'}",
    ]
    if n.get("summary"):
        lines.append(f"Prior evidence: {n.get('summary')}")
    arts = n.get("artifacts_recent") or []
    if arts:
        shown = ", ".join(arts[-5:])
        lines.append(f"Artifacts ({n.get('artifacts_total')}): {shown}")
    if data.get("ancestors"):
        lines.append("Ancestors: " + " -> ".join(a["id"] for a in data["ancestors"]))
    lines.append(f"Run dir: {data['paths']['run_dir']}")
    lines.append("Protocol: " + " ".join(data["protocol"]))
    lines.append("Next: " + data["suggested_commands"][1])
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Prepare
# ---------------------------------------------------------------------------

def normalize_stage(raw: Any, index: int, default_timeout: float) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError(f"stage {index} must be an object")
    argv = raw.get("argv", raw.get("command"))
    if isinstance(argv, str):
        if not argv.strip():
            raise ValueError(f"stage {index} has empty command")
    elif isinstance(argv, list) and argv and all(isinstance(x, (str, int, float)) for x in argv):
        argv = [str(x) for x in argv]
    else:
        raise ValueError(f"stage {index} requires non-empty argv/command")
    name = str(raw.get("name") or f"stage{index}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError(f"stage {index} has invalid name: {name!r}")
    tier = raw.get("tier")
    if tier is not None:
        if isinstance(tier, str) and not tier.isdigit():
            tier_norm = tier
        else:
            tier_norm = int(tier)
    else:
        tier_norm = None
    timeout = raw.get("timeout_seconds", default_timeout)
    try:
        timeout = float(timeout)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"stage {name} invalid timeout_seconds") from exc
    if timeout <= 0:
        raise ValueError(f"stage {name} timeout_seconds must be > 0")
    env = raw.get("env") or {}
    if not isinstance(env, dict):
        raise ValueError(f"stage {name} env must be an object")
    return {
        "name": name,
        "tier": tier_norm,
        "argv": argv,
        "cwd": str(raw.get("cwd") or "."),
        "env": {str(k): str(v) for k, v in env.items()},
        "timeout_seconds": timeout,
        "allow_fail": bool(raw.get("allow_fail", False)),
        "verdict_file": raw.get("verdict_file"),
    }


def normalize_plan(obj: dict[str, Any], expected_node: str | None = None) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise ValueError("plan must be a JSON object")
    node = str(obj.get("node") or "").strip()
    if not node or not valid_node_id(node):
        raise ValueError("plan requires a valid node id")
    if expected_node and node != expected_node:
        raise ValueError(f"plan node {node!r} does not match --node {expected_node!r}")
    raw_stages = obj.get("stages", obj.get("steps"))
    if raw_stages is None:
        tiers = obj.get("tiers")
        raw_stages = []
        if isinstance(tiers, dict):
            for key in sorted(tiers, key=lambda x: str(x)):
                item = tiers[key]
                if isinstance(item, dict):
                    it = dict(item)
                    it.setdefault("tier", int(key) if str(key).isdigit() else key)
                    raw_stages.append(it)
                else:
                    raw_stages.append({"tier": key, "argv": item})
    if not isinstance(raw_stages, list) or not raw_stages:
        raise ValueError("plan requires a non-empty stages list (or tiers object)")
    default_timeout = float(obj.get("timeout_seconds", 3600))
    stages = [normalize_stage(s, i, default_timeout) for i, s in enumerate(raw_stages)]
    names = [s["name"] for s in stages]
    if len(names) != len(set(names)):
        raise ValueError("stage names must be unique")
    files = obj.get("files") or []
    if not isinstance(files, list) or not all(isinstance(x, str) for x in files):
        raise ValueError("plan files must be a list of paths")
    seed_cfg = obj.get("seeds") if isinstance(obj.get("seeds"), dict) else {}
    seed_count = seed_cfg.get("count", obj.get("seed_count"))
    seed_base = seed_cfg.get("base", obj.get("seed_base"))
    if seed_count is not None:
        try:
            seed_count = int(seed_count)
        except (TypeError, ValueError) as exc:
            raise ValueError("seed count must be an integer") from exc
        if seed_count < 0:
            raise ValueError("seed count must be >= 0")
    if seed_base is not None:
        try:
            seed_base = int(seed_base)
        except (TypeError, ValueError) as exc:
            raise ValueError("seed base must be an integer") from exc
    normalized = dict(obj)
    normalized.update({
        "schema": obj.get("schema") or PLAN_SCHEMA,
        "node": node,
        "stages": stages,
        "files": files,
        "seed_count": seed_count,
        "seed_base": seed_base,
        "timeout_seconds": default_timeout,
    })
    normalized.pop("steps", None)
    return normalized


def collect_used_seed_ranges(root: Path) -> list[tuple[int, int]]:
    intervals: list[tuple[int, int]] = []
    ledger = root / hs.SEED_LEDGER_REL
    if ledger.is_file():
        try:
            ints, _ = hs.ledger_intervals(root)
            intervals.extend(ints)
        except Exception:
            pass
    scan_roots = [root / DISCOVERY_REL]
    tree = tree_path(root)
    if tree.is_file():
        scan_roots.append(tree)
    for target in scan_roots:
        files = [target] if target.is_file() else sorted(target.rglob("*")) if target.is_dir() else []
        for p in files:
            if not p.is_file() or p.suffix.lower() not in (".md", ".json", ".jsonl", ".txt", ".py"):
                continue
            try:
                if p.stat().st_size > 3_000_000:
                    continue
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            nums = [int(m.group(1)) for m in SEED_RE.finditer(text)]
            for n in nums:
                intervals.append((n, n))
    intervals.sort()
    merged: list[tuple[int, int]] = []
    for a, b in intervals:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged


def _overlaps(intervals: list[tuple[int, int]], start: int, end: int) -> list[tuple[int, int]]:
    return [(a, b) for a, b in intervals if not (end < a or start > b)]


def allocate_seed_range(root: Path, node: str, count: int,
                        requested_base: int | None = None) -> dict[str, Any]:
    if count <= 0:
        return {"count": 0, "base": None, "end": None, "status": "not_allocated"}
    if count > 100_000:
        raise ValueError("seed count exceeds 100000")
    if requested_base is not None:
        start = int(requested_base)
        if start <= 0:
            raise ValueError("seed base must be positive")
        end = start + count - 1
        intervals = collect_used_seed_ranges(root)
        hits = _overlaps(intervals, start, end)
        if hits:
            raise ValueError(f"requested seed range {start}-{end} overlaps existing seeds: {hits[:5]}")
        return {"count": count, "base": start, "end": end, "status": "requested_fresh"}
    digest = hashlib.sha256(f"{node}|{count}|{today_utc()}".encode("utf-8")).hexdigest()
    span = SEED_BAND_MAX - SEED_BAND_MIN + 1 - count
    start = SEED_BAND_MIN + (int(digest[:12], 16) % max(1, span))
    intervals = collect_used_seed_ranges(root)
    for _ in range(200):
        end = start + count - 1
        if end > SEED_BAND_MAX:
            start = SEED_BAND_MIN
            continue
        if not (OFFICIAL_BAND[0] <= end and start <= OFFICIAL_BAND[1]):
            hits = _overlaps(intervals, start, end)
            if not hits:
                return {"count": count, "base": start, "end": end,
                        "status": "allocated_fresh_local", "note": "nonofficial local block; collision-scanned"}
        start = max(start + count + 1000, max([b for _, b in _overlaps(intervals, start, end)] or [start]) + 1)
        if start + count - 1 > SEED_BAND_MAX:
            start = SEED_BAND_MIN
    raise ValueError("unable to allocate a collision-free local seed block")


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(131072), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_info(root: Path) -> dict[str, Any]:
    info: dict[str, Any] = {}
    try:
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=10)
        branch = subprocess.run(["git", "-C", str(root), "rev-parse", "--abbrev-ref", "HEAD"],
                                capture_output=True, text=True, timeout=10)
        status = subprocess.run(["git", "-C", str(root), "status", "--porcelain"],
                                capture_output=True, text=True, timeout=15)
        info["head"] = head.stdout.strip() if head.returncode == 0 else None
        info["branch"] = branch.stdout.strip() if branch.returncode == 0 else None
        if status.returncode == 0:
            lines = [ln for ln in status.stdout.splitlines() if ln.strip()]
            info["dirty_count"] = len(lines)
    except Exception:
        pass
    return info


def render_prereg_skeleton(plan: dict[str, Any], manifest: dict[str, Any]) -> str:
    node = manifest["node"]
    lines = [
        f"# {node['id']} {node.get('title') or ''}: preregistration (prepared)",
        "",
        f"**Generated:** {manifest.get('created_at')} | **Protocol:** {PROTOCOL_VERSION}",
        f"**Tree node:** {node['id']} ({node.get('area')}, status {node.get('status')}); "
        f"hypothesis: {node.get('hypothesis') or '-'}",
        f"**Gate:** {node.get('gate') or '-'}",
        f"**Plan SHA-256:** `{manifest['plan_sha256']}` | frozen plan: `{manifest['run_dir']}/plan.json`",
    ]
    if manifest.get("seeds"):
        s = manifest["seeds"]
        lines.append(
            f"**Fresh local seeds (non-official):** `{s['base']}-{s['end']}` "
            f"({s['count']} seeds; {s.get('status')}; collision-scanned against discovery artifacts and seed ledger)."
        )
    else:
        lines.append("**Seeds:** none allocated by prepare.")
    if plan.get("candidate") or plan.get("control"):
        lines += ["", "## Candidate / control", f"- Candidate: {plan.get('candidate') or '-'}",
                  f"- Control: {plan.get('control') or '-'}"]
    lines += ["", "## Stages / tiers"]
    for stage in plan["stages"]:
        argv = stage["argv"] if isinstance(stage["argv"], str) else " ".join(stage["argv"])
        lines.append(f"- `{stage['name']}` (tier {stage.get('tier')}): `{argv}` (timeout {stage['timeout_seconds']:.0f}s)")
    if plan.get("gates"):
        lines += ["", "## Gates (from plan)"] + [f"- {g}" for g in (
            plan["gates"] if isinstance(plan["gates"], list) else [plan["gates"]])]
    else:
        lines += ["", "## Gates", "- Fill predeclared gates/decision rule BEFORE running; do not edit after outcomes."]
    hashes = manifest.get("file_hashes") or {}
    if hashes:
        lines += ["", "## Frozen file hashes"]
        lines += [f"- `{p}`: `{h}`" for p, h in hashes.items()]
    if manifest.get("git"):
        git = manifest["git"]
        lines += ["", f"**Git at prepare:** branch `{git.get('branch')}`, head `{git.get('head')}`, dirty files {git.get('dirty_count')}"]
    lines += ["", "_Generated skeleton; complete scientific details before running. One result JSON is the source of truth; closeout is rendered from it._", ""]
    return "\n".join(lines)


def prepare_node(root: Path, node_id: str, plan_path: Path, *,
                 seed_count: int | None = None, seed_base: int | None = None,
                 prereg_out: Path | None = None, force: bool = False,
                 claim: bool = False) -> dict[str, Any]:
    if not valid_node_id(node_id):
        raise ValueError(f"invalid node id: {node_id!r}")
    tree = load_tree(root)
    nodes = tree["nodes"]
    if node_id not in nodes:
        raise ValueError(f"unknown node: {node_id}")
    node = nodes[node_id]
    if node.get("status") not in ("proposed", "running"):
        raise ValueError(f"node {node_id} is {node.get('status')!r}; prepare requires proposed/running")
    raw_plan = load_json(plan_path)
    plan = normalize_plan(raw_plan, expected_node=node_id)
    count = seed_count if seed_count is not None else plan.get("seed_count")
    if count is None:
        count = 1000
    base = seed_base if seed_base is not None else plan.get("seed_base")
    if count < 0:
        raise ValueError("seed count must be >= 0")
    run_dir = run_dir_for(root, node_id)
    if run_dir.exists() and not force:
        raise ValueError(f"run directory already exists for {node_id}: {rel_path(root, run_dir)} (use --force)")
    if run_dir.exists() and force:
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    plan_out = run_dir / "plan.json"
    atomic_write_json(plan_out, plan)
    seeds = allocate_seed_range(root, node_id, count, base) if count > 0 else None
    file_hashes: dict[str, str] = {}
    for rel in plan.get("files", []):
        p = resolve_under_root(root, rel, must_exist=True)
        if p.is_file():
            file_hashes[rel_path(root, p)] = _file_sha256(p)
    git = _git_info(root)
    plan_sha = _file_sha256(plan_out)
    manifest = {
        "schema": "mitsake-node-manifest/v1",
        "protocol_version": PROTOCOL_VERSION,
        "created_at": utc_now(),
        "root": str(root.resolve()),
        "node": {k: node.get(k) for k in ("id", "title", "area", "status", "tier",
                                           "hypothesis", "gate", "branch_reason")},
        "plan_sha256": plan_sha,
        "plan_path": rel_path(root, plan_out),
        "run_dir": rel_path(root, run_dir),
        "seeds": seeds,
        "file_hashes": file_hashes,
        "git": git,
    }
    prereg_dest = prereg_out.resolve() if prereg_out else run_dir / "prereg.md"
    try:
        prereg_dest.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError("prereg output path must be inside the repository") from exc
    if prereg_dest.exists() and not force and prereg_dest != (run_dir / "prereg.md"):
        raise ValueError(f"prereg output exists: {rel_path(root, prereg_dest)} (use --force)")
    manifest["prereg_path"] = rel_path(root, prereg_dest)
    prereg_text = render_prereg_skeleton(plan, manifest)
    atomic_write_text(prereg_dest, prereg_text)
    atomic_write_json(run_dir / "manifest.json", manifest)
    claimed = False
    if claim and node.get("status") == "proposed":
        tree = et.load_tree(tree_path(root))
        et.update_node(tree, node_id, status="running")
        et.save_tree(tree_path(root), tree)
        claimed = True
    manifest["prereg_text"] = prereg_text  # not persisted; used only in memory
    return {
        "ok": True,
        "node": node_id,
        "run_dir": rel_path(root, run_dir),
        "plan": rel_path(root, plan_out),
        "prereg": rel_path(root, prereg_dest),
        "plan_sha256": plan_sha,
        "seeds": seeds,
        "stages": [{"name": s["name"], "tier": s["tier"], "timeout_seconds": s["timeout_seconds"]} for s in plan["stages"]],
        "claimed": claimed,
        "next": f"run_experiment.py --node {node_id} --background",
        "generated_at": utc_now(),
    }


# ---------------------------------------------------------------------------
# Run / status / wait
# ---------------------------------------------------------------------------

def terminal_status(status: str | None) -> bool:
    return status in ("completed", "failed", "timeout", "interrupted")


def load_run_manifest(root: Path, node_id: str) -> dict[str, Any]:
    run_dir = run_dir_for(root, node_id)
    mp = run_dir / "manifest.json"
    if not mp.is_file():
        raise ValueError(f"node {node_id} is not prepared; run prepare_node.py first")
    manifest = load_json(mp)
    manifest["plan"] = load_json(run_dir / "plan.json")
    return manifest


def select_stages(plan: dict[str, Any], tier: str | None, stage_names: list[str] | None,
                  resume_state: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    stages = plan["stages"]
    if stage_names:
        wanted = set(stage_names)
        selected = [s for s in stages if s["name"] in wanted]
        missing = wanted - {s["name"] for s in selected}
        if missing:
            raise ValueError(f"unknown stage(s): {sorted(missing)}")
    elif tier is not None and str(tier).lower() not in ("all", "*"):
        tier_norm = str(tier).lower().replace("tier", "").strip()
        selected = [s for s in stages if str(s.get("tier")).lower() == tier_norm]
        if not selected:
            raise ValueError(f"no stages for tier {tier!r}; available tiers: "
                             f"{sorted({str(s.get('tier')) for s in stages})}")
    else:
        selected = list(stages)
    if resume_state:
        done = {s.get("name") for s in resume_state.get("stages", []) if s.get("status") == "completed"}
        selected = [s for s in selected if s["name"] not in done]
    return selected


def format_command(stage: dict[str, Any], manifest: dict[str, Any], run_id: str) -> Any:
    seeds = manifest.get("seeds") or {}
    mapping = {
        "root": manifest["root"],
        "node": manifest["node"]["id"],
        "run_dir": str(Path(manifest["root"]) / manifest["run_dir"]),
        "run_id": run_id,
        "seed_base": seeds.get("base", ""),
        "seed_end": seeds.get("end", ""),
        "seed_count": seeds.get("count", 0),
        "tier": "" if stage.get("tier") is None else stage.get("tier"),
    }
    argv = stage["argv"]

    def subst(value: Any) -> str:
        out = str(value)
        for key, val in mapping.items():
            out = out.replace("{" + key + "}", str(val))
        return out

    return subst(argv) if isinstance(argv, str) else [subst(x) for x in argv]


def _kill_process(proc: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            proc.terminate()
        else:
            proc.terminate()
    except Exception:
        pass
    try:
        proc.wait(timeout=3)
        return
    except Exception:
        pass
    try:
        proc.kill()
    except Exception:
        pass
    try:
        proc.wait(timeout=3)
    except Exception:
        pass


def run_worker(root: Path, node_id: str, run_id: str, stage_names: list[str],
               state_path: Path, request: dict[str, Any]) -> dict[str, Any]:
    manifest = load_run_manifest(root, node_id)
    plan = manifest["plan"]
    selected = select_stages(plan, request.get("tier"), stage_names or None, request.get("resume_state"))
    run_dir = Path(manifest["root"]) / manifest["run_dir"]
    state: dict[str, Any] = {
        "schema": "mitsake-node-run-state/v1",
        "protocol_version": PROTOCOL_VERSION,
        "node": node_id,
        "run_id": run_id,
        "status": "running",
        "pid": os.getpid(),
        "started_at": utc_now(),
        "finished_at": None,
        "root": str(root.resolve()),
        "run_dir": manifest["run_dir"],
        "planned_stages": [s["name"] for s in selected],
        "current_stage": None,
        "stages": [],
        "skipped_completed": request.get("skipped_completed") or [],
        "elapsed_seconds": None,
    }
    atomic_write_json(state_path, state)
    t0 = time.perf_counter()
    overall = "completed"
    for idx, stage in enumerate(selected):
        name = stage["name"]
        log_path = run_dir / f"{run_id}_{idx}_{name}.log"
        state["current_stage"] = name
        atomic_write_json(state_path, state)
        command = format_command(stage, manifest, run_id)
        cwd = Path(stage.get("cwd") or ".")
        if not cwd.is_absolute():
            cwd = root / cwd
        env = os.environ.copy()
        for k, v in (stage.get("env") or {}).items():
            try:
                env[k] = str(v).format(node=node_id, root=str(root), run_dir=str(run_dir))
            except Exception:
                env[k] = str(v)
        started = utc_now()
        t_stage = time.perf_counter()
        timed_out = False
        exit_code = None
        error = None
        try:
            cwd.mkdir(parents=True, exist_ok=True)
            with log_path.open("wb") as logf:
                proc = subprocess.Popen(
                    command, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL,
                    stdout=logf, stderr=subprocess.STDOUT,
                    shell=isinstance(command, str),
                )
                try:
                    exit_code = proc.wait(timeout=stage["timeout_seconds"])
                except subprocess.TimeoutExpired:
                    timed_out = True
                    _kill_process(proc)
                    exit_code = None
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        elapsed = round(time.perf_counter() - t_stage, 3)
        if timed_out:
            st_status = "timeout"
        elif error:
            st_status = "error"
        elif exit_code == 0:
            st_status = "completed"
        elif stage.get("allow_fail"):
            st_status = "failed_allowed"
        else:
            st_status = "failed"
        entry = {
            "name": name,
            "tier": stage.get("tier"),
            "status": st_status,
            "exit_code": exit_code,
            "elapsed_seconds": elapsed,
            "log": rel_path(root, log_path),
            "started_at": started,
            "ended_at": utc_now(),
        }
        if error:
            entry["error"] = truncate(error, 300)
        state["stages"].append(entry)
        if st_status not in ("completed", "failed_allowed"):
            overall = "timeout" if timed_out else "failed"
            state["current_stage"] = None
            break
    state["status"] = overall
    state["current_stage"] = None
    state["finished_at"] = utc_now()
    state["elapsed_seconds"] = round(time.perf_counter() - t0, 3)
    atomic_write_json(state_path, state)
    completion = {
        "schema": "mitsake-run-completion/v1",
        "node": node_id,
        "run_id": run_id,
        "status": overall,
        "finished_at": state["finished_at"],
        "elapsed_seconds": state["elapsed_seconds"],
        "stages": [
            {k: s.get(k) for k in ("name", "tier", "status", "exit_code", "elapsed_seconds", "log")}
            for s in state["stages"]
        ],
    }
    atomic_write_json(run_dir / "completion.json", completion)
    return state


def _worker_main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="experiment_lifecycle.py _worker")
    ap.add_argument("--root", required=True)
    ap.add_argument("--node", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--state", required=True)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    state_path = Path(args.state)
    run_dir = state_path.parent
    try:
        request = load_json(run_dir / f"request_{args.run_id}.json")
        state = run_worker(root, args.node, args.run_id, request.get("stages") or [],
                           state_path, request)
        return 0 if state.get("status") == "completed" else 1
    except Exception as exc:
        state = {
            "schema": "mitsake-node-run-state/v1", "node": args.node, "run_id": args.run_id,
            "status": "failed", "error": f"{type(exc).__name__}: {exc}",
            "finished_at": utc_now(), "stages": [],
        }
        try:
            atomic_write_json(state_path, state)
        except Exception:
            pass
        return 1


def cmd_run(root: Path, args: argparse.Namespace) -> int:
    node_id = args.node
    manifest = load_run_manifest(root, node_id)
    plan = manifest["plan"]
    run_dir = Path(manifest["root"]) / manifest["run_dir"]
    prev_state = None
    if args.resume:
        sp = run_dir / "state.json"
        if sp.is_file():
            try:
                prev_state = load_json(sp)
            except Exception:
                prev_state = None
    selected = select_stages(plan, args.tier, args.stage, prev_state if args.resume else None)
    skipped = []
    if prev_state and args.resume:
        done = {s.get("name") for s in prev_state.get("stages", []) if s.get("status") == "completed"}
        skipped = [s["name"] for s in plan["stages"] if s["name"] in done]
    if not selected:
        out = {"ok": True, "node": node_id, "status": "completed", "skipped_completed": skipped,
               "message": "all selected stages already completed"}
        print(json.dumps(out, separators=(",", ":")) if args.json else out["message"])
        return 0
    run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
    state_path = run_dir / "state.json"
    request = {"node": node_id, "run_id": run_id, "tier": args.tier,
               "stages": [s["name"] for s in selected], "resume_state": prev_state,
               "skipped_completed": skipped}
    request_path = run_dir / f"request_{run_id}.json"
    atomic_write_json(request_path, request)
    summary = {
        "schema": "mitsake-run-launch/v1",
        "ok": True,
        "node": node_id,
        "run_id": run_id,
        "status": "running",
        "mode": "background" if args.background else "foreground",
        "run_dir": manifest["run_dir"],
        "state": rel_path(root, state_path),
        "request": rel_path(root, request_path),
        "stages": [s["name"] for s in selected],
        "skipped_completed": skipped,
    }
    if args.background:
        atomic_write_json(state_path, {
            "schema": "mitsake-node-run-state/v1",
            "protocol_version": PROTOCOL_VERSION,
            "node": node_id,
            "run_id": run_id,
            "status": "starting",
            "started_at": utc_now(),
            "finished_at": None,
            "root": str(root.resolve()),
            "run_dir": manifest["run_dir"],
            "planned_stages": [s["name"] for s in selected],
            "current_stage": None,
            "stages": [],
            "skipped_completed": skipped,
            "elapsed_seconds": None,
        })
        worker_log = run_dir / f"{run_id}_worker.log"
        cmd = [sys.executable, str(Path(__file__).resolve()), "_worker", "--root", str(root),
               "--node", node_id, "--run-id", run_id, "--state", str(state_path)]
        kwargs: dict[str, Any] = {"cwd": str(root), "stdin": subprocess.DEVNULL}
        if os.name == "nt":
            DETACHED_PROCESS = 0x00000008
            CREATE_NEW_PROCESS_GROUP = 0x00000200
            kwargs["creationflags"] = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        with worker_log.open("wb") as wf:
            proc = subprocess.Popen(cmd, stdout=wf, stderr=subprocess.STDOUT, **kwargs)
        summary["worker_pid"] = proc.pid
        summary["worker_log"] = rel_path(root, worker_log)
        summary["completion"] = rel_path(root, run_dir / "completion.json")
        print(json.dumps(summary, separators=(",", ":")) if args.json else
              f"started {node_id} {run_id} in background (pid {proc.pid}); check status with: status --node {node_id}")
        return 0
    # Foreground: initialize state and execute directly.
    try:
        state = run_worker(root, node_id, run_id, request["stages"], state_path, request)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"},
                         separators=(",", ":")), file=sys.stderr)
        return 1
    summary["status"] = state.get("status")
    summary["elapsed_seconds"] = state.get("elapsed_seconds")
    summary["completion"] = rel_path(root, run_dir / "completion.json")
    summary["stages_run"] = [
        {k: s.get(k) for k in ("name", "status", "exit_code", "elapsed_seconds", "log")}
        for s in state.get("stages", [])
    ]
    print(json.dumps(summary, separators=(",", ":")) if args.json else
          f"{node_id} {run_id}: {summary['status']} in {summary['elapsed_seconds']}s; "
          f"completion={summary['completion']}")
    return 0 if summary["status"] == "completed" else 1


def run_status(root: Path, node_id: str) -> dict[str, Any]:
    run_dir = run_dir_for(root, node_id)
    sp = run_dir / "state.json"
    if not sp.is_file():
        return {"schema": "mitsake-node-run-status/v1", "node": node_id, "status": "not_prepared",
                "run_dir": rel_path(root, run_dir)}
    state = load_json(sp)
    out = {
        "schema": "mitsake-node-run-status/v1",
        "node": node_id,
        "status": state.get("status"),
        "run_id": state.get("run_id"),
        "pid": state.get("pid"),
        "current_stage": state.get("current_stage"),
        "elapsed_seconds": state.get("elapsed_seconds"),
        "started_at": state.get("started_at"),
        "finished_at": state.get("finished_at"),
        "completion": rel_path(root, run_dir / "completion.json"),
        "stages": [
            {k: s.get(k) for k in ("name", "status", "exit_code", "elapsed_seconds", "log")}
            for s in state.get("stages", [])
        ],
    }
    if state.get("error"):
        out["error"] = state["error"]
    return out


def cmd_status(root: Path, args: argparse.Namespace) -> int:
    out = run_status(root, args.node)
    if args.json:
        print(json.dumps(out, separators=(",", ":")))
    else:
        stages = ", ".join(f"{s['name']}={s['status']}" for s in out.get("stages", [])) or "none"
        print(f"{args.node}: {out['status']} run={out.get('run_id')} stages=[{stages}]")
    return 0


def cmd_wait(root: Path, args: argparse.Namespace) -> int:
    deadline = time.monotonic() + max(0.1, args.timeout)
    while True:
        st = run_status(root, args.node)
        if terminal_status(st.get("status")) or st.get("status") == "not_prepared":
            cp = root / RUNS_REL / args.node / "completion.json"
            out = st
            if cp.is_file():
                try:
                    out = {"status": st.get("status"), "completion": load_json(cp),
                           "state": rel_path(root, run_dir_for(root, args.node) / "state.json")}
                except Exception:
                    pass
            if args.json:
                print(json.dumps(out, separators=(",", ":")))
            else:
                print(f"{args.node}: {st.get('status')} " + compact_json(out.get("completion", {}))[:400])
            return 0 if st.get("status") == "completed" else 1
        if time.monotonic() >= deadline:
            out = {"ok": False, "node": args.node, "status": "wait_timeout",
                   "state": st.get("status"), "run_id": st.get("run_id")}
            print(json.dumps(out, separators=(",", ":")) if args.json else
                  f"{args.node}: still {st.get('status')} after {args.timeout}s")
            return 2
        time.sleep(max(0.05, args.poll))


# ---------------------------------------------------------------------------
# Complete
# ---------------------------------------------------------------------------

TIER_WORD_RE = re.compile(r"tier\s*([0-9]+)", re.I)
TIER_SHORT_RE = re.compile(r"\bt([0-9])\b", re.I)


def parse_tier(value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    s = str(value)
    if s.strip().isdigit():
        return int(s.strip())
    matches = [int(x) for x in TIER_WORD_RE.findall(s)]
    matches += [int(x) for x in TIER_SHORT_RE.findall(s)]
    return max(matches) if matches else None


def _normal_decision(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value or "").strip().lower()).strip("_")


def classify_verdict(verdict: dict[str, Any]) -> tuple[str, int | None, str]:
    """Return (tree_status, tier, rule_note)."""
    decision = _normal_decision(verdict.get("decision") or verdict.get("outcome"))
    explicit = verdict.get("tree_status") or verdict.get("status")
    tier = parse_tier(verdict.get("tier"))
    if decision:
        if tier is None:
            if "tier2" in decision or "tier_2" in decision:
                tier = 2
            elif "tier1" in decision or "tier_1" in decision or "tier01" in decision:
                tier = 1
    status = None
    rule = "explicit"
    if explicit:
        status = str(explicit)
        if status not in et.STATUSES:
            raise ValueError(f"invalid tree status: {status!r}")
    else:
        rule = "decision"
        if decision in ("promote_tier2", "promote", "promoted", "promotion"):
            status = "running"
        elif decision in ("success", "pass", "tier2_success", "success_tier2"):
            status = "success"
        elif decision in ("fail", "failed"):
            status = "fail"
        elif ("fail_tier1" in decision or "prune_tier1" in decision or "tier1_fail" in decision
              or "tier1_prune" in decision or decision in ("prune", "pruned")
              or ("prune" in decision and ("futility" in decision or "harm" in decision))):
            status, tier = "fail", tier if tier is not None else 1
        elif ("fail_tier2" in decision or "tier2_fail" in decision or "fail_tier_2" in decision
              or decision in ("full_panel_fail", "tier2_failure")):
            status, tier = "fail", tier if tier is not None else 2
        elif decision.startswith("inconclusive"):
            status = "inconclusive"
        elif decision.startswith("blocked"):
            status = "blocked"
        elif decision in ("stopped", "stopped_pre_run", "pre_run_stop", "stop"):
            status = "stopped"
        else:
            raise ValueError(f"cannot classify decision {verdict.get('decision')!r}; provide tree_status or a known decision")
    if status == "success" and tier == 1:
        raise ValueError("Tier 1 cannot mark success (tiered policy); promote_tier2 keeps node running or run Tier 2")
    return status, tier, rule


def display_status_label(status: str, tier: int | None) -> str:
    if status in ("fail", "stopped") and tier is not None:
        return f"fail @ T{tier}"
    if status == "stopped":
        return "stopped (pre-run)"
    return status


def format_summary(tree_status: str, tier: int | None, summary: str) -> str:
    s = " ".join(str(summary or "").split())
    if not s:
        raise ValueError("verdict summary is required")
    if tree_status == "fail" and tier == 1 and not s.startswith("FAILED - Tier 1"):
        s = "FAILED - Tier 1 (pruned at Tier 1; not a Tier 2 strength failure). " + s
    if len(s) > 4000:
        s = s[:3997].rstrip() + "..."
    return s


def _flatten_metrics(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            rows.extend(_flatten_metrics(v, key))
    elif isinstance(obj, list):
        if len(obj) <= 6 and all(not isinstance(x, (dict, list)) for x in obj):
            rows.append((prefix, compact_json(obj)))
        else:
            rows.append((prefix, f"{len(obj)} items (see result JSON)"))
    elif isinstance(obj, (int, float, str, bool)) or obj is None:
        rows.append((prefix, str(obj)))
    else:
        rows.append((prefix, truncate(obj, 160)))
    return rows


def render_closeout(result: dict[str, Any], title: str, node_id: str) -> str:
    status = result["tree_status"]
    tier = result.get("tier")
    label = display_status_label(status, tier)
    lines = [
        f"# {node_id} {title or ''}: {label}",
        "",
        f"**Node:** `{node_id}` | **Decision:** `{result.get('decision')}` | "
        f"**Tree status:** `{status}`{' @ T' + str(tier) if tier is not None else ''} | "
        f"**Recorded:** {result.get('recorded_at')}",
        "",
        "## Summary",
        result["summary"],
    ]
    metrics = result.get("metrics")
    if metrics:
        lines += ["", "## Metrics"]
        for k, v in _flatten_metrics(metrics):
            lines.append(f"- `{k}`: {v}")
    checks = result.get("checks")
    if checks:
        lines += ["", "## Checks"]
        for k, v in _flatten_metrics(checks):
            lines.append(f"- `{k}`: {v}")
    if result.get("seed_ranges"):
        lines += ["", "## Seeds", f"- `{compact_json(result['seed_ranges'])}` (fresh local non-official unless stated)"]
    if result.get("notes"):
        lines += ["", "## Notes", str(result["notes"])]
    arts = result.get("artifacts") or []
    if arts:
        lines += ["", "## Artifacts"]
        lines += [f"- `{a}`" for a in arts]
    lines += ["", "_Generated from the canonical result JSON; machine-readable source is authoritative._", ""]
    return "\n".join(lines)


def _git_staged_paths(root: Path) -> list[str]:
    p = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only", "-z"],
                       capture_output=True, timeout=20)
    if p.returncode != 0:
        return []
    return [x for x in p.stdout.decode("utf-8", "replace").split("\0") if x]


def _commit_paths(root: Path, paths: list[str], message: str) -> dict[str, Any]:
    # Validate message before staging; rely on repository hooks for content policy.
    pre = _git_staged_paths(root)
    if pre:
        raise ValueError(f"pre-existing staged files present; refusing to include them: {pre[:10]}")
    if not paths:
        raise ValueError("no paths to commit")
    add = subprocess.run(["git", "-C", str(root), "add", "--", *paths],
                         capture_output=True, text=True, timeout=60)
    if add.returncode != 0:
        raise RuntimeError(f"git add failed: {truncate(add.stderr or add.stdout, 400)}")
    commit = subprocess.run(["git", "-C", str(root), "commit", "-m", message],
                            capture_output=True, text=True, timeout=120)
    out = (commit.stdout or "") + (commit.stderr or "")
    if commit.returncode != 0:
        raise RuntimeError(f"git commit failed: {truncate(out, 600)}")
    sha = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                         capture_output=True, text=True, timeout=10)
    return {"ok": True, "sha": sha.stdout.strip() if sha.returncode == 0 else None,
            "message": message, "paths": paths, "output": truncate(out, 400)}


def _default_commit_message(node_id: str, node: dict[str, Any], tree_status: str,
                            tier: int | None) -> str:
    area = str(node.get("area") or "search")
    scopes = {
        "early_midgame_eval": "search",
        "opponent_response": "search",
        "search_architecture": "search",
        "opening_policy": "search",
        "eval_infrastructure": "evaluation",
        "endgame_exact": "search",
    }
    scope = scopes.get(area, "research")
    if tree_status == "fail" and tier is not None:
        desc = f"record {node_id} Tier {tier} fail"
    elif tree_status == "running":
        desc = f"record {node_id} Tier 1 promotion"
    else:
        desc = f"record {node_id} {tree_status}"
    return f"research({scope}): {desc}"


def complete_node(root: Path, node_id: str, verdict_path: Path, *,
                  date: str | None = None, commit: bool = True,
                  reply_to: str | None = None, result_out: Path | None = None,
                  closeout_out: Path | None = None, overwrite: bool = False,
                  artifacts_extra: list[str] | None = None,
                  extra_paths: list[str] | None = None,
                  reply_status: str = "completed",
                  dry_run: bool = False, force: bool = False) -> dict[str, Any]:
    if not valid_node_id(node_id):
        raise ValueError(f"invalid node id: {node_id!r}")
    verdict = load_json(verdict_path)
    if not isinstance(verdict, dict):
        raise ValueError("verdict must be a JSON object")
    vnode = verdict.get("node")
    if vnode is not None and str(vnode) != node_id:
        raise ValueError(f"verdict node {vnode!r} does not match --node {node_id!r}")
    tree = load_tree(root)
    nodes = tree["nodes"]
    if node_id not in nodes:
        raise ValueError(f"unknown node: {node_id}")
    node = nodes[node_id]
    if node.get("status") != "running" and not force:
        raise ValueError(f"node {node_id} is {node.get('status')!r}; only running nodes can be completed (use --force to override)")
    if commit and not dry_run:
        pre = _git_staged_paths(root)
        if pre:
            raise ValueError(f"pre-existing staged files present; refusing to commit: {pre[:10]}")
    tree_status, tier, _rule = classify_verdict(verdict)
    if tier is None and tree_status == "fail" and verdict.get("tier") is not None:
        tier = parse_tier(verdict.get("tier"))
    summary = format_summary(tree_status, tier, verdict.get("summary", ""))
    dated = date or today_utc()
    result_path = resolve_under_root(root, result_out or f"{DISCOVERY_REL}/{node_id}_RESULT_{dated}.json")
    closeout_path = resolve_under_root(root, closeout_out or f"{DISCOVERY_REL}/{node_id}_CLOSEOUT_{dated}.md")
    if not dry_run:
        if not overwrite and result_path.exists() and result_path.resolve() != verdict_path.resolve():
            raise ValueError(f"result output exists: {rel_path(root, result_path)} (use --overwrite)")
        if not overwrite and closeout_path.exists():
            raise ValueError(f"closeout output exists: {rel_path(root, closeout_path)} (use --overwrite)")
    raw_artifacts = []
    if isinstance(verdict.get("artifacts"), list):
        raw_artifacts.extend(str(a) for a in verdict["artifacts"])
    raw_artifacts.extend(artifacts_extra or [])
    artifacts: list[str] = []
    for a in raw_artifacts:
        p = resolve_under_root(root, a, must_exist=True)
        rel = rel_path(root, p)
        if rel not in artifacts:
            artifacts.append(rel)
    if not dry_run:
        for p in (result_path, closeout_path):
            rel = rel_path(root, p)
            if rel not in artifacts:
                artifacts.append(rel)
    result = dict(verdict)
    result.update({
        "schema": RESULT_SCHEMA,
        "protocol_version": PROTOCOL_VERSION,
        "node": node_id,
        "title": node.get("title"),
        "area": node.get("area"),
        "recorded_at": utc_now(),
        "decision": verdict.get("decision") or verdict.get("outcome"),
        "tier": tier,
        "tree_status": tree_status,
        "status_label": display_status_label(tree_status, tier),
        "summary": summary,
        "artifacts": artifacts,
        "result_path": rel_path(root, result_path),
        "closeout_path": rel_path(root, closeout_path),
    })
    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "node": node_id,
            "tree_status": tree_status,
            "tier": tier,
            "status_label": display_status_label(tree_status, tier),
            "decision": result.get("decision"),
            "summary": summary,
            "result_path": rel_path(root, result_path),
            "closeout_path": rel_path(root, closeout_path),
            "artifacts": artifacts,
        }
    closeout_text = render_closeout(result, node.get("title") or "", node_id)
    atomic_write_json(result_path, result)
    atomic_write_text(closeout_path, closeout_text)
    # Recompute artifacts list including result/closeout (result_path already set above).
    tree = et.load_tree(tree_path(root))
    node = tree["nodes"][node_id]
    et.update_node(tree, node_id, status=tree_status, summary=summary, artifacts=artifacts)
    if tier is not None:
        tree["nodes"][node_id]["tier"] = tier
    et.save_tree(tree_path(root), tree)
    issues = et.validate_tree(tree)
    if issues:
        raise ValueError("tree validation failed: " + "; ".join(issues))
    rel_tree = rel_path(root, tree_path(root))
    handoff_path = run_dir_for(root, node_id) / "handoff.json"
    handoff = {
        "schema": "mitsake-node-handoff/v1",
        "generated_at": utc_now(),
        "node": node_id,
        "title": node.get("title"),
        "area": node.get("area"),
        "tree_status": tree_status,
        "tier": tier,
        "status_label": display_status_label(tree_status, tier),
        "decision": result.get("decision"),
        "summary": truncate(summary, 800),
        "metrics": result.get("metrics") if isinstance(result.get("metrics"), dict) else {},
        "artifacts": artifacts,
        "result_path": rel_path(root, result_path),
        "closeout_path": rel_path(root, closeout_path),
        "next_action": (
            "Tier 2 prerequisite: implement/freeze candidate then run panel; node remains running."
            if tree_status == "running" else
            "Claim next node with experiment_tree.py next --claim --json."
        ),
    }
    try:
        atomic_write_json(handoff_path, handoff)
    except Exception:
        handoff_path = None
    commit_info = None
    if commit:
        paths = [rel_tree, rel_path(root, result_path), rel_path(root, closeout_path)] + artifacts
        for p in extra_paths or []:
            paths.append(rel_path(root, resolve_under_root(root, p, must_exist=True)))
        # De-duplicate preserving order; all paths relative.
        seen = set()
        commit_paths = []
        for p in paths:
            if p not in seen and (root / p).exists():
                seen.add(p)
                commit_paths.append(p)
        message = _default_commit_message(node_id, node, tree_status, tier)
        commit_info = _commit_paths(root, commit_paths, message)
    reply_info = None
    if reply_to:
        reply_summary = truncate(summary, 420)
        cmd = [sys.executable, str(HERE / "orchestrate.py"), "--root", str(root), "reply",
               "--message-id", reply_to, "--status", reply_status, "--summary", reply_summary]
        for a in artifacts:
            cmd += ["--artifact", a]
        if reply_status == "completed" and commit_info and commit_info.get("sha"):
            pass
        rep = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        reply_info = {"ok": rep.returncode == 0, "message_id": reply_to,
                      "output": truncate((rep.stdout or "") + (rep.stderr or ""), 300)}
    out = {
        "ok": True,
        "node": node_id,
        "tree_status": tree_status,
        "tier": tier,
        "status_label": display_status_label(tree_status, tier),
        "decision": result.get("decision"),
        "summary": truncate(summary, 500),
        "artifacts": artifacts,
        "result": rel_path(root, result_path),
        "closeout": rel_path(root, closeout_path),
        "tree": rel_tree,
        "committed": bool(commit_info and commit_info.get("ok")),
        "commit": commit_info,
        "reply": reply_info,
        "handoff": rel_path(root, handoff_path) if handoff_path else None,
    }
    if reply_info and not reply_info.get("ok"):
        out["ok"] = False
    return out


# ---------------------------------------------------------------------------
# Queue
# ---------------------------------------------------------------------------

def load_queue_items(root: Path, args: argparse.Namespace) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if args.queue:
        qp = resolve_under_root(root, args.queue, must_exist=True)
        q = load_json(qp)
        raw_items = q.get("items") if isinstance(q, dict) else q
        if not isinstance(raw_items, list) or not raw_items:
            raise ValueError("queue requires a non-empty items list")
        for item in raw_items:
            if isinstance(item, str):
                items.append({"plan": item})
            elif isinstance(item, dict):
                items.append(dict(item))
            else:
                raise ValueError("invalid queue item")
    if args.dir:
        d = resolve_under_root(root, args.dir, must_exist=True)
        if not d.is_dir():
            raise ValueError("--dir must be a directory")
        for p in sorted(d.glob("*.json")):
            try:
                obj = load_json(p)
            except Exception:
                continue
            if isinstance(obj, dict) and obj.get("node") and (obj.get("stages") or obj.get("steps") or obj.get("tiers")):
                items.append({"plan": rel_path(root, p)})
    return items


def run_queue(root: Path, args: argparse.Namespace) -> dict[str, Any]:
    items = load_queue_items(root, args)
    results: list[dict[str, Any]] = []
    stopped_reason = None
    completed_count = 0
    for item in items:
        if args.max_nodes and completed_count >= args.max_nodes:
            stopped_reason = "max_nodes_reached"
            break
        plan_arg = item.get("plan")
        node_id = item.get("node")
        if not plan_arg:
            stopped_reason = "queue_item_missing_plan"
            results.append({"ok": False, "item": item, "error": stopped_reason})
            break
        plan_path = resolve_under_root(root, plan_arg, must_exist=True)
        plan_obj = normalize_plan(load_json(plan_path), expected_node=node_id)
        node_id = plan_obj["node"]
        try:
            tree = load_tree(root)
            if node_id not in tree["nodes"]:
                raise ValueError(f"unknown node in queue: {node_id}")
            status = tree["nodes"][node_id].get("status")
            if status not in ("proposed", "running"):
                raise ValueError(f"node {node_id} status {status!r} not runnable")
            run_dir = run_dir_for(root, node_id)
            if args.dry_run:
                results.append({"node": node_id, "ok": True, "dry_run": True,
                                "status": status, "plan": rel_path(root, plan_path),
                                "would_prepare": not (run_dir / "manifest.json").is_file()})
                completed_count += 1
                continue
            if not (run_dir / "manifest.json").is_file():
                prep = prepare_node(
                    root, node_id, plan_path,
                    seed_count=item.get("seed_count"), seed_base=item.get("seed_base"),
                    force=bool(item.get("force")),
                    claim=bool(item.get("claim", True)) and status == "proposed",
                )
            else:
                prep = {"ok": True, "node": node_id, "run_dir": rel_path(root, run_dir), "reused": True}
            tier = item.get("tier", args.tier)
            stages = item.get("stages")
            # Execute foreground (queue itself is meant to run in background).
            run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
            manifest = load_run_manifest(root, node_id)
            selected = select_stages(manifest["plan"], tier, stages)
            if not selected:
                raise ValueError(f"no stages selected for {node_id}")
            request = {"node": node_id, "run_id": run_id, "tier": tier,
                       "stages": [s["name"] for s in selected]}
            state_path = run_dir / "state.json"
            state = run_worker(root, node_id, run_id, request["stages"], state_path, request)
            entry: dict[str, Any] = {
                "node": node_id, "ok": state.get("status") == "completed",
                "run_status": state.get("status"), "run_id": run_id,
                "elapsed_seconds": state.get("elapsed_seconds"),
                "completion": rel_path(root, run_dir / "completion.json"),
            }
            if state.get("status") != "completed":
                stopped_reason = "run_failed"
                results.append(entry)
                break
            verdict_rel = item.get("verdict_file") or manifest["plan"].get("verdict_file")
            if not verdict_rel:
                for s in manifest["plan"]["stages"]:
                    if s.get("verdict_file"):
                        verdict_rel = s["verdict_file"]
                        break
            if not verdict_rel:
                verdict_rel = f"{manifest['run_dir']}/verdict.json"
            verdict_path = resolve_under_root(root, verdict_rel, must_exist=not args.allow_no_verdict)
            if args.allow_no_verdict and not verdict_path.exists():
                entry["ok"] = True
                entry["note"] = "no verdict produced; manual completion required"
                results.append(entry)
                stopped_reason = "verdict_missing"
                break
            done = complete_node(
                root, node_id, verdict_path,
                commit=not args.no_commit, reply_to=item.get("message_id") or args.reply_to,
                overwrite=bool(item.get("overwrite", False)), dry_run=False,
                force=bool(item.get("force", False)),
            )
            entry["complete"] = {k: done.get(k) for k in ("ok", "tree_status", "tier", "status_label", "commit", "reply")}
            results.append(entry)
            completed_count += 1
            if not done.get("ok"):
                stopped_reason = "complete_failed"
                break
            if done.get("tree_status") in ("running", "inconclusive", "blocked"):
                stopped_reason = f"node_{done.get('tree_status')}_requires_attention"
                break
        except Exception as exc:
            results.append({"node": node_id, "ok": False,
                            "error": f"{type(exc).__name__}: {truncate(exc, 300)}"})
            stopped_reason = "error"
            break
    return {
        "schema": "mitsake-node-queue-result/v1",
        "ok": not any(not r.get("ok") for r in results),
        "processed": len(results),
        "results": results,
        "stopped_reason": stopped_reason,
        "finished_at": utc_now(),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser(prog: str | None = None) -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog=prog, description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT_DEFAULT), help="repository root (default: inferred)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("brief", help="compact node brief (JSON, text, or fresh-session prompt)")
    p.add_argument("--node", required=True)
    p.add_argument("--max-artifacts", type=int, default=12)
    p.add_argument("--prompt", action="store_true", help="render a ready fresh-session prompt")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("prepare", help="create run workspace, fresh local seeds, prereg skeleton, frozen hashes")
    p.add_argument("--node", required=True)
    p.add_argument("--plan", required=True)
    p.add_argument("--seed-count", type=int, default=None)
    p.add_argument("--seed-base", type=int, default=None)
    p.add_argument("--prereg-out", default=None)
    p.add_argument("--force", action="store_true")
    p.add_argument("--claim", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("run", help="execute planned stages (background by default with --background)")
    p.add_argument("--node", required=True)
    p.add_argument("--tier", default=None, help="0, 1, 2, or all")
    p.add_argument("--stage", action="append", default=None, help="specific stage name (repeatable)")
    p.add_argument("--background", action="store_true")
    p.add_argument("--resume", action="store_true", help="skip stages already completed in state.json")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("status", help="compact run status")
    p.add_argument("--node", required=True)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("wait", help="wait for run completion outside the model loop")
    p.add_argument("--node", required=True)
    p.add_argument("--timeout", type=float, default=3600)
    p.add_argument("--poll", type=float, default=2)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("complete", help="record verdict: tree update, generated closeout/result, commit, optional reply")
    p.add_argument("--node", required=True)
    p.add_argument("--verdict", required=True)
    p.add_argument("--date", default=None)
    p.add_argument("--commit", dest="commit", action="store_true", default=True,
                   help="commit explicit paths (default)")
    p.add_argument("--no-commit", dest="commit", action="store_false")
    p.add_argument("--reply-to", default=None, help="orchestration message id to reply to")
    p.add_argument("--reply-status", default="completed", choices=["completed", "blocked", "failed"])
    p.add_argument("--result-out", default=None)
    p.add_argument("--closeout-out", default=None)
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--extra-path", action="append", default=[])
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--force", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("queue", help="run prepared/batch plans sequentially, stopping on promotion or anomaly")
    p.add_argument("--queue", default=None, help="queue JSON file")
    p.add_argument("--dir", default=None, help="directory of plan JSON files")
    p.add_argument("--tier", default=None)
    p.add_argument("--max-nodes", type=int, default=0)
    p.add_argument("--no-commit", action="store_true")
    p.add_argument("--reply-to", default=None)
    p.add_argument("--allow-no-verdict", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None, prog: str | None = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv and argv[0] == "_worker":
        return _worker_main(argv[1:])
    args = build_parser(prog).parse_args(argv)
    root = Path(args.root).resolve()
    try:
        if args.cmd == "brief":
            data = build_brief(root, args.node, max(0, args.max_artifacts))
            if args.json:
                print(json.dumps(data, indent=2, ensure_ascii=False))
            elif args.prompt:
                print(format_session_prompt(data))
            else:
                print(format_brief(data))
            return 0
        if args.cmd == "prepare":
            out = prepare_node(
                root, args.node, resolve_under_root(root, args.plan, must_exist=True),
                seed_count=args.seed_count, seed_base=args.seed_base,
                prereg_out=resolve_under_root(root, args.prereg_out) if args.prereg_out else None,
                force=args.force, claim=args.claim,
            )
            if args.json:
                print(json.dumps(out, separators=(",", ":")))
            else:
                seeds = out.get("seeds")
                seed_txt = f"{seeds['base']}-{seeds['end']}" if seeds and seeds.get("base") is not None else "none"
                print(f"prepared {out['node']}: run_dir={out['run_dir']} prereg={out['prereg']} seeds={seed_txt}")
            return 0
        if args.cmd == "run":
            return cmd_run(root, args)
        if args.cmd == "status":
            return cmd_status(root, args)
        if args.cmd == "wait":
            return cmd_wait(root, args)
        if args.cmd == "complete":
            out = complete_node(
                root, args.node, resolve_under_root(root, args.verdict, must_exist=True),
                date=args.date, commit=args.commit, reply_to=args.reply_to,
                reply_status=args.reply_status,
                result_out=resolve_under_root(root, args.result_out) if args.result_out else None,
                closeout_out=resolve_under_root(root, args.closeout_out) if args.closeout_out else None,
                overwrite=args.overwrite, artifacts_extra=args.artifact,
                extra_paths=args.extra_path, dry_run=args.dry_run, force=args.force,
            )
            if args.json:
                print(json.dumps(out, separators=(",", ":")))
            else:
                print(f"{out['node']}: {out['status_label']} -> tree updated; result={out['result']} "
                      f"closeout={out['closeout']} commit={(out.get('commit') or {}).get('sha')}")
            return 0 if out.get("ok") else 1
        if args.cmd == "queue":
            out = run_queue(root, args)
            print(json.dumps(out, separators=(",", ":")) if args.json else
                  f"queue processed={out['processed']} ok={out['ok']} stopped={out.get('stopped_reason')}")
            return 0 if out.get("ok") else 1
        return 2
    except Exception as exc:
        err = f"{type(exc).__name__}: {exc}"
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": err}, separators=(",", ":")), file=sys.stderr)
        else:
            print(f"error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
