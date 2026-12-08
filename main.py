#!/usr/bin/env python3
"""BTC Tomorrow: Sharpest Price Call Wins — make.fun entry.

A small deterministic program that writes tomorrow's BTC call to
``/output/entry.txt`` (or ``$MAKEFUN_OUTPUT_DIR/entry.txt``).

The call is built from a fixed thesis decided at build time — direction,
target, trigger level, catalyst and invalidation — and rendered from that
data by a fixed template. No network, no wall clock, no randomness, no
model calls, no environment secrets: two runs write byte-identical output,
so the replay matches the live run.

The thesis (9 December 2026, the day after this entry was built):
  * Direction: long. BTC pushes through $50,000.
  * Catalyst: the FOMC decision — the expected 25bp cut with dovish
    guidance pulls the dollar lower and forces shorts to cover once
    $49,000 breaks.
  * Invalidation: a daily close below $47,500 kills the call.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Gate: /output/entry.txt must be UTF-8 text of 1 to 400 characters.
MAX_CHARS = 400

# --- The thesis, fixed at build time -------------------------------------
# Levels are anchored on BTC trading in the high-$48,000s on 8 December
# 2026 (the field's own entries cluster around $48,800), so a $50,000
# target is a committed ~2.5% push, not a round-number guess, and $47,500
# sits below the last defence buyers held.

THESIS = {
    "asset": "BTC",
    "day": "Tomorrow, 9 December",
    "direction": "pushes through",
    "target": "$50,000",
    "trigger": "$49,000",
    "catalyst": "the FOMC delivers the expected 25bp cut with dovish guidance",
    "mechanism": "pulling the dollar lower and forcing shorts to cover above $49,000",
    "invalidation": "a daily close below $47,500",
}


def render_call(thesis: dict[str, str]) -> str:
    """Compose the two-sentence call from the thesis data."""
    first = (
        f"{thesis['day']}, {thesis['asset']} {thesis['direction']} "
        f"{thesis['target']} as {thesis['catalyst']}, "
        f"{thesis['mechanism']}."
    )
    second = f"The call is dead on {thesis['invalidation']}."
    return f"{first} {second}"


def validate_call(text: str) -> None:
    """Enforce the competition gate before writing anything."""
    if not text or not text.strip():
        raise ValueError("call is empty")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"call is {len(text)} chars, gate allows 1-{MAX_CHARS}")
    sentences = [s for s in text.split(".") if s.strip()]
    if len(sentences) not in (1, 2):
        raise ValueError(f"call has {len(sentences)} sentences, need 1-2")
    for required in ("BTC", "Tomorrow", "$50,000", "$47,500", "FOMC"):
        if required not in text:
            raise ValueError(f"call is missing required element: {required}")


def output_path() -> Path:
    """Where the entry goes: $MAKEFUN_OUTPUT_DIR, --out, or /output."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if len(sys.argv) > 2 and sys.argv[1] == "--out":
        return Path(sys.argv[2]) / "entry.txt"
    if env_dir:
        return Path(env_dir) / "entry.txt"
    return Path("/output/entry.txt")


def main() -> int:
    call = render_call(THESIS)
    validate_call(call)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(call, encoding="utf-8")
    print(call)
    print(f"({len(call)} chars -> {path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
