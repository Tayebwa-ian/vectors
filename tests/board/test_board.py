
from cli.board import _append_archive
from src.board import (
    BOARD_MARKER,
    board_stats,
    condense,
    next_id,
    parse_board,
    render_board,
    roundtrip,
    split_board,
)

PREAMBLE = [
    "# Agent Message Board",
    "",
    "Shared coordination board. Protocol: message-board skill.",
]
SUFFIX = [BOARD_MARKER]


def entry_block(eid: str, title: str, status: str, etype: str, body: list[str] | None = None,
                result: str | None = None) -> list[str]:
    lines = [
        f"## [{eid}] {title}",
        f"- Type: {etype}",
        f"- Status: {status}",
    ]
    if body is not None:
        lines.append("- Body: |")
        lines.extend(f"  {line}" for line in body)
    if result is not None:
        lines.append(f"- Result: {result}")
    return lines


def assemble(blocks: list[list[str]]) -> str:
    return render_board(PREAMBLE, blocks, SUFFIX)


def test_parse_roundtrip_is_lossless_and_idempotent():
    blocks = [
        entry_block("TASK-001", "baseline", "IN_PROGRESS", "COORD", body=["do things"]),
        entry_block(
            "MSG-004", "pytest", "DONE", "TEST", body=["1 passed"], result="GREEN — 1 passed."
        ),
    ]
    text = assemble(blocks)
    once = roundtrip(text)
    assert roundtrip(once) == once
    # all entry ids and statuses survive
    parsed = parse_board(once)
    assert [e.id for e in parsed] == ["TASK-001", "MSG-004"]
    assert {e.id: e.status for e in parsed} == {"TASK-001": "IN_PROGRESS", "MSG-004": "DONE"}
    assert {e.id: e.etype for e in parsed} == {"TASK-001": "COORD", "MSG-004": "TEST"}
    # the marker is preserved
    assert BOARD_MARKER in once


def test_parse_handles_empty_and_prefix_only():
    assert parse_board("") == []
    assert parse_board("# Board\n\nno entries\n") == []


def test_next_id_increments_and_pads():
    blocks = [
        entry_block("MSG-002", "b", "OPEN", "INFO"),
        entry_block("TASK-007", "t", "OPEN", "COORD"),
        entry_block("MSG-011", "c", "OPEN", "INFO"),
    ]
    entries = parse_board(assemble(blocks))
    assert next_id(entries, "MSG") == "MSG-012"
    assert next_id(entries, "TASK") == "TASK-008"
    assert next_id([], "MSG") == "MSG-001"


def test_next_id_ignores_other_prefixes():
    entries = parse_board(assemble([entry_block("TASK-040", "t", "OPEN", "COORD")]))
    assert next_id(entries, "MSG") == "MSG-001"


def test_board_stats_counts():
    blocks = [
        entry_block("TASK-001", "a", "IN_PROGRESS", "COORD"),
        entry_block("MSG-001", "b", "OPEN", "TEST"),
        entry_block("MSG-002", "c", "BLOCKED", "BUG"),
        entry_block("MSG-003", "d", "DONE", "TEST"),
        entry_block("MSG-004", "e", "WONT_FIX", "INFO"),
    ]
    stats = board_stats(parse_board(assemble(blocks)))
    assert stats["total"] == 5
    assert stats["open"] == 3  # IN_PROGRESS, OPEN, BLOCKED
    assert stats["terminal"] == 2  # DONE, WONT_FIX
    assert stats["by_status"]["DONE"] == 1
    assert stats["by_type"]["TEST"] == 2
    assert stats["entry_lines"] > 0
    assert stats["approx_tokens"] > 0
    assert stats["largest_entry_lines"] >= stats["entry_lines"] // 5


def test_condense_archives_terminal_and_keeps_open():
    blocks = [
        entry_block("TASK-001", "parent", "DONE", "COORD", result="closed"),
        entry_block("MSG-001", "open work", "IN_PROGRESS", "TEST", body=["line1", "line2"]),
        entry_block("MSG-002", "dropped", "WONT_FIX", "BUG", result="not a bug"),
    ]
    new_text, archived = condense(*split_board(assemble(blocks)))
    parsed = parse_board(new_text)
    assert [e.id for e in parsed] == ["MSG-001"]
    assert parsed[0].status == "IN_PROGRESS"
    assert len(archived) == 2
    assert any("TASK-001" in a for a in archived)
    assert any("WONT_FIX" in a or "not a bug" in a for a in archived)


def test_condense_trims_long_open_bodies():
    body = [f"line {i}" for i in range(40)]
    blocks = [entry_block("MSG-001", "chatty", "IN_PROGRESS", "INFO", body=body)]
    new_text, archived = condense(*split_board(assemble(blocks)), max_open_body_lines=5)
    assert archived == []
    parsed = parse_board(new_text)
    raw = "\n".join(parsed[0].raw)
    assert "… (condensed: 35 more line(s) removed)" in raw
    # the trimmed body keeps the first 5 lines
    for i in range(5):
        assert f"line {i}" in raw
    assert "line 10" not in raw


def test_condense_is_idempotent():
    body = [f"line {i}" for i in range(30)]
    blocks = [
        entry_block("TASK-001", "p", "DONE", "COORD", result="done"),
        entry_block("MSG-001", "open", "IN_PROGRESS", "INFO", body=body),
    ]
    first, _ = condense(*split_board(assemble(blocks)), max_open_body_lines=5)
    second, archived2 = condense(*split_board(first), max_open_body_lines=5)
    assert second == first
    assert archived2 == []  # nothing terminal left to archive a second time


def test_split_and_reassemble_preserves_pieces():
    blocks = [
        entry_block("MSG-001", "a", "OPEN", "INFO"),
        entry_block("MSG-002", "b", "OPEN", "INFO"),
    ]
    preamble, entry_blocks, suffix = split_board(assemble(blocks))
    assert preamble == PREAMBLE
    assert suffix == SUFFIX
    assert len(entry_blocks) == 2
    assert render_board(preamble, entry_blocks, suffix) == roundtrip(assemble(blocks))


def test_split_board_no_entries():
    preamble, blocks, suffix = split_board("# Board\n\nnothing here\n")
    assert blocks == []


def test_append_archive(tmp_path):
    archive = tmp_path / "BOARD.archive.md"
    _append_archive(archive, ["## [MSG-001] x — y"])
    _append_archive(archive, ["## [MSG-002] a — b"])
    content = archive.read_text()
    assert "## [MSG-001] x — y" in content and "## [MSG-002] a — b" in content
    assert content.count("## [") == 2


def test_empty_board_stats():
    stats = board_stats(parse_board(""))
    assert stats["total"] == 0
    assert stats["largest_entry_lines"] == 0
