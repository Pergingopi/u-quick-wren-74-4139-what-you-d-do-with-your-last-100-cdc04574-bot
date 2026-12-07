#!/usr/bin/env python3
"""Entry program for make.fun: What You'd Do With Your Last $100.

One line, at most 280 characters, saying exactly what the last $100
is spent on and why -- $48 of groceries, a $32 bike repair, $20 cash
for Mom -- because bills can wait a day but an empty fridge and a
broken bike cannot.

Usage::

    python3 main.py [output-dir]

With no argument the program writes to ``/output``, the directory
the grading sandbox mounts. The entry is published atomically: a
scratch file is created next to the destination, given mode 0644,
and renamed over ``entry.txt``. The output directory is created
when missing and is never deleted; only the file inside it changes.
"""

import sys
import tempfile
from pathlib import Path

ENTRY_LINE = (
    "My last $100: $48 of groceries so the fridge isn't empty, "
    "$32 to fix the bike that gets me to work, and $20 cash in Mom's "
    "hand \u2014 because bills can wait a day, but an empty fridge "
    "and a broken bike can't."
)

LIMIT = 280
ARTIFACT = "entry.txt"
DEFAULT_DIR = "/output"
SCRATCH_PREFIX = ".entry-"


class GateError(Exception):
    """Raised when the entry line breaks the competition gate."""


class EntryPublisher:
    """Gate an entry line and publish it as entry.txt."""

    def __init__(self, line: str, out_dir: str) -> None:
        self.line = line
        self.out_dir = Path(out_dir)

    def validate(self) -> None:
        """Fail unless the line passes the 1-280 character gate."""
        text = self.line
        if not text.strip():
            raise GateError("entry is empty or only whitespace")
        if len(text) > LIMIT:
            raise GateError(
                f"entry is {len(text)} characters, limit is {LIMIT}"
            )
        if any(ch in text for ch in ("\n", "\r")):
            raise GateError("entry must fit on one line")

    def destination(self) -> Path:
        return self.out_dir / ARTIFACT

    def publish(self) -> Path:
        """Write the line atomically and return the written path."""
        self.validate()
        self.out_dir.mkdir(parents=True, exist_ok=True)
        target = self.destination()
        scratch = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            prefix=SCRATCH_PREFIX,
            dir=str(self.out_dir),
            delete=False,
        )
        try:
            scratch.write(self.line)
            scratch.close()
            Path(scratch.name).chmod(0o644)
            Path(scratch.name).replace(target)
        except BaseException:
            scratch.close()
            Path(scratch.name).unlink(missing_ok=True)
            raise
        return target


def run(argv: list[str]) -> int:
    out_dir = argv[0] if argv else DEFAULT_DIR
    publisher = EntryPublisher(ENTRY_LINE, out_dir)
    try:
        written = publisher.publish()
    except GateError as exc:
        print(f"gate failed: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(ENTRY_LINE)} characters to {written}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
