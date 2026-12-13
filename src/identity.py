"""Run identity is attached at completion and never generated during export."""

import hashlib
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

SCHEMA = "1.0"


@dataclass(frozen=True)
class Identity:
    experiment_id: str
    experiment_type: str
    source: str
    completed_utc: str | None
    revision: str | None
    schema_version: str = SCHEMA


def completed(kind: str) -> Identity:
    timestamp = datetime.now(timezone.utc).isoformat()
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "--verify", "HEAD"], cwd=Path(__file__).resolve().parents[1],
            stderr=subprocess.DEVNULL, timeout=2, text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        revision = None
    return Identity(str(uuid4()), kind, "live", timestamp, revision)


def published(records) -> Identity:
    # The Phase 02 clock was read at startup only. Never invent a completion time.
    key = hashlib.sha256(repr(records).encode()).hexdigest()
    return Identity(str(uuid5(NAMESPACE_URL, "detector/phase02/" + key)),
                    "benchmark", "published", None, "09307df")
