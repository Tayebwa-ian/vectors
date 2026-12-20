---
description: Manage the shared message board deterministically — show health stats, get the next ID, or condense (archive resolved + trim open bodies). Pass a subcommand (e.g. /board condense --apply, /board stats, /board next-id TASK).
agent: orchestrator
---
Manage the message board for: $ARGUMENTS

Use the `message-board` skill. Drive the deterministic board tool
(`cli/board.py` / the `project_board_*` MCP tools) — do NOT hand-edit
`.kilo/board/BOARD.md`:

- No subcommand, or `stats` — print board health metrics:
  `uv run python -m cli.board stats`. If `approx_tokens` is large (e.g. > ~4k)
  or `open` is climbing, recommend a condense.
- `next-id [TASK|MSG]` — print the next sequential ID
  (`uv run python -m cli.board next-id --prefix TASK`) before posting, so IDs
  never collide.
- `condense` — **preview** only (prints the new board + archived lines, writes
  nothing): `uv run python -m cli.board condense`.
- `condense --apply` — archive resolved (`DONE`/`WONT_FIX`) entries to
  `.kilo/board/BOARD.archive.md` and trim long open bodies in place:
  `uv run python -m cli.board condense --apply`.

Condensing is safe and idempotent: resolved entries are moved to the archive
(one-line summaries), never deleted; open entries keep header + fields with
long bodies trimmed. Run it when the board is long or before a context-heavy
handoff. Report the before/after entry counts and the archive path, referencing
the board IDs that were archived.
