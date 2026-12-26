#!/usr/bin/env python3
"""Outacted by a Burrito — a one-line review of my own life in 2026.

The whole program is the delivery mechanism for a single sentence:
it validates that sentence against the 1-200 character gate, then
publishes it as UTF-8 entry.txt (OUTPUT_DIR, falling back to
/output) via an atomic rename, mode 0644, writing nothing into the
repository itself.
"""

import os
import tempfile
from pathlib import Path

ENTRY_LINE = (
    "A bloated 365-day sequel where the protagonist vows to cook at home, "
    "then gets outacted by a $24 burrito delivery."
)


def resolve_output_dir() -> Path:
    """Output directory from OUTPUT_DIR, defaulting to /output."""
    configured = os.environ.get("OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def render_entry() -> bytes:
    """Validate the one-liner against the gate and encode it.

    The gate accepts UTF-8 text of 1-200 characters. The review must
    stay a single line, so reject embedded newlines before writing
    anything, then append exactly one trailing newline.
    """
    if not 1 <= len(ENTRY_LINE) <= 200:
        raise ValueError(f"entry must be 1-200 chars, got {len(ENTRY_LINE)}")
    if "\n" in ENTRY_LINE or "\r" in ENTRY_LINE:
        raise ValueError("entry must be a single line")
    return (ENTRY_LINE + "\n").encode("utf-8")


def publish_atomically(output_dir: Path, payload: bytes) -> Path:
    """Write entry.txt atomically with mode 0644.

    The temporary file lives in the output directory itself (never in
    this repository), is chmodded before the rename so the visible
    file is never briefly world-writable or owner-only, and is
    removed again if anything fails before the rename.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"
    fd, tmp_name = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise
    return target


def main() -> None:
    publish_atomically(resolve_output_dir(), render_entry())


if __name__ == "__main__":
    main()
