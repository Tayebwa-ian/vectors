"""Manage the shared message board deterministically.

Thin CLI over the pure core in `src/board.py`. Keeps the board from growing
without bound (a large board costs every agent tokens to read) and removes the
need to hand-edit the file:

    python -m cli.board stats
    python -m cli.board next-id --prefix TASK
    python -m cli.board condense                 # preview
    python -m cli.board condense --apply         # archive resolved, trim open

All logic is deterministic and tested in `tests/test_board.py`; this file only
parses args and does file I/O.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.board import (
    board_stats,
    condense,
    load_board,
    next_id,
    parse_board,
    save_board,
    split_board,
)

DEFAULT_BOARD = Path(".kilo/board/BOARD.md")
DEFAULT_ARCHIVE = Path(".kilo/board/BOARD.archive.md")


def _stats_cmd(board: Path) -> int:
    text = load_board(board)
    stats = board_stats(parse_board(text))
    print(json.dumps({"board": str(board), **stats}, indent=2))
    return 0


def _next_id_cmd(board: Path, prefix: str) -> int:
    entries = parse_board(load_board(board))
    print(next_id(entries, prefix))
    return 0


def _append_archive(archive: Path, lines: list[str]) -> None:
    if not lines:
        return
    archive.parent.mkdir(parents=True, exist_ok=True)
    existing = archive.read_text(encoding="utf-8") if archive.exists() else ""
    if not existing.endswith("\n") and existing:
        existing += "\n"
    existing += "\n".join(lines) + "\n"
    archive.write_text(existing, encoding="utf-8")


def _condense_cmd(
    board: Path,
    archive: Path,
    apply: bool,
    max_open_body_lines: int,
) -> int:
    text = load_board(board)
    preamble, entries, suffix = split_board(text)
    if not entries:
        print(f"board {board} has no entries; nothing to condense")
        return 0
    new_text, archived = condense(
        preamble, entries, suffix, max_open_body_lines=max_open_body_lines
    )
    before = board_stats(parse_board(text))
    after = board_stats(parse_board(new_text))

    if not apply:
        print("--- PREVIEW (no files written) ---")
        print(f"entries: {before['total']} -> {after['total']} "
              f"(archiving {len(archived)} resolved)")
        print(f"entry_lines: {before['entry_lines']} -> {after['entry_lines']}")
        print("archived lines:")
        print("\n".join(archived) if archived else "(none)")
        print()
        print("new board:")
        print(new_text)
        return 0

    save_board(board, new_text)
    _append_archive(archive, archived)
    print(f"condensed {board}: {before['total']} -> {after['total']} entries "
          f"(archived {len(archived)} to {archive})")
    print(f"entry_lines: {before['entry_lines']} -> {after['entry_lines']}")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cli.board", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_stats = sub.add_parser("stats", help="print board health metrics")
    p_stats.add_argument("--board", default=str(DEFAULT_BOARD))

    p_next = sub.add_parser("next-id", help="print the next sequential ID")
    p_next.add_argument("--board", default=str(DEFAULT_BOARD))
    p_next.add_argument("--prefix", default="MSG", choices=["MSG", "TASK"])

    p_cond = sub.add_parser("condense", help="archive resolved entries, trim open bodies")
    p_cond.add_argument("--board", default=str(DEFAULT_BOARD))
    p_cond.add_argument("--archive", default=str(DEFAULT_ARCHIVE))
    p_cond.add_argument("--apply", action="store_true", help="write files (default: preview)")
    p_cond.add_argument(
        "--max-open-body-lines", type=int, default=12,
        help="trim open entry bodies to this many lines (default 12)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    board = Path(args.board)
    if args.command == "stats":
        return _stats_cmd(board)
    if args.command == "next-id":
        return _next_id_cmd(board, args.prefix)
    if args.command == "condense":
        return _condense_cmd(board, Path(args.archive), args.apply, args.max_open_body_lines)
    return 2


if __name__ == "__main__":
    sys.exit(main())
