"""Deterministic message-board core.

Single source of truth for parsing, ID assignment, health stats, and
compaction of the file-based board (`.kilo/board/BOARD.md`). The CLI
(`cli/board.py`) and the local MCP server (`src/mcp/project_server.py`) both
import from here so behaviour is identical and tested in one place.

All functions are pure where possible: they take/return text or plain data and
never touch the filesystem, so they are trivially deterministic and testable.
File I/O lives in thin `load_board` / `save_board` helpers.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

BOARD_MARKER = "<!-- New entries go above this line. -->"
OPEN_STATES = ("OPEN", "IN_PROGRESS", "BLOCKED")
TERMINAL_STATES = ("DONE", "WONT_FIX")

_ENTRY_HEADER = re.compile(
    r"^## \[(?P<prefix>(?:TASK|MSG))-(?P<num>\d+)\] (?P<title>.+)$"
)
_FIELD = re.compile(r"^- (?P<key>[A-Za-z]+): (?P<val>.+)$")


@dataclass
class BoardEntry:
    id: str
    title: str
    status: str
    etype: str
    raw: list[str] = field(default_factory=list)


def parse_board(text: str) -> list[BoardEntry]:
    """Parse board markdown into structured entries (order preserved)."""
    entries: list[BoardEntry] = []
    current: BoardEntry | None = None
    for line in text.splitlines():
        header = _ENTRY_HEADER.match(line.strip())
        if header:
            current = BoardEntry(
                id=f"{header.group('prefix')}-{header.group('num')}",
                title=header.group("title").strip(),
                status="",
                etype="",
                raw=[line],
            )
            entries.append(current)
            continue
        if current is None:
            continue
        current.raw.append(line)
        fm = _FIELD.match(line.strip())
        if fm:
            if fm.group("key") == "Status":
                current.status = fm.group("val").strip()
            elif fm.group("key") == "Type":
                current.etype = fm.group("val").strip()
    for e in entries:
        while e.raw and e.raw[-1].strip() == "":
            e.raw.pop()
    return entries


def split_board(text: str) -> tuple[list[str], list[list[str]], list[str]]:
    """Split board text into (preamble, entry_blocks, suffix).

    `preamble` is everything before the first entry; `entry_blocks` is a list
    of raw line-lists, one per entry (trailing blanks stripped); `suffix` is
    the marker line and anything after it. Deterministic and lossless for the
    pieces we re-render.
    """
    lines = text.splitlines()
    marker_idx: int | None = None
    for i, line in enumerate(lines):
        if line.strip() == BOARD_MARKER:
            marker_idx = i
            break

    first_entry: int | None = None
    for i, line in enumerate(lines):
        if _ENTRY_HEADER.match(line.strip()):
            first_entry = i
            break

    if first_entry is None:
        return lines, [], []

    end = marker_idx if (marker_idx is not None and marker_idx > first_entry) else len(lines)

    blocks: list[list[str]] = []
    i = first_entry
    while i < end:
        j = i + 1
        while j < end and not _ENTRY_HEADER.match(lines[j].strip()):
            j += 1
        block = lines[i:j]
        while block and block[-1].strip() == "":
            block.pop()
        blocks.append(block)
        i = j

    preamble = lines[:first_entry]
    while preamble and preamble[-1].strip() == "":
        preamble.pop()
    suffix = lines[marker_idx:] if marker_idx is not None else []
    while suffix and suffix[0].strip() == "":
        suffix.pop(0)
    return preamble, blocks, suffix


def render_board(preamble: list[str], entries: list[list[str]], suffix: list[str]) -> str:
    """Render board text from its pieces. Deterministic; joins with one blank
    line between sections and ends with a single newline."""
    parts: list[str] = []
    if preamble:
        parts.append("\n".join(preamble))
    if entries:
        parts.append("\n\n".join("\n".join(block) for block in entries))
    if suffix:
        parts.append("\n".join(suffix))
    return "\n\n".join(parts) + "\n"


def roundtrip(text: str) -> str:
    """Parse + re-render. Idempotent and used as a normalisation/losslessness
    check: `roundtrip(roundtrip(t)) == roundtrip(t)`."""
    preamble, blocks, suffix = split_board(text)
    return render_board(preamble, blocks, suffix)


def next_id(entries: list[BoardEntry], prefix: str = "MSG") -> str:
    """Next sequential zero-padded ID for a prefix, given existing entries."""
    maxn = 0
    for e in entries:
        if e.id.startswith(prefix + "-"):
            maxn = max(maxn, int(e.id[len(prefix) + 1:]))
    return f"{prefix}-{maxn + 1:03d}"


def _block_status(block: list[str]) -> str:
    for line in block:
        fm = _FIELD.match(line.strip())
        if fm and fm.group("key") == "Status":
            return fm.group("val").strip()
    return ""


def _archive_line(block: list[str]) -> str:
    header = block[0].strip()
    result = ""
    for line in block:
        fm = _FIELD.match(line.strip())
        if fm and fm.group("key") == "Result":
            result = fm.group("val").strip()
    return f"{header} — {result}" if result else header


_CONDENSED_MARKER = re.compile(r"^ *… \(condensed: (?P<n>\d+) more line\(s\) removed\)$")


def _truncate_body(block: list[str], maxn: int) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(block):
        line = block[i]
        out.append(line)
        if line.strip().startswith("- Body:"):
            i += 1
            body: list[str] = []
            while i < len(block):
                nxt = block[i]
                if nxt.startswith((" ", "\t")) or nxt.strip() == "":
                    body.append(nxt)
                    i += 1
                else:
                    break
            while body and body[-1].strip() == "":
                body.pop()

            # Reconstruct the pre-condense length so re-condensing is stable
            # (idempotent): a trailing marker encodes how many lines were cut.
            original_len = len(body)
            if body:
                marker = _CONDENSED_MARKER.match(body[-1].strip())
                if marker:
                    original_len = (len(body) - 1) + int(marker.group("n"))
                    body = body[:-1]

            if original_len > maxn:
                out.extend(body[:maxn])
                out.append(f"  … (condensed: {original_len - maxn} more line(s) removed)")
            else:
                out.extend(body)
            continue
        i += 1
    while out and out[-1].strip() == "":
        out.pop()
    return out


def condense(
    preamble: list[str],
    entries: list[list[str]],
    suffix: list[str],
    max_open_body_lines: int = 12,
) -> tuple[str, list[str]]:
    """Deterministically compact a board.

    - Terminal entries (Status DONE / WONT_FIX) are removed from the board and
      returned as one-line `archived` summaries (the caller appends them to the
      archive file).
    - Open entries keep their header + fields; long `Body:` blocks are trimmed
      to `max_open_body_lines`.

    Returns (new_board_text, archived_lines). Idempotent on already-condensed
    input. Never deletes information: resolved entries move to the archive.
    """
    keep: list[list[str]] = []
    archived: list[str] = []
    for block in entries:
        if _block_status(block) in TERMINAL_STATES:
            archived.append(_archive_line(block))
        else:
            keep.append(_truncate_body(block, max_open_body_lines))
    return render_board(preamble, keep, suffix), archived


def board_stats(entries: list[BoardEntry]) -> dict:
    """Health metrics used to keep the board from growing without bound.

    `approx_tokens` is a rough size estimate: total characters across all entry
    text divided by ~4 (a common chars/token approximation), plus a small fixed
    overhead per entry. It is a relative signal for "is the board getting
    big?", not an exact count.
    """
    by_status: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for e in entries:
        by_status[e.status or "UNKNOWN"] = by_status.get(e.status or "UNKNOWN", 0) + 1
        by_type[e.etype or "UNKNOWN"] = by_type.get(e.etype or "UNKNOWN", 0) + 1
    entry_lines = sum(len(e.raw) for e in entries)
    char_count = sum(len(line) for e in entries for line in e.raw)
    return {
        "total": len(entries),
        "open": sum(1 for e in entries if e.status in OPEN_STATES),
        "terminal": sum(1 for e in entries if e.status in TERMINAL_STATES),
        "by_status": by_status,
        "by_type": by_type,
        "entry_lines": entry_lines,
        "approx_tokens": char_count // 4 + 5 * len(entries),
        "largest_entry_lines": max((len(e.raw) for e in entries), default=0),
    }


def load_board(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def save_board(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
