#!/usr/bin/env python3
"""Deterministic Conventional Commits, attribution, and staged-content policy checks.

No third-party dependencies. Intended for local Git hooks and tests.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

APPROVED_TYPES = (
    "feat",
    "fix",
    "perf",
    "refactor",
    "test",
    "docs",
    "build",
    "ci",
    "chore",
    "style",
    "revert",
    "research",
)

SUBJECT_RE = re.compile(
    r"^(?P<type>[a-z][a-z0-9]*)(?:\((?P<scope>[a-z0-9][a-z0-9._/-]*)\))?(?P<breaking>!)?: (?P<description>\S.*)$"
)

# Attribution aliases are only matched in attribution contexts or trailers, not as
# arbitrary technical words in a normal commit body.
AI_ALIAS_PATTERN = (
    r"(?:ai|a\.i\.|artificial\s+intelligence|assistant|ai\s+assistant|"
    r"chatgpt|openai|claude(?:\s+code)?|anthropic|deepseek|cursor(?:[\s-]+ai)?|"
    r"codex|opencode|copilot|github\s+copilot|gemini|bard|llm|"
    r"large\s+language\s+model|language\s+model|gpt(?:-[0-9a-z.]+)?|bot|agent|"
    r"automated\s+assistant|model|chat\s+model)"
)
AI_ALIAS_RE = re.compile(
    r"(?<![a-z0-9])(?:" + AI_ALIAS_PATTERN + r")(?![a-z0-9])", re.IGNORECASE
)
COAUTHOR_RE = re.compile(r"co[\s_-]*authored(?:[\s_-]*by)?", re.IGNORECASE)

TRAILER_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9 _-]{0,48})\s*:\s*(.*)$")
ATTRIBUTION_TRAILER_KEYS = {
    "signed-off-by",
    "reviewed-by",
    "generated-by",
    "assisted-by",
    "authored-by",
    "committed-by",
    "created-by",
    "made-by",
    "written-by",
    "built-by",
    "powered-by",
    "contributed-by",
    "approved-by",
    "acknowledged-by",
    "auto-generated-by",
    "contributors",
    "thank-you",
    "thanks",
    "acknowledgments",
    "acknowledgements",
}
ATTRIBUTION_VERB_RE = re.compile(
    r"\b(?:generated|created|written|authored|assisted|built|powered|made)\s+"
    r"(?:with|by|using)\s+.{0,120}?" + AI_ALIAS_PATTERN + r"\b",
    re.IGNORECASE,
)
ATTRIBUTION_AI_ROLE_RE = re.compile(
    r"\b(?:ai|llm|language\s+model|model|bot|assistant)\s+"
    r"(?:assistant|co[- ]?author|contributor|generated|written|authored|created)\b",
    re.IGNORECASE,
)
ATTRIBUTION_PHRASE_RE = re.compile(
    r"\b(?:generated|created|written|authored|assisted|built|powered|made)\s+"
    r"(?:with|by|using)\s+(?:an?\s+)?(?:ai|llm|model|assistant|bot|agent)\b",
    re.IGNORECASE,
)

MAX_STAGED_BYTES = 10 * 1024 * 1024

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private key header", re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    (
        "GitHub token",
        re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    ),
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    (
        "hard-coded credential assignment",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|"
            r"client[_-]?secret|password)\b\s*[:=]\s*[\"']?"
            r"[A-Za-z0-9_\-./+]{24,}[\"']?"
        ),
    ),
)

SECRET_PATH_RE = re.compile(
    r"(^|/)("
    r"\.env(?:\..+)?|"
    r"id_rsa|id_dsa|id_ecdsa|id_ed25519|"
    r"credentials\.json|"
    r"secrets?\.(?:json|ya?ml|toml|ini|cfg)|"
    r".*\.(?:pem|key|p12|pfx|jks|klv2|kwg|kww)"
    r")$",
    re.IGNORECASE,
)
ALLOWED_ENV_TEMPLATES = re.compile(r"(^|/)\.env\.(?:example|sample|template)$", re.IGNORECASE)
RESTRICTED_LEXICON_PATH_RE = re.compile(
    r"(^|/)lexicons/(?:nwl23[^/]*|.*\.(?:klv2|kwg|kww))$", re.IGNORECASE
)


def _normalise_text(text: str) -> str:
    normalised = unicodedata.normalize("NFKC", text)
    normalised = normalised.lstrip("\ufeff")
    return normalised.replace("\r\n", "\n").replace("\r", "\n")


def _clean_message(message: str) -> list[str]:
    lines: list[str] = []
    for line in _normalise_text(message).split("\n"):
        stripped = line.strip()
        if stripped == "# ------------------------ >8 ------------------------":
            break
        if line.lstrip().startswith("#"):
            continue
        lines.append(line)
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def validate_subject(subject: str, *, label: str = "commit subject") -> list[str]:
    errors: list[str] = []
    if not subject:
        return [f"{label}: missing subject line"]
    if "\n" in subject or "\r" in subject:
        return [f"{label}: subject must be a single line"]
    if subject != subject.strip():
        errors.append(f"{label}: subject must not have leading or trailing whitespace")
    match = SUBJECT_RE.fullmatch(subject)
    if not match:
        return errors + [
            f"{label}: must match '<type>(<scope>): <description>' with lowercase type/scope"
        ]
    commit_type = match.group("type")
    if commit_type not in APPROVED_TYPES:
        errors.append(
            f"{label}: type '{commit_type}' is not approved; use one of {', '.join(APPROVED_TYPES)}"
        )
    scope = match.group("scope")
    if scope is not None and not re.fullmatch(r"[a-z0-9][a-z0-9._/-]*", scope):
        errors.append(f"{label}: scope '{scope}' must be lowercase")
    description = match.group("description").strip()
    if not description:
        errors.append(f"{label}: description is empty")
    return errors


def validate_attribution(text: str, *, label: str = "commit message") -> list[str]:
    errors: list[str] = []
    normalised = _normalise_text(text)
    for raw_line in normalised.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        if COAUTHOR_RE.search(line):
            errors.append(
                f"{label}: prohibited co-authorship attribution is not allowed: '{line[:120]}'"
            )
            continue
        trailer = TRAILER_RE.match(line)
        if trailer:
            key = re.sub(r"[\s_]+", "-", trailer.group(1).strip().lower())
            key = re.sub(r"-+", "-", key)
            value = trailer.group(2).strip()
            if key in ATTRIBUTION_TRAILER_KEYS and AI_ALIAS_RE.search(value):
                errors.append(
                    f"{label}: prohibited AI/assistant attribution trailer '{trailer.group(1).strip()}'"
                )
                continue
            if key == "co-authored-by":
                errors.append(f"{label}: prohibited co-authorship trailer")
                continue
        if (
            ATTRIBUTION_VERB_RE.search(line)
            or ATTRIBUTION_AI_ROLE_RE.search(line)
            or ATTRIBUTION_PHRASE_RE.search(line)
        ):
            errors.append(
                f"{label}: prohibited AI/assistant attribution phrase: '{line[:120]}'"
            )
    return _dedupe(errors)


def validate_commit_message(message: str) -> list[str]:
    lines = _clean_message(message)
    if not lines:
        return ["commit message is empty"]
    subject = lines[0]
    errors = validate_subject(subject)
    errors.extend(validate_attribution("\n".join(lines)))
    return _dedupe(errors)


def validate_pr_title(title: str) -> list[str]:
    clean = _normalise_text(title).strip()
    errors = validate_subject(clean, label="pull request title")
    errors.extend(validate_attribution(clean, label="pull request title"))
    return _dedupe(errors)


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def _decode(data: bytes) -> str:
    return data.decode("utf-8", errors="replace")


def _path_is_restricted(path: str) -> str | None:
    posix = path.replace("\\", "/")
    if ALLOWED_ENV_TEMPLATES.search(posix):
        return None
    if SECRET_PATH_RE.search(posix):
        return "sensitive/secret file path"
    if RESTRICTED_LEXICON_PATH_RE.search(posix):
        return "restricted lexicon asset path"
    return None


def _scan_patch_for_secrets(patch_text: str, *, error_prefix: str) -> list[str]:
    errors: list[str] = []
    current_path = "<unknown>"
    for raw in patch_text.split("\n"):
        if raw.startswith("+++ b/"):
            current_path = raw[6:]
            continue
        if raw.startswith("+++ "):
            continue
        if not raw.startswith("+") or raw.startswith("+++"):
            continue
        added = raw[1:]
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(added):
                errors.append(
                    f"{error_prefix} file '{current_path}': possible {label} in added content"
                )
    return errors


def validate_staged(repo: Path) -> list[str]:
    errors: list[str] = []
    listed = _git(repo, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    if listed.returncode != 0:
        return [f"git diff --cached failed: {_decode(listed.stderr).strip()}"]
    paths = [p for p in _decode(listed.stdout).split("\0") if p]
    for path in paths:
        reason = _path_is_restricted(path)
        if reason:
            errors.append(f"staged file '{path}': {reason}")
        size_proc = _git(repo, "cat-file", "-s", f":{path}")
        if size_proc.returncode == 0:
            try:
                size = int(_decode(size_proc.stdout).strip())
            except ValueError:
                size = 0
            if size > MAX_STAGED_BYTES:
                errors.append(
                    f"staged file '{path}': {size} bytes exceeds limit {MAX_STAGED_BYTES}"
                )

    diff = _git(
        repo,
        "diff",
        "--cached",
        "--no-ext-diff",
        "--no-color",
        "--unified=0",
        "--diff-filter=ACMR",
    )
    if diff.returncode != 0:
        errors.append(f"git diff --cached failed: {_decode(diff.stderr).strip()}")
        return _dedupe(errors)
    errors.extend(_scan_patch_for_secrets(_decode(diff.stdout), error_prefix="staged"))
    return _dedupe(errors)


def validate_commits(repo: Path, commits: list[str]) -> list[str]:
    """Validate existing commits for push/audit (read-only).

    Checks Conventional Commits + attribution rules on every commit message,
    and checks each commit's added/modified paths/content for restricted
    assets, secret patterns, and oversized blobs.
    """
    errors: list[str] = []
    for sha in commits:
        short = sha[:12]
        msg_proc = _git(repo, "show", "-s", "--format=%B", sha)
        if msg_proc.returncode != 0:
            errors.append(f"commit {short}: cannot read message: {_decode(msg_proc.stderr).strip()}")
            continue
        for err in validate_commit_message(_decode(msg_proc.stdout)):
            errors.append(f"commit {short}: {err}")
        names_proc = _git(
            repo, "diff-tree", "--no-commit-id", "--root", "-r", "--name-only",
            "--diff-filter=ACMR", "-z", sha,
        )
        if names_proc.returncode != 0:
            errors.append(f"commit {short}: cannot list changed paths: {_decode(names_proc.stderr).strip()}")
            continue
        paths = sorted({p for p in _decode(names_proc.stdout).split("\0") if p})
        for path in paths:
            reason = _path_is_restricted(path)
            if reason:
                errors.append(f"commit {short} adds/modifies '{path}': {reason}")
            size_proc = _git(repo, "cat-file", "-s", f"{sha}:{path}")
            if size_proc.returncode == 0:
                try:
                    size = int(_decode(size_proc.stdout).strip())
                except ValueError:
                    size = 0
                if size > MAX_STAGED_BYTES:
                    errors.append(
                        f"commit {short} file '{path}': {size} bytes exceeds limit {MAX_STAGED_BYTES}"
                    )
        patch_proc = _git(
            repo, "diff-tree", "--no-commit-id", "--root", "-m", "-p",
            "--no-ext-diff", "--no-color", "--unified=0", "--diff-filter=ACMR", sha,
        )
        if patch_proc.returncode == 0:
            errors.extend(
                _scan_patch_for_secrets(_decode(patch_proc.stdout), error_prefix=f"commit {short}")
            )
    return _dedupe(errors)


def validate_commit_range(repo: Path, base: str, head: str) -> list[str]:
    rev = _git(repo, "rev-list", "--reverse", f"{base}..{head}")
    if rev.returncode != 0:
        return [f"git rev-list {base}..{head} failed: {_decode(rev.stderr).strip()}"]
    commits = [c.strip() for c in _decode(rev.stdout).splitlines() if c.strip()]
    return validate_commits(repo, commits)


def _print_errors(errors: list[str], *, ok_message: str) -> int:
    if errors:
        print("version-control policy violations:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(ok_message)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    commit_parser = sub.add_parser("validate-commit-msg")
    commit_source = commit_parser.add_mutually_exclusive_group(required=True)
    commit_source.add_argument("--file", type=Path)
    commit_source.add_argument("--message")

    title_parser = sub.add_parser("validate-pr-title")
    title_source = title_parser.add_mutually_exclusive_group(required=True)
    title_source.add_argument("--file", type=Path)
    title_source.add_argument("--title")

    staged_parser = sub.add_parser("validate-staged")
    staged_parser.add_argument("--repo", type=Path, default=Path("."))

    range_parser = sub.add_parser("validate-commit-range")
    range_parser.add_argument("--repo", type=Path, default=Path("."))
    range_parser.add_argument("--base", required=True)
    range_parser.add_argument("--head", default="HEAD")

    args = parser.parse_args(argv)
    if args.command == "validate-commit-msg":
        if args.file is not None:
            text = args.file.read_text(encoding="utf-8", errors="replace")
        else:
            text = args.message
        return _print_errors(
            validate_commit_message(text), ok_message="version-control policy: commit message ok"
        )
    if args.command == "validate-pr-title":
        if args.file is not None:
            text = args.file.read_text(encoding="utf-8", errors="replace")
        else:
            text = args.title
        return _print_errors(
            validate_pr_title(text), ok_message="version-control policy: pull request title ok"
        )
    if args.command == "validate-commit-range":
        errors = validate_commit_range(args.repo, args.base, args.head)
        return _print_errors(errors, ok_message="version-control policy: commit range ok")
    errors = validate_staged(args.repo)
    return _print_errors(errors, ok_message="version-control policy: staged content ok")


if __name__ == "__main__":
    raise SystemExit(main())
