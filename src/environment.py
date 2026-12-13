"""Collect only allowlisted benchmark context, without machine or user names."""

import ctypes
import os
import platform
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version

import numpy as np

from .benchmark import BenchmarkConfig
from .config import ExperimentConfig


def _cpu() -> str:
    if sys.platform == "win32":
        import winreg
        try:
            path = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    return platform.processor() or "unavailable"


def _ram_gib() -> float | str:
    if sys.platform == "win32":
        kib = ctypes.c_ulonglong()
        try:
            if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(kib)):
                return kib.value / 1024**2
        except (AttributeError, OSError):
            pass
    return "unavailable"


def capture_environment(config: BenchmarkConfig | ExperimentConfig) -> dict:
    timestamp = datetime.now(timezone.utc).isoformat()
    timer = time.get_clock_info("perf_counter")
    packages = {"numpy": np.__version__}
    for name in ("pandas", "matplotlib", "streamlit", "pytest"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = "unavailable"
    return {
        "timestamp_utc": timestamp,
        "os": f"{platform.system()} {platform.release()} {platform.version()}",
        "cpu": _cpu(),
        "logical_cpus": os.cpu_count() or "unavailable",
        "installed_ram_gib": _ram_gib(),
        "python": platform.python_version(),
        "packages": packages,
        "timer": {"name": "time.perf_counter_ns", **vars(timer)},
        "configuration": asdict(config),
    }
