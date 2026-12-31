"""Pure parsing, normalization, ETA, attribution helpers for the dashboard.

No production research facts are stored here; every function derives values
from supplied data. Synthetic tests supply isolated fixtures.
"""
from __future__ import annotations

import json
import math
import re
import statistics
from datetime import datetime, timezone

SENSITIVE_RE = re.compile(
    r"(?i)(password|passwd|secret|token|api[_-]?key|authorization|bearer|credential(?:s)?)\s*([=:])\s*([^\s\"'`]+)"
)
ENV_SECRET_RE = re.compile(r"(?i)\b([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*=\s*([^\s]+)")


def redact(text, limit=500, collapse=True):
    if text is None:
        return None
    s = str(text)
    s = SENSITIVE_RE.sub(lambda m: f"{m.group(1)}{m.group(2)}<redacted>", s)
    s = ENV_SECRET_RE.sub(lambda m: f"{m.group(1)}=<redacted>", s)
    if collapse:
        s = s.replace("\r", " ")
        s = re.sub(r"\s+", " ", s).strip()
    else:
        s = s.replace("\r\n", "\n").replace("\r", "\n").rstrip()
    if limit and len(s) > limit:
        s = s[: max(0, limit - 1)] + "…"
    return s


def iso_from_ms(ms):
    if ms is None:
        return None
    try:
        return datetime.fromtimestamp(float(ms) / 1000.0, tz=timezone.utc).isoformat()
    except Exception:
        return None


def iso_from_ns(ns):
    if ns is None:
        return None
    try:
        return datetime.fromtimestamp(float(ns) / 1e9, tz=timezone.utc).isoformat()
    except Exception:
        return None


def parse_jsonl_objects(text):
    """Parse JSONL, tolerating multiple concatenated objects per line and partial lines.

    Returns (objects, issues). issues list has line numbers and short reasons.
    """
    objs, issues = [], []
    dec = json.JSONDecoder()
    for lineno, line in enumerate(text.splitlines(), 1):
        i = 0
        n = len(line)
        while i < n:
            while i < n and line[i] in " \t\r\n":
                i += 1
            if i >= n:
                break
            try:
                obj, end = dec.raw_decode(line, i)
            except Exception as exc:
                issues.append({"line": lineno, "offset": i, "error": str(exc)[:160], "preview": line[i:i + 80]})
                break
            if isinstance(obj, dict):
                objs.append(obj)
            i = end
    return objs, issues


def split_markdown_sections(text):
    sections = {}
    current = "_preamble"
    buf = []
    for line in (text or "").splitlines():
        if re.match(r"^\s*##+\s+", line):
            sections.setdefault(current, "\n".join(buf).strip())
            current = re.sub(r"^\s*##+\s+", "", line).strip()
            buf = []
        else:
            buf.append(line)
    sections.setdefault(current, "\n".join(buf).strip())
    return sections


def first_heading(text):
    if text:
        text = text.lstrip("\ufeff")
    for line in (text or "").splitlines():
        m = re.match(r"^\s*#\s+(.+)", line)
        if m:
            return m.group(1).strip()
    return None


def excerpt(text, max_chars=1200):
    if not text:
        return None
    s = re.sub(r"[ \t]+", " ", str(text)).strip()
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 1].rstrip() + "…"


def pick_section(sections, pattern):
    for name, body in sections.items():
        if re.search(pattern, name, re.I) and body:
            return name, body
    return None, None


def parse_preregistration(text):
    sections = split_markdown_sections(text)
    title = first_heading(text)
    hyp_name, hyp_body = pick_section(sections, r"hypoth|question|objective|aim|goal")
    acc_name, acc_body = pick_section(sections, r"accept|gate|criteria|decision|stopping|outcome")
    arms_name, arms_body = pick_section(sections, r"arm|condition|config|design|candidate|control")
    baseline, candidate = None, None
    for line in (text or "").splitlines():
        s = line.strip()
        if re.match(r"^[-*]\s*\**Control\**\s*:", s, re.I) and baseline is None:
            baseline = excerpt(s, 900)
        if re.match(r"^[-*]\s*\**Candidate\**\s*:", s, re.I) and candidate is None:
            candidate = excerpt(s, 900)
    if baseline is None and arms_body:
        m = re.search(r"Control[^.\n]{0,500}", arms_body, re.I)
        if m:
            baseline = excerpt(m.group(0), 900)
    if candidate is None and arms_body:
        m = re.search(r"Candidate[^.\n]{0,500}", arms_body, re.I)
        if m:
            candidate = excerpt(m.group(0), 900)
    return {
        "title": title,
        "hypothesis": excerpt(hyp_body, 1600) if hyp_body else None,
        "hypothesis_section": hyp_name,
        "acceptance": excerpt(acc_body, 1600) if acc_body else None,
        "acceptance_section": acc_name,
        "baseline": baseline,
        "candidate": candidate,
        "arms_section": arms_name,
        "sections": list(sections.keys()),
    }


def classify_outcome(text):
    if not text:
        return "Pending analysis"
    t = str(text).lower()
    if "pending validation" in t or "confirmation only" in t or "advance to" in t and "confirmation" in t:
        return "Pending validation"
    if "screen gate passed" in t and "confirmation" in t:
        return "Pending validation"
    if "infrastructure failure" in t or "interrupted" in t:
        return "Failed"
    if "integrity stop" in t or "integrity defect" in t:
        return "Aborted"
    if "abort" in t:
        return "Aborted"
    if "inconclusive" in t:
        return "Inconclusive"
    if "gate failed" in t or "closed / regressed" in t or "regressed" in t or "rejected" in t or "no advance" in t or "no default" in t:
        return "Rejected"
    if "accepted" in t or "adopted" in t or "validated" in t:
        return "Accepted"
    if ("failure mode" not in t) and ("failed" in t or "failure" in t):
        return "Failed"
    return "Recorded"


def outcome_tone(cls):
    return {
        "Accepted": "good", "Pending validation": "warn", "Inconclusive": "warn",
        "Rejected": "bad", "Failed": "bad", "Aborted": "bad", "Recorded": "neutral",
        "Pending analysis": "warn",
    }.get(cls, "neutral")


def normalize_config_signature(config):
    if not config:
        return "unspecified"
    s = str(config).strip()
    s = re.sub(r"(?i)\b\d+\s+(?:fresh\s+)?(?:seat[- ]swapped\s+)?clusters?\b", "N clusters", s)
    s = re.sub(r"(?i)\b\d+\s+games(?:/arm|\s+per\s+arm)?\b", "N games/arm", s)
    s = re.sub(r"(?i)\b\d+\s+games\b", "N games", s)
    s = re.sub(r"\s+", " ", s)
    return s


def config_signature_key(config):
    import hashlib
    sig = normalize_config_signature(config)
    return {"label": sig, "key": hashlib.sha1(sig.encode("utf-8")).hexdigest()[:10]}


def extract_metrics(record):
    m = record.get("metrics")
    if not isinstance(m, dict):
        m = {}
    out = {
        "primary_metric": record.get("primary_metric"),
        "raw_metrics": m,
        "delta_mp": m.get("delta_mp"),
        "mp_ci95": m.get("mp_ci95"),
        "delta_spread": m.get("delta_spread"),
        "spread_ci95": m.get("spread_ci95"),
        "wdl_control": m.get("wdl_control"),
        "wdl_candidate": m.get("wdl_candidate"),
        "elo": m.get("elo") or m.get("delta_elo"),
        "sample_size": None,
        "uncertainty": record.get("uncertainty"),
    }
    cfg = str(record.get("config") or "")
    cm = re.search(r"(\d+)\s+(?:fresh\s+)?(?:seat[- ]swapped\s+)?clusters?", cfg, re.I)
    if cm:
        out["sample_size"] = f"{cm.group(1)} clusters"
    gm = re.search(r"(\d+)\s+games(?:/arm)?", cfg, re.I)
    if gm:
        out["sample_size"] = (out["sample_size"] + f", {gm.group(1)} games/arm") if out["sample_size"] else f"{gm.group(1)} games/arm"
    return out


def extract_experiment_record(obj, order=0):
    exp = obj.get("experiment") or obj.get("id") or obj.get("experiment_id")
    outcome_text = obj.get("outcome") or obj.get("verdict") or obj.get("conclusion")
    cls = classify_outcome(outcome_text)
    sig = config_signature_key(obj.get("config"))
    return {
        "id": exp,
        "title": obj.get("title") or obj.get("hypothesis"),
        "date": obj.get("date"),
        "hypothesis": obj.get("hypothesis"),
        "mechanism": obj.get("mechanism"),
        "code_revision": obj.get("code_revision"),
        "config": obj.get("config"),
        "config_group": sig,
        "seeds": obj.get("seeds"),
        "primary_metric": obj.get("primary_metric"),
        "metrics": extract_metrics(obj),
        "uncertainty": obj.get("uncertainty"),
        "outcome": outcome_text,
        "outcome_class": cls,
        "tone": outcome_tone(cls),
        "artifact": obj.get("artifact"),
        "next_action": obj.get("next_action"),
        "source": "docs/research/EXPERIMENTS.jsonl",
        "order": order,
    }


def parse_closeout_markdown(text, path, mtime_ms):
    text = (text or "").lstrip("\ufeff")
    title = first_heading(text)
    basename = str(path).replace("\\", "/").rsplit("/", 1)[-1]
    m_id = re.match(r"(M\d+)", title or "") or re.match(r"(M\d+)", basename)
    exp = m_id.group(1) if m_id else None
    outcome = excerpt(text, 1800)
    # first bold/status line often contains classification; use excerpt as outcome display
    first_lines = " ".join((text or "").splitlines()[:8])
    if first_lines:
        outcome_short = excerpt(first_lines, 900)
    else:
        outcome_short = excerpt(text, 900)
    return {
        "id": exp,
        "title": title,
        "hypothesis": None,
        "mechanism": None,
        "date": None,
        "outcome": outcome_short,
        "outcome_class": classify_outcome((title or "") + " " + (first_lines or "")),
        "tone": outcome_tone(classify_outcome((title or "") + " " + (first_lines or ""))),
        "closeout_path": path,
        "closeout_mtime_ms": mtime_ms,
        "conclusion": outcome,
        "metrics": extract_metrics({}),
        "source": path,
    }


def eta_from_completion_times(intervals_s, remaining_units, wall_times_s=None, confidence_override=None):
    """Deterministic ETA from observed inter-completion intervals (seconds)."""
    clean = [float(x) for x in (intervals_s or []) if isinstance(x, (int, float)) and math.isfinite(x) and x > 0]
    method = "inter-completion timestamps"
    vals = clean[-30:]
    if len(vals) < 2 and wall_times_s:
        w = [float(x) for x in wall_times_s if isinstance(x, (int, float)) and math.isfinite(x) and x > 0]
        if w:
            vals = w[-30:]
            method = "per-game wall_seconds"
    if not remaining_units or remaining_units <= 0:
        return {
            "available": True, "eta_seconds": 0, "eta_low_seconds": 0, "eta_high_seconds": 0,
            "remaining_units": 0, "throughput_units_per_min": None, "confidence": "high",
            "method": "remaining workload is zero", "sample_n": len(vals), "status": "complete",
        }
    if not vals:
        return {"available": False, "status": "indeterminate", "confidence": "indeterminate",
                "reason": "insufficient completion timing samples", "method": method, "sample_n": 0,
                "remaining_units": remaining_units}
    median = statistics.median(vals)
    mean = statistics.fmean(vals)
    cv = (statistics.pstdev(vals) / mean) if len(vals) > 1 and mean > 0 else None
    n = len(vals)
    if n >= 8 and cv is not None and cv <= 0.25:
        conf = "high"
    elif n >= 3 and cv is not None and cv <= 0.50:
        conf = "moderate"
    else:
        conf = "low"
    if confidence_override:
        order = {"indeterminate": 0, "low": 1, "moderate": 2, "high": 3}
        conf = min([conf, confidence_override], key=lambda c: order.get(c, 0))
    eta = median * remaining_units
    low = high = None
    if len(vals) >= 2:
        sv = sorted(vals)
        p25 = sv[max(0, int(math.floor(0.25 * (len(sv) - 1))))]
        p75 = sv[min(len(sv) - 1, int(math.ceil(0.75 * (len(sv) - 1))))]
        low = p25 * remaining_units
        high = p75 * remaining_units
        if high <= low:
            high = low = eta
    return {
        "available": low is not None,
        "eta_seconds": round(eta, 1),
        "eta_low_seconds": round(low, 1) if low is not None else None,
        "eta_high_seconds": round(high, 1) if high is not None else None,
        "remaining_units": remaining_units,
        "throughput_units_per_min": round(60.0 / median, 3) if median > 0 else None,
        "confidence": conf,
        "method": method,
        "sample_n": n,
        "interval_median_s": round(median, 3),
        "interval_cv": round(cv, 3) if cv is not None else None,
        "status": "estimated",
    }


AXXX_TERMINAL_STATUSES = {"success", "fail", "inconclusive", "stopped", "blocked", "excluded"}


def _iso_to_ms(value):
    s = str(value or "").strip()
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def estimate_axxx_completion(nodes, now_ms):
    """Estimate when all A### tree nodes reach a terminal status.

    Rate is terminal nodes updated in the trailing 7 days (when at least 5),
    else all terminal nodes over their observed updated_at span (>= 1 day).
    Deterministic and labeled an estimate: tree updated_at can reflect
    bulk seeding/backfill, so the prediction is approximate.
    """
    axxx = [n for n in (nodes or []) if isinstance(n, dict) and re.fullmatch(r"A\d+", str(n.get("id") or ""))]
    terminal = [n for n in axxx if str(n.get("status") or "") in AXXX_TERMINAL_STATUSES]
    remaining = len(axxx) - len(terminal)
    times = sorted(t for t in (_iso_to_ms(n.get("updated_at")) for n in terminal) if t is not None)
    out = {
        "total_axxx": len(axxx), "terminal_axxx": len(terminal), "remaining_axxx": remaining,
        "predicted_at_ms": None, "eta_hours": None, "rate_per_day": None,
        "window_days": None, "window_terminal": None,
        "method": "terminal A### nodes updated in trailing 7d / 7",
    }
    if remaining <= 0:
        out["predicted_at_ms"] = max(times) if times else None
        out["eta_hours"] = 0 if times else None
        return out
    now_ms = int(now_ms)
    trailing = [t for t in times if t >= now_ms - 7 * 86_400_000]
    rate = None
    if len(trailing) >= 5:
        rate = len(trailing) / 7.0
        out["window_days"] = 7.0
        out["window_terminal"] = len(trailing)
    elif len(times) >= 2:
        span_days = (times[-1] - times[0]) / 86_400_000.0
        if span_days >= 1.0:
            rate = len(times) / span_days
            out["window_days"] = round(span_days, 3)
            out["window_terminal"] = len(times)
            out["method"] = "all terminal A### nodes over observed updated_at span"
    if rate and rate > 0:
        eta_hours = remaining / rate * 24.0
        out["rate_per_day"] = round(rate, 3)
        out["eta_hours"] = round(eta_hours, 1)
        out["predicted_at_ms"] = int(now_ms + eta_hours * 3_600_000)
    return out


def parse_active_project(task_text, whitepaper_text=""):
    """Parse active-project fields from TASK.md (+ whitepaper H1 subtitle).

    Read-only derivation from repo text; missing fields stay None so the
    dashboard can label them unavailable instead of inventing claims.
    """
    s = str(task_text or "")
    m = re.search(r"primary project is now the \*\*([^*]+)\*\*", s, re.I)
    name = m.group(1).strip() if m else None
    m = (re.search(r"\*\*Branch:\*\*[^`\n]*`([^`]+)`", s)
         or re.search(r"\*\*Branch/worktree:\*\*\s*`([^`]+)`", s))
    branch = m.group(1).strip() if m else None
    m = re.search(r"Current authorized stage:\*\*\s*\*\*([^*]+)\*\*", s)
    stage = m.group(1).strip() if m else None
    m = re.search(r"\*\*(M0-M5 remain held)\*\*", s, re.I)
    held = m.group(1).strip() if m else None
    if not held:
        m = re.search(r"(M0[-\u2013]M5 remain[s]? HELD)", str(whitepaper_text or ""), re.I)
        held = re.sub(r"[\u2013]", "-", m.group(1).strip()) if m else None
    m = re.search(r"`(docs/research/architecture/[^`\s]+\.md)`", s)
    whitepaper_path = m.group(1) if m else None
    subtitle = None
    for line in str(whitepaper_text or "").splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            if ": " in title:
                subtitle = re.sub(r"\s*\(Revision[^)]*\)\s*$", "", title.rsplit(": ", 1)[-1]).strip() or None
            break
    label = None
    if name and subtitle:
        label = f"{name[:1].upper() + name[1:]} / {subtitle}"
    elif subtitle:
        label = subtitle
    elif name:
        label = name[:1].upper() + name[1:]
    return {"name": name, "label": label, "subtitle": subtitle, "branch": branch,
            "authorized_stage": stage, "held": held, "whitepaper_path": whitepaper_path,
            "source": "TASK.md"}


def extract_experiment_ids_from_command(command):
    if not command:
        return {"base_ids": [], "arm_ids": [], "arms": [], "script_base_ids": []}
    s = str(command)
    raw = re.findall(r"\bM\d{3,4}[A-Za-z0-9_]*", s)
    arms = []
    m = re.search(r"foreach\s*\(\s*\$arm\s+in\s+@\(([^)]*)\)", s, re.I)
    if m:
        arms = re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))
    # Direct panel-tool invocations use one arm per call rather than a foreach
    # loop, e.g. `m1473_panel_tools.py run main control` followed by candidate.
    for rm in re.finditer(r"(?i)\brun\s+main\s+([A-Za-z0-9][A-Za-z0-9_-]*)", s):
        arm = rm.group(1)
        if arm.lower() not in {str(a).lower() for a in arms}:
            arms.append(arm)
    base_ids = set(re.findall(r"(?<![A-Za-z0-9])(M\d{3,4})(?![0-9])", s))
    # Newer panel wrappers launch lowercase script names such as
    # scripts\m1473_panel_tools.py without an uppercase --experiment-id flag.
    # Recognize those filenames as the same base experiment id.
    lower_scripts = re.findall(r"(?i)(?<![A-Za-z0-9])m(\d{3,4})_[A-Za-z0-9_.-]+\.py\b", s)
    script_base_ids = sorted({"M" + digits for digits in lower_scripts})
    for base_id in script_base_ids:
        base_ids.add(base_id)
    return {"base_ids": sorted(base_ids), "arm_ids": sorted(set(raw)), "arms": arms,
            "script_base_ids": script_base_ids}


def parse_job_command_features(command):
    if not command:
        return {}
    s = str(command)
    out = {"experiment_ids": extract_experiment_ids_from_command(s)}
    for flag, key in [("--games", "games"), ("--base-seed", "base_seed"), ("--search-total-decision-deadline-ms", "decision_deadline_ms"),
                      ("--search-workers", "workers"), ("--siu-movetime-ms", "opponent_movetime_ms")]:
        m = re.search(re.escape(flag) + r"['\"]?\s*,?\s*['\"]?(\d+)", s)
        if m:
            out[key] = int(m.group(1))
    if "--base-seed" in s:
        m = re.search(r"--base-seed['\"]?\s*,?\s*['\"]?(\d+)", s)
        if m:
            out["base_seed"] = int(m.group(1))
    for name in ("ex043_macondo_panel.py", "macondo-zig.exe", "cargo test", "pytest"):
        if name.lower() in s.lower():
            out.setdefault("workload_hints", []).append(name)
    return out


def parse_chunked_panel_run(command):
    """Parse a chunked panel-dev parent command (both arms per chunk).

    Chunked panel runners schedule ceil(clusters / chunk_clusters) chunks
    for each arm (control + candidate) and write one *_panel.json per
    completed chunk into --out. Returns None for non-parent commands.
    """
    s = str(command or "")
    if "_panel_dev.py" not in s:
        return None

    def _int(flag):
        m = re.search(re.escape(flag) + r"\s+(\d+)", s)
        return int(m.group(1)) if m else None

    clusters = _int("--clusters")
    chunk_clusters = _int("--chunk-clusters")
    m = re.search(r"--out\s+(?:\"([^\"]+)\"|'([^']+)'|(\S+))", s)
    if not clusters or not chunk_clusters or not m:
        return None
    out_dir = next(g for g in m.groups() if g)
    chunks_per_arm = -(-clusters // chunk_clusters)
    return {"clusters": clusters, "chunk_clusters": chunk_clusters, "out_dir": out_dir,
            "chunks_per_arm": chunks_per_arm, "total_chunks": chunks_per_arm * 2}


def process_category(name, command):
    s = (name or "").lower()
    c = (command or "").lower()
    if "macondo" in s:
        return "opponent_engine"
    if "cargo" in s or "rustc" in s:
        return "build"
    if "opencode" in s:
        return "opencode_runtime"
    if "wscript" in s:
        return "shell_launcher"
    if "powershell" in s or "cmd.exe" in s:
        if "ex043_macondo_panel" in c or "mitsake" in c or "_main_" in c:
            return "shell_launcher"
        return "shell"
    if "python" in s:
        if "ex043_macondo_panel" in c or "panel" in c or "match" in c or "--games" in c:
            return "benchmark_runner"
        if "train" in c:
            return "training"
        if "pytest" in c or "test_" in c:
            return "tests"
        if "profile" in c:
            return "profiling"
        if "supervisor" in c or "operations_report" in c or "observability" in c:
            return "harness_infrastructure"
        return "research_script"
    return "process"


def attribution_for_process(proc, active_experiments, ancestor_map):
    """Classify process as main_job / harness / opencode_service / uncertain.

    proc: dict with pid, ppid, name, command
    active_experiments: list with id, base_id, arm tokens.
    """
    cmd = (proc.get("command") or "")
    low = cmd.lower()
    if any(t in low for t in ("observability\\server.py", "observability/server.py", "persistence\\supervisor.py", "persistence/supervisor.py", "operations_report.py", "scheduled_tick", "test_supervisor.py", "context_dashboard.py")):
        return {"group": "harness", "experiment_id": None, "confidence": "direct", "reason": "harness/infrastructure command path"}
    if "mitsake/dev support" in low or "luna" in low and "opencode" in low:
        return {"group": "harness", "experiment_id": None, "confidence": "low", "reason": "support-session heuristic"}
    cmd_low = cmd.lower()
    for exp in active_experiments:
        base = exp.get("base_id") or exp.get("id")
        if base and str(base).lower() in cmd_low:
            arm = None
            for a in exp.get("arm_tokens") or []:
                if a and str(a).lower() in cmd_low:
                    arm = a
                    break
            # exact full arm id match if available
            expid = None
            for aid in exp.get("arm_ids") or []:
                if aid and str(aid).lower() in cmd_low:
                    expid = aid
                    break
            return {"group": "main_job", "experiment_id": expid or base, "base_id": base, "arm": arm,
                    "confidence": "direct", "reason": "command references active experiment id"}
    if "opencode.exe" in (proc.get("name") or "").lower() or "opencode-pty" in (proc.get("name") or "").lower():
        return {"group": "opencode_service", "experiment_id": None, "confidence": "direct", "reason": "OpenCode runtime process"}
    # inherit from ancestor
    seen = set()
    cur = proc
    while cur and cur.get("ppid") and cur.get("ppid") in ancestor_map and (cur.get("pid") not in seen):
        seen.add(cur.get("pid"))
        cur = ancestor_map[cur["ppid"]]
        a = attribution_for_process(cur, active_experiments, {})
        if a["group"] == "main_job":
            return {**a, "confidence": "inherited", "reason": f"parent {cur.get('pid')} attributed to active experiment"}
        if a["group"] == "harness":
            return {"group": "harness", "experiment_id": None, "confidence": "inherited", "reason": f"parent {cur.get('pid')} harness path"}
    if "scrabble" in low or "mitsake" in low:
        return {"group": "uncertain", "experiment_id": None, "confidence": "low", "reason": "repository-related command not tied to active job"}
    return {"group": "other", "experiment_id": None, "confidence": "low", "reason": "not matched to main session job"}
