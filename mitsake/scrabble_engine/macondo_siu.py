"""Persistent client for Macondo's line-based SIU engine protocol."""

from __future__ import annotations

import queue
import subprocess
import threading
import time
from dataclasses import dataclass
import math
from pathlib import Path
from typing import Callable, Sequence

DEFAULT_EXTERNAL_STOP_RESERVE_MS = 20.0
DEFAULT_EXTERNAL_STOP_GRACE_MS = 100.0


class SiuProtocolError(RuntimeError):
    """The engine started but did not follow the expected SIU exchange."""


@dataclass(frozen=True, slots=True)
class SiuSearchResult:
    bestmove: str
    lines: tuple[str, ...]
    elapsed_ms: float
    stop_requested: bool = False


@dataclass(frozen=True, slots=True)
class SiuAutoOptions:
    """Validated explicit parameters for Macondo's `go auto` profile."""

    infer_budget: int = 0
    candidates: int = 100
    stop_condition: int = 99
    cap: int = 1000
    best_cap: int = 10000
    cycle: bool = True
    leaves: bool = True
    leaf_bag: int = 2
    leaf_plies: int = 2

    def command_suffix(self) -> str:
        if self.infer_budget < 0 or self.candidates < 1:
            raise ValueError("auto inference budget must be nonnegative and candidates positive")
        if not 1 <= self.stop_condition <= 100:
            raise ValueError("auto stop_condition must be in [1, 100]")
        if self.cap < 1 or self.best_cap < 1:
            raise ValueError("auto rollout caps must be positive")
        if self.leaf_bag < 0 or self.leaf_plies < 0:
            raise ValueError("auto leaf limits must be nonnegative")
        return " ".join(
            (
                f"inferbudget {self.infer_budget}",
                f"candidates {self.candidates}",
                f"stopcondition {self.stop_condition}",
                f"cap {self.cap}",
                f"bestcap {self.best_cap}",
                f"cycle {int(self.cycle)}",
                f"leaves {int(self.leaves)}",
                f"leafbag {self.leaf_bag}",
                f"leafplies {self.leaf_plies}",
            )
        )


class MacondoSiuClient:
    """Keep one SIU engine process alive across positions in a game.

    ``command`` may be a path to the executable or a complete command sequence
    (the latter is useful for protocol fixtures). Data and model paths are
    always explicit; this client never installs assets or contacts a service.
    """

    def __init__(
        self,
        command: str | Path | Sequence[str],
        *,
        data_path: str | Path,
        lexicon: str = "NWL23",
        letter_distribution: str = "english",
        threads: int = 1,
        model: str | Path | None = None,
        onnx_runtime_lib: str | Path | None = None,
        onnx_threads: int = 1,
        startup_timeout: float = 30.0,
    ) -> None:
        if threads < 1:
            raise ValueError("threads must be positive")
        if onnx_threads < 1:
            raise ValueError("onnx_threads must be positive")
        if isinstance(command, (str, Path)):
            argv = [str(command)]
        else:
            argv = [str(part) for part in command]
        if not argv:
            raise ValueError("engine command cannot be empty")

        self._lines: queue.Queue[str | None] = queue.Queue()
        self._write_lock = threading.Lock()
        self._closed = False
        self._process = subprocess.Popen(
            argv,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        if self._process.stdin is None or self._process.stdout is None:
            self._process.kill()
            raise SiuProtocolError("failed to open SIU engine pipes")
        threading.Thread(target=self._pump_stdout, name="macondo-siu-reader", daemon=True).start()

        try:
            self._send("siu")
            hello = self._read_until(lambda line: line == "siuok", startup_timeout)
            self.engine_name = self._handshake_value(hello, "id name ")
            self.protocol = self._handshake_value(hello, "id protocol ")
            self.capabilities = self._handshake_value(hello, "capability ").split()
            if self.protocol != "siu 0.3":
                raise SiuProtocolError(f"unsupported SIU protocol: {self.protocol!r}")
            if "auto" not in self.capabilities:
                raise SiuProtocolError("engine does not support SIU auto search")

            options = [
                ("DataPath", str(data_path)),
                ("Lexicon", lexicon),
                ("LetterDistribution", letter_distribution),
                ("Threads", str(threads)),
                ("OnnxThreads", str(onnx_threads)),
            ]
            if model is not None:
                options.append(("Model", str(model)))
            if onnx_runtime_lib is not None:
                options.append(("OnnxRuntimeLib", str(onnx_runtime_lib)))
            for name, value in options:
                if any(c in value for c in "\r\n"):
                    raise ValueError(f"newline in SIU option {name}")
                self._send(f"setoption name {name} value {value}")
            self._send("isready")
            self._read_until(lambda line: line == "readyok", startup_timeout)
        except Exception:
            self.close()
            raise

    @staticmethod
    def _handshake_value(lines: list[str], prefix: str) -> str:
        for line in lines:
            if line.startswith(prefix):
                return line[len(prefix) :]
        raise SiuProtocolError(f"missing handshake field {prefix.strip()!r}")

    def _pump_stdout(self) -> None:
        assert self._process.stdout is not None
        try:
            for line in self._process.stdout:
                self._lines.put(line.rstrip("\r\n"))
        finally:
            self._lines.put(None)

    def _send(self, line: str) -> None:
        if self._closed or self._process.poll() is not None:
            raise SiuProtocolError("SIU engine is not running")
        if "\n" in line or "\r" in line:
            raise ValueError("SIU commands must occupy one line")
        assert self._process.stdin is not None
        with self._write_lock:
            self._process.stdin.write(line + "\n")
            self._process.stdin.flush()

    def _read_until(
        self,
        predicate: Callable[[str], bool],
        timeout: float,
        *,
        on_final: Callable[[], None] | None = None,
    ) -> list[str]:
        lines: list[str] = []
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("timed out waiting for SIU engine")
            try:
                line = self._lines.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError("timed out waiting for SIU engine") from exc
            if line is None:
                raise SiuProtocolError(
                    f"SIU engine exited with status {self._process.poll()}"
                )
            lines.append(line)
            if predicate(line):
                if on_final is not None:
                    on_final()
                return lines

    def search(
        self,
        cgp: str,
        *,
        mode: str = "auto",
        movetime_ms: int,
        seed: int | None = None,
        timeout: float | None = None,
        hard_deadline_at: float | None = None,
        stop_reserve_ms: float = DEFAULT_EXTERNAL_STOP_RESERVE_MS,
        stop_grace_ms: float = DEFAULT_EXTERNAL_STOP_GRACE_MS,
        auto_options: SiuAutoOptions | None = None,
    ) -> SiuSearchResult:
        if mode not in {"gen", "sim", "infer", "endgame", "peg", "auto"}:
            raise ValueError(f"unsupported SIU mode: {mode}")
        if auto_options is not None and mode != "auto":
            raise ValueError("auto_options are valid only for mode='auto'")
        if movetime_ms < 1:
            raise ValueError("movetime_ms must be positive")
        if hard_deadline_at is not None and not math.isfinite(hard_deadline_at):
            raise ValueError("hard_deadline_at must be finite")
        if not math.isfinite(stop_reserve_ms) or stop_reserve_ms < 0:
            raise ValueError("stop_reserve_ms must be finite and nonnegative")
        if not math.isfinite(stop_grace_ms) or stop_grace_ms < 0:
            raise ValueError("stop_grace_ms must be finite and nonnegative")
        if seed is not None and not 0 <= seed < (1 << 64):
            raise ValueError("seed must fit an unsigned 64-bit integer")
        if any(c in cgp for c in "\r\n"):
            raise ValueError("CGP position must occupy one line")
        if "stream" not in self.capabilities:
            raise SiuProtocolError("engine lacks streaming search support")

        self._send(f"position cgp {cgp}")
        started = time.perf_counter_ns()
        command = f"go {mode} movetime {movetime_ms}"
        if auto_options is not None:
            command += " " + auto_options.command_suffix()
        if seed is not None:
            command += f" seed {seed}"
        stop_requested = threading.Event()
        search_finished = threading.Event()
        stop_lock = threading.Lock()
        stop_errors: list[BaseException] = []

        def send_deadline_stop() -> None:
            with stop_lock:
                if search_finished.is_set():
                    return
                try:
                    self._send("stop")
                    stop_requested.set()
                except BaseException as exc:
                    stop_errors.append(exc)

        def mark_finished() -> None:
            with stop_lock:
                search_finished.set()

        timer: threading.Timer | None = None
        self._send(command)
        now = time.perf_counter()
        read_timeout = timeout if timeout is not None else movetime_ms / 1000 + 10.0
        if hard_deadline_at is not None:
            stop_delay = max(
                0.0,
                hard_deadline_at - now - stop_reserve_ms / 1000.0,
            )
            timer = threading.Timer(stop_delay, send_deadline_stop)
            timer.daemon = True
            timer.start()
            hard_read_timeout = max(
                0.05,
                hard_deadline_at - now + stop_grace_ms / 1000.0,
            )
            read_timeout = min(read_timeout, hard_read_timeout)
        try:
            lines = self._read_until(
                lambda line: line.startswith("bestmove "),
                read_timeout,
                on_final=mark_finished,
            )
        finally:
            mark_finished()
            if timer is not None:
                timer.cancel()
        if stop_errors:
            raise SiuProtocolError("failed to send SIU deadline stop") from stop_errors[0]
        errors = [line for line in lines if line.startswith("info string error ")]
        if errors:
            raise SiuProtocolError("; ".join(errors))
        bestmove = next(line[len("bestmove ") :] for line in lines if line.startswith("bestmove "))
        if not bestmove or bestmove == "none":
            raise SiuProtocolError("SIU engine returned no move")
        return SiuSearchResult(
            bestmove=bestmove,
            lines=tuple(lines),
            elapsed_ms=(time.perf_counter_ns() - started) / 1_000_000.0,
            stop_requested=stop_requested.is_set(),
        )

    def prepare_position(self, cgp: str, *, timeout: float | None = None) -> tuple[str, ...]:
        """Load position data before a match clock starts, without searching."""
        if any(c in cgp for c in "\r\n"):
            raise ValueError("CGP position must occupy one line")
        self._send(f"position cgp {cgp}")
        self._send("isready")
        lines = self._read_until(
            lambda line: line == "readyok",
            timeout if timeout is not None else 30.0,
        )
        errors = [line for line in lines if line.startswith("info string error ")]
        if errors:
            raise SiuProtocolError("; ".join(errors))
        return tuple(lines)

    def close(self, timeout: float = 2.0) -> None:
        if self._closed:
            return
        self._closed = True
        if self._process.poll() is None:
            try:
                assert self._process.stdin is not None
                self._process.stdin.write("quit\n")
                self._process.stdin.flush()
            except (BrokenPipeError, OSError):
                pass
            try:
                self._process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                self._process.kill()
                self._process.wait()
        for stream in (self._process.stdin, self._process.stdout):
            if stream is not None:
                stream.close()

    def __enter__(self) -> MacondoSiuClient:
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:  # noqa: ANN001
        self.close()
