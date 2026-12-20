---
name: run-tests
description: How to run the pytest suite, interpret failures, and report minimal results to the shared message board. Use when verifying code, establishing a baseline, or confirming a fix.
---

# Run Tests

The repo is a Python project with `pytest` configured in `pyproject.toml`
(`testpaths = ["tests"]`, `test_*.py`).

## Commands

```bash
# Full suite (preferred baseline)
python -m pytest -q

# Single file / test
python -m pytest -q tests/test_clean.py
python -m pytest -q "tests/test_clean.py::test_dedup"

# If pytest missing from PATH
.venv/bin/python -m pytest -q     # linux/mac
.venv/Scripts/python -m pytest -q  # windows
uv run pytest -q                  # if uv is set up
```

## Capturing the tree hash (always, before running)

Record the state this run verifies, for the `TEST` entry's `tree_hash` (see
`message-board` skill):

```bash
git rev-parse HEAD                        # clean tree
git status --short | sha256sum            # dirty tree -> prefix the hash with "dirty-"
```

## Interpreting output

- The final summary line is the source of truth: `25 passed` or
  `2 failed, 23 passed`.
- For each failure, capture ONLY the assertion and the 1–2 lines that explain
  it (file:line + the `assert`/exception). Do not paste the whole traceback.
- Record the exact failing test identifiers (e.g.
  `tests/test_clean.py::test_dedup`) so the debugger can target them without
  re-running.

## Reporting to the board

Post a `TEST` entry to `.kilo/board/BOARD.md` (see `message-board` skill):

```markdown
## [MSG-NNN] pytest baseline
- Type: TEST
- From: tester
- To: orchestrator
- Status: DONE
- Priority: normal
- Created: 2026-12-20T04:00:00+00:00
- Updated: 2026-12-20T04:00:00+00:00
- Body: |
  tree_hash: a1b2c3d4
  2 failed, 23 passed.
  - tests/test_clean.py::test_dedup  (AssertionError: ...)
- Result: RED — 2 failures, see above.
```

If green, say so explicitly: `Result: GREEN — 25 passed.`
