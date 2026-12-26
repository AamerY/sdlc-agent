"""Conventional Commits validation."""

from __future__ import annotations

import re

_TYPES = "feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert"
_PATTERN = re.compile(rf"^({_TYPES})(\([\w\-/ ]+\))?!?: .{{1,72}}$")


def validate_commit_message(message: str) -> tuple[bool, str]:
    first_line = message.strip().splitlines()[0] if message.strip() else ""
    if _PATTERN.match(first_line):
        return True, "Valid Conventional Commits message."
    return False, (
        "Invalid commit message. Expected format: "
        "'<type>(<scope>): <description>' where type is one of "
        "feat, fix, docs, style, refactor, perf, test, build, ci, chore, revert; "
        "description up to 72 characters."
    )
