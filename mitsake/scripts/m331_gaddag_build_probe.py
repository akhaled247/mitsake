"""Build full NWL23 experimental GADDAG and report native index size/time."""
from __future__ import annotations

import json
import time
import ctypes
from ctypes import wintypes

import scrabble_native

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

lexicon = get_cached_lexicon(default_lexicon_path())
started = time.perf_counter()
nodes = scrabble_native.init_gaddag_from_words(sorted(lexicon.words))
class ProcessMemoryCounters(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
        ("PrivateUsage", ctypes.c_size_t),
    ]

counters = ProcessMemoryCounters()
counters.cb = ctypes.sizeof(counters)
psapi = ctypes.WinDLL("Psapi.dll")
kernel32 = ctypes.WinDLL("Kernel32.dll")
kernel32.GetCurrentProcess.restype = wintypes.HANDLE
psapi.GetProcessMemoryInfo.argtypes = [
    wintypes.HANDLE, ctypes.POINTER(ProcessMemoryCounters), wintypes.DWORD
]
psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
ok = psapi.GetProcessMemoryInfo(
    kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb
)
if not ok:
    raise ctypes.WinError()
print(json.dumps({
    "words": len(lexicon.words),
    "nodes": nodes,
    "node_bytes": nodes * 8,
    "build_seconds": time.perf_counter() - started,
    "peak_working_set_bytes": counters.PeakWorkingSetSize,
    "peak_private_bytes": counters.PeakPagefileUsage,
}))
