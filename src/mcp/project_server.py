"""Local stdio MCP server exposing project helpers to the agent team.

Local-first by design (see .kilo/skill/mcp-tooling/SKILL.md): this server runs
in-process over stdio, needs no network, and holds no credentials. It exists
to make agents faster and cheaper on tokens:

- run_pytest      structured pass/fail with minimal snippets + tree_hash
- board_snapshot  the message board as compact JSON (ids/statuses/types)
- board_next_id   next sequential MSG-/TASK- id (deterministic)
- board_stats     board health metrics (size, open/terminal, by type)

Board parsing/stats/ID logic lives in `src/board.py` (shared with
`cli/board.py`) so behaviour is identical and tested in one place.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from src.board import board_stats as compute_board_stats
from src.board import load_board, next_id, parse_board

ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / ".kilo" / "board" / "BOARD.md"

mcp = MCPServer(
    name="african-languages-ai-project",
    instructions=(
        "Local project helpers for the African Languages AI agent team: "
        "structured pytest results with tree_hash, and deterministic "
        "message-board tools (compact snapshot, next id, health stats; "
        "bodies excluded — read BOARD.md directly for one entry's body)."
    ),
)


def _tree_hash() -> str:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()
    dirty = subprocess.run(
        ["git", "status", "--short"], cwd=ROOT, capture_output=True, text=True
    ).stdout
    if not head:
        return "no-git"
    if dirty.strip():
        digest = hashlib.sha256(dirty.encode()).hexdigest()[:12]
        return f"dirty-{digest}"
    return head


@mcp.tool()
def run_pytest(scope: str = "") -> str:
    """Run the pytest suite (optionally scoped) and return a structured summary.

    scope: empty for the full suite, or a pytest argument such as
    "tests/test_agent_metrics.py" or "tests/test_agent_metrics.py::test_x".
    Returns JSON: tree_hash, passed, failed, errors, failing test ids, and at
    most 3 minimal failure snippets (assertion + 2 lines). Never returns full
    logs.
    """
    cmd = ["uv", "run", "pytest", "-q", "--tb=line"]
    if scope:
        cmd.append(scope)
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=900)
    out = proc.stdout + proc.stderr
    summary = ""
    for line in reversed(out.splitlines()):
        if re.search(r"\d+ (passed|failed|error)", line, re.IGNORECASE):
            summary = line.strip()
            break
    failing = [
        m.group(0)
        for m in re.finditer(r"(FAILED|ERROR) (tests/\S+)", out)
    ]
    snippets = re.findall(r"^tests/.*", out, flags=re.MULTILINE)[:3]
    return json.dumps(
        {
            "tree_hash": _tree_hash(),
            "ok": proc.returncode == 0,
            "summary": summary,
            "failing": failing,
            "snippets": snippets,
        },
        ensure_ascii=False,
    )


@mcp.tool()
def board_snapshot() -> str:
    """Return the message board as compact JSON: entries with id, title,
    type, and status only. Bodies are intentionally excluded to keep context
    small; agents that need a body read .kilo/board/BOARD.md directly for that
    one entry."""
    entries = parse_board(load_board(BOARD))
    slim = [
        {
            "id": e.id,
            "title": e.title,
            "type": e.etype,
            "status": e.status,
        }
        for e in entries
    ]
    return json.dumps({"entries": slim}, ensure_ascii=False)


@mcp.tool()
def board_next_id(prefix: str = "MSG") -> str:
    """Return the next sequential board ID for a prefix ("MSG" or "TASK"),
    e.g. "MSG-012". Deterministic; use it before posting so IDs never collide.
    """
    if prefix not in ("MSG", "TASK"):
        prefix = "MSG"
    return next_id(parse_board(load_board(BOARD)), prefix)


@mcp.tool()
def board_stats() -> str:
    """Return board health metrics as JSON: total/open/terminal entry counts,
    per-status and per-type breakdowns, entry line count, and an approximate
    token size. The orchestrator uses this to keep the board from growing
    without bound (see the message-board skill and cli/board.py condense)."""
    return json.dumps(compute_board_stats(parse_board(load_board(BOARD))), ensure_ascii=False)


if __name__ == "__main__":
    mcp.run(transport="stdio")
