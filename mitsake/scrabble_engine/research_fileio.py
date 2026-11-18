"""Sharing-aware reads and bounded atomic writes for research state files."""
from __future__ import annotations

import ctypes
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Callable


def read_shared_bytes(path: Path) -> bytes:
    """Read a snapshot with Win32 read/write/delete sharing requested.

    Empirical tests show this does not make concurrent ``os.replace`` safe on
    the current Windows setup; callers must not use it to poll a live manifest.
    """
    if os.name != "nt":
        return path.read_bytes()
    import msvcrt
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel32.CreateFileW
    create_file.argtypes = (
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    )
    create_file.restype = wintypes.HANDLE
    handle = create_file(
        str(path), 0x80000000, 0x00000001 | 0x00000002 | 0x00000004,
        None, 3, 0x80, None,
    )  # GENERIC_READ; share read/write/delete; OPEN_EXISTING
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    with os.fdopen(fd, "rb") as stream:
        return stream.read()


def read_json_shared(path: Path) -> dict:
    return json.loads(read_shared_bytes(path).decode("utf-8"))


def atomic_replace_with_retry(
    source: Path,
    destination: Path,
    *,
    attempts: int = 4,
    initial_delay_seconds: float = 0.05,
    replace: Callable[[str | os.PathLike[str], str | os.PathLike[str]], None] | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    """Retry brief Windows sharing/access denials with a bounded backoff."""
    if attempts < 1 or initial_delay_seconds < 0:
        raise ValueError("attempts must be positive and delay nonnegative")
    operation = os.replace if replace is None else replace
    for attempt in range(attempts):
        try:
            operation(source, destination)
            return
        except PermissionError:
            if attempt + 1 == attempts:
                raise
            sleep(initial_delay_seconds * (2**attempt))


def atomic_write_json(
    path: Path,
    value: dict,
    *,
    attempts: int = 4,
    initial_delay_seconds: float = 0.05,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as stream:
            temp = Path(stream.name)
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        atomic_replace_with_retry(
            temp, path, attempts=attempts,
            initial_delay_seconds=initial_delay_seconds,
        )
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
