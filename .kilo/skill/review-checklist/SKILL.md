---
name: review-checklist
description: Structured code-review checklist, including what to check (with ML/data-specific items), how to rate severity, and how to post findings to the shared message board. Use when reviewing changed files after tests go green.
---

# Review Checklist

Use when the orchestrator opens a `REVIEW` entry. You are read-only: post
findings, do not edit. (See the `code-review` subagent prompt and `message-board`
skill.)

## How to find the changes

```bash
git status --short
git diff main --stat
git diff --staged --stat
```

Review the files listed in the `REVIEW` entry (repo-relative).

## Checklist

**Correctness**
- [ ] Null/None handling; no unguarded `.get()` chains that can mask bugs
- [ ] Data pipeline: empty inputs, mixed encodings, missing fields, huge lines
- [ ] Exceptions: caught where they should be; no bare `except:`
- [ ] Off-by-one, loop boundaries, regex correctness

**Reproducibility (ML-specific)**
- [ ] Seeds set and honored (data loading, shuffling, sampling, dropout,
      initialization)
- [ ] No hidden randomness; no dependence on absolute paths or machine state
- [ ] Config actually drives behavior: no dead YAML keys, no hard-coded
      overrides of model names/paths/hyperparameters in source

**Data integrity (ML-specific)**
- [ ] No train/eval leakage: frozen eval splits never feed training or
      hyperparameter choices
- [ ] Dedup applied before train/val splits
- [ ] Provenance (source, license, consent) recorded for any new corpus
- [ ] No PII in committed data or test fixtures

**Conventions (match `src/` style)**
- [ ] Typed signatures; descriptive names
- [ ] No unnecessary comments (repo avoids comments unless asked)
- [ ] Module layout consistent with siblings
- [ ] CLI entry points follow the `cli/*.py` one-command-per-file pattern

**Security**
- [ ] No secrets or API keys logged or committed (LLM/GPU credentials from
      `.env` only)
- [ ] No `eval`/`exec` on untrusted input; no shell injection in `subprocess`

**Tests**
- [ ] Changed behavior is covered; if a gap is obvious, suggest a test (do not
      write it yourself)

**Docs**
- [ ] `docs/` updated in the same change when behavior changed

## Rating severity

- `blocking` — must be fixed before commit (correctness bug, security,
  reproducibility/leakage, broken behavior).
- `non-blocking` — nice-to-have (style, minor robustness).

## Reporting

Post a `REVIEW` entry: `Status: DONE`, verdict (`APPROVED` or
`CHANGES_REQUESTED`), and one bullet per issue:

```markdown
## [MSG-NNN] review: augmentation blending
- Type: REVIEW
- From: code-review
- To: orchestrator
- Status: DONE
- Priority: high
- Created: 2026-12-20T04:00:00+00:00
- Updated: 2026-12-20T04:00:00+00:00
- Body: |
  CHANGES_REQUESTED
  - blocking: src/data/augment.py:42 — blend ratio hard-coded instead of read from configs/data.yaml
  - non-blocking: tests/test_augment.py — no test for empty-input edge case
- Result: 1 blocking issue; route to debugger.
```

If clean: `Result: APPROVED — ready for GIT.`
