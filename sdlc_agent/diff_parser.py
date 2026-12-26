"""Parse a unified diff into structured file changes."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_DIFF_HEADER = re.compile(r"^diff --git a/(.+?) b/(.+)$")
_HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


@dataclass
class FileChange:
    path: str
    additions: int = 0
    deletions: int = 0
    added_lines: list[tuple[int, str]] = field(default_factory=list)

    @property
    def is_test(self) -> bool:
        p = self.path.lower()
        return (
            "/test" in p
            or p.startswith("test")
            or "_test." in p
            or ".test." in p
            or ".spec." in p
        )


def parse_diff(text: str) -> list[FileChange]:
    """Parse unified diff text into a list of FileChange objects."""
    changes: list[FileChange] = []
    current: FileChange | None = None
    new_line_no = 0

    for line in text.splitlines():
        header = _DIFF_HEADER.match(line)
        if header:
            current = FileChange(path=header.group(2))
            changes.append(current)
            continue
        if current is None:
            continue
        hunk = _HUNK_HEADER.match(line)
        if hunk:
            new_line_no = int(hunk.group(1))
            continue
        if line.startswith("+") and not line.startswith("+++"):
            current.additions += 1
            current.added_lines.append((new_line_no, line[1:]))
            new_line_no += 1
        elif line.startswith("-") and not line.startswith("---"):
            current.deletions += 1
        elif line.startswith(" "):
            new_line_no += 1

    return changes
