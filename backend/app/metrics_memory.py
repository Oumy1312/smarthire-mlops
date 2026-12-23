"""Expose la mémoire du processus sous Windows.

Le client Prometheus ne publie pas process_resident_memory_bytes sous Windows.
Linux et Azure le font déjà : ce collecteur ne s'enregistre que sous Windows,
pour ne pas doubler la métrique.
"""

import ctypes
import os
from functools import cache

from prometheus_client import REGISTRY
from prometheus_client.core import GaugeMetricFamily


class _MemoryCounters(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("PageFaultCount", ctypes.c_ulong),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def working_set_bytes() -> float:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    psapi.GetProcessMemoryInfo.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(_MemoryCounters),
        ctypes.c_ulong,
    ]
    psapi.GetProcessMemoryInfo.restype = ctypes.c_int
    counters = _MemoryCounters()
    counters.cb = ctypes.sizeof(_MemoryCounters)
    ok = psapi.GetProcessMemoryInfo(
        kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb
    )
    if not ok:
        return 0.0
    return float(counters.WorkingSetSize)


class WindowsMemoryCollector:
    def collect(self):
        yield GaugeMetricFamily(
            "process_resident_memory_bytes",
            "Mémoire résidente du processus",
            value=working_set_bytes(),
        )


@cache
def register_windows_memory() -> None:
    if os.name != "nt":
        return
    REGISTRY.register(WindowsMemoryCollector())
