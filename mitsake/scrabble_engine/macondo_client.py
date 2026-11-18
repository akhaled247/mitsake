"""Subprocess clients for Macondo moves on a CGP snapshot (Lua gen or CGP bot helper)."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import tempfile
from pathlib import Path

from .macondo_move import macondo_paren_word_to_dots

_GEN_LINE = re.compile(r"^\s*(\d+):\s+(\S+)\s+(\S+)")
_GEN_TABLE = re.compile(r"GEN_TABLE_START\s*(.*?)\s*GEN_TABLE_END", re.DOTALL)
_PLAYED_RE = re.compile(r"played\s+(\S+)\s+(\S+)\s+for", re.IGNORECASE)
_COMMIT_REF = re.compile(r"^#\d+$")


def _subprocess_failure_message(result: subprocess.CompletedProcess[str], *, cwd: Path) -> str:
    """Retain actionable diagnostics when a Macondo process exits without output."""
    command = " ".join(str(part) for part in result.args)
    stdout = (result.stdout or "")[-2000:]
    stderr = (result.stderr or "")[-2000:]
    return (
        f"Macondo subprocess exited with code {result.returncode}; cwd={cwd}; "
        f"command={command!r}; stdout_tail={stdout!r}; stderr_tail={stderr!r}"
    )


def derive_macondo_bot_seed(master_seed: str, cgp: str) -> str:
    """Derive a deterministic 32-byte helper seed for one canonical CGP state."""
    try:
        master = bytes.fromhex(master_seed)
    except ValueError as exc:
        raise ValueError("MACONDO_BOT_MASTER_SEED must be 64 hexadecimal characters") from exc
    if len(master) != 32:
        raise ValueError("MACONDO_BOT_MASTER_SEED must be 64 hexadecimal characters")
    material = b"mitsake-macondo-cgp-seed-v1\0" + master + b"\0" + cgp.strip().encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def parse_gen_candidates(gen_text: str, *, limit: int = 10) -> list[str]:
    plays: list[str] = []
    for line in gen_text.splitlines():
        match = _GEN_LINE.match(line)
        if not match:
            continue
        coord, word_token = match.group(2), match.group(3)
        upper_coord = coord.upper()
        if upper_coord.startswith("(") and "EXCH" in upper_coord.upper():
            plays.append(_normalize_exchange_token(coord, word_token))
        elif upper_coord.startswith("EXCH"):
            plays.append(f"{coord} {word_token}".strip())
        elif word_token.upper() in {"PASS", "PAS"} or upper_coord in {"PASS", "PAS"}:
            plays.append("PASS")
        else:
            word = macondo_paren_word_to_dots(word_token)
            plays.append(f"{coord} {word}")
        if len(plays) >= limit:
            break
    if not plays:
        raise RuntimeError(f"no plays in macondo gen output: {gen_text[:200]!r}")
    return plays


def _normalize_exchange_token(coord: str, word_token: str) -> str:
    letters = "".join(ch for ch in f"{coord} {word_token}" if ch.isalpha())
    # Strip EXCH prefix letters from coord if present
    for prefix in ("exchange", "exch"):
        if letters.upper().startswith(prefix.upper()):
            letters = letters[len(prefix) :]
            break
    return f"EXCH {letters}"


def macondo_gen_from_cgp(
    cgp: str,
    *,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path,
    gen_limit: int = 30,
    timeout: float = 180.0,
) -> list[str]:
    """Ranked gen lines from a CGP snapshot (lexicon embedded in CGP)."""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    env["GEN_LIMIT"] = str(gen_limit)
    lua_resolved = lua_script.resolve()
    try:
        result = subprocess.run(
            [str(macondo_exe), f"script {lua_resolved.as_posix()}"],
            cwd=macondo_cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    if result.returncode != 0:
        raise RuntimeError(_subprocess_failure_message(result, cwd=macondo_cwd))
    combined = result.stdout + result.stderr
    table_match = _GEN_TABLE.search(combined)
    if not table_match:
        raise RuntimeError(f"macondo gen missing table: {combined[-1500:]}")
    return parse_gen_candidates(table_match.group(1), limit=gen_limit)


def macondo_hasty_play(
    cgp: str,
    *,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path,
    timeout: float = 180.0,
) -> list[str]:
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    try:
        result = subprocess.run(
            [str(macondo_exe), f"script {lua_script.as_posix()}"],
            cwd=macondo_cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    if result.returncode != 0:
        raise RuntimeError(_subprocess_failure_message(result, cwd=macondo_cwd))
    combined = result.stdout + result.stderr
    table_match = _GEN_TABLE.search(combined)
    if table_match:
        try:
            return parse_gen_candidates(table_match.group(1), limit=10)
        except RuntimeError:
            pass
    for line in combined.splitlines():
        if line.strip().startswith("COMMIT:"):
            payload = line.split("COMMIT:", 1)[1].strip()
            if payload and not _COMMIT_REF.match(payload):
                return _commit_payload_to_plays(payload)
        if "PLAY:" in line:
            payload = line.split("PLAY:", 1)[1].strip()
            parts = payload.split(maxsplit=1)
            if len(parts) == 2:
                coord, word = parts[0], macondo_paren_word_to_dots(parts[1])
                return [f"{coord} {word}"]
    match = _PLAYED_RE.search(combined)
    if match:
        coord, word = match.group(1), macondo_paren_word_to_dots(match.group(2))
        return [f"{coord} {word}"]
    try:
        return parse_gen_candidates(combined, limit=10)
    except RuntimeError:
        pass
    raise RuntimeError(f"macondo script missing move: {combined[-1500:]}")


def normalize_bot_short_description(desc: str) -> str:
    """Map Macondo ``move.ShortDescription`` to ``parse_macondo_play_line`` tokens."""
    text = desc.strip()
    upper = text.upper()
    if upper in {"(PASS)", "PASS"}:
        return "PASS"
    if upper.startswith("(EXCH "):
        inner = text[6:].rstrip(")")
        return f"EXCH {inner}"
    return text.strip()


def _plays_from_helper_stdout(combined: str) -> list[str]:
    for line in combined.splitlines():
        if line.strip().startswith("PLAY:"):
            payload = line.split("PLAY:", 1)[1].strip()
            return [normalize_bot_short_description(payload)]
    raise RuntimeError(f"macondo-cgp-bot missing PLAY line: {combined[-1500:]}")


def macondo_bot_play(
    cgp: str,
    *,
    bot_code: str,
    cgp_bot_exe: Path,
    macondo_data_dir: Path,
    timeout: float = 180.0,
) -> list[str]:
    """Invoke ``macondo-cgp-bot`` (BestPlay for ``bot_code`` on CGP)."""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = handle.name
    env = os.environ.copy()
    env["CGP_FILE"] = cgp_path
    env["MACONDO_BOT_CODE"] = bot_code
    env["MACONDO_DIR"] = str(macondo_data_dir)
    env["MACONDO_BOT_TIMEOUT_SEC"] = str(int(timeout))
    master_seed = env.pop("MACONDO_BOT_MASTER_SEED", None)
    if master_seed is not None:
        env["MACONDO_BOT_SEED"] = derive_macondo_bot_seed(master_seed, cgp)
    try:
        result = subprocess.run(
            [str(cgp_bot_exe)],
            cwd=macondo_data_dir,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    finally:
        Path(cgp_path).unlink(missing_ok=True)
    combined = result.stdout + result.stderr
    if result.returncode != 0:
        raise RuntimeError(_subprocess_failure_message(result, cwd=macondo_data_dir))
    return _plays_from_helper_stdout(combined)


def default_cgp_bot_exe(repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return root / ".tools" / "macondo-cgp-bot.exe"


def _commit_payload_to_plays(payload: str) -> list[str]:
    text = payload.strip()
    upper = text.upper()
    if upper in {"PASS", "PAS"} or upper.startswith("PASS "):
        return ["PASS"]
    if upper.startswith("EXCH") or upper.startswith("(EXCH"):
        return [text]
    parts = text.split(maxsplit=1)
    if len(parts) == 2:
        coord, word = parts[0], macondo_paren_word_to_dots(parts[1])
        return [f"{coord} {word}"]
    return [text]
