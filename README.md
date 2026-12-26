# SDLC Agent

An AI-assisted SDLC automation tool that reviews code changes the way a careful teammate would: it analyzes a diff, scores risk, flags missing tests and risky patterns, validates commit messages, and drafts a pull-request description.

Built as a portfolio project demonstrating internal-tools and automation engineering: problem analysis, rules engine, CLI design, tests, and CI.

## Features

- **Diff analysis** — parse a unified diff (file or stdin), summarize files changed, additions and deletions per file.
- **Risk scoring** — score a change by size, sensitive paths (auth, payments, migrations, CI config), and test coverage of the change itself.
- **Review checklist** — generate a focused review checklist: missing tests, large files, TODO/FIXME left behind, debug statements, possible secrets.
- **Commit message validation** — Conventional Commits format (`feat:`, `fix:`, `chore:` …).
- **PR description draft** — generate a Markdown PR body: summary, changed areas, risk level, and test plan.
- **CI-ready** — exit code reflects risk, so it can gate a pipeline. A GitHub Actions workflow is included.

## Usage

```bash
# Analyze a diff file
python3 -m sdlc_agent analyze changes.diff

# Analyze the current git working tree
git diff | python3 -m sdlc_agent analyze -

# Draft a PR description
git diff main...HEAD | python3 -m sdlc_agent pr-description -

# Validate a commit message
python3 -m sdlc_agent check-commit "feat: add SDLC risk scoring"
```

Example output:

```
Risk: HIGH (score 72/100)
Files changed: 6  (+412 / -88)
Findings:
  - [high] Sensitive path changed: src/auth/login.py
  - [medium] No test files changed alongside source changes
  - [low] TODO left in src/api/users.py:14
```

## Design

```
sdlc_agent/
  diff_parser.py   # unified diff -> structured FileChange list
  rules.py         # risk rules and scoring
  report.py        # human-readable report + PR description rendering
  commit.py        # Conventional Commits validation
  cli.py           # argparse CLI (analyze / pr-description / check-commit)
```

The rules engine is intentionally model-agnostic: deterministic checks run first, and an LLM reviewer can be plugged in behind the same `Finding` interface to add semantic review comments.

## Tests

```bash
python3 -m unittest discover -s test -v
```

## Roadmap

- LLM-backed semantic review (pluggable provider)
- GitHub API integration: post review comments directly on a PR
- Jira integration: link changes to tickets and update status
- Dashboard: risk and review metrics across repositories
