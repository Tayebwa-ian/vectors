import json
import re

from src.mcp.project_server import (
    _tree_hash,
    board_next_id,
    board_snapshot,
    board_stats,
)

SAMPLE = """# Agent Message Board

intro line that should be ignored

## [TASK-001] baseline
- Type: COORD
- From: orchestrator
- To: ALL
- Status: IN_PROGRESS
- Priority: high
- Body: |
  long body that must be excluded
- Result: pending

## [MSG-004] pytest baseline
- Type: TEST
- From: tester
- To: orchestrator
- Status: DONE
- tree_hash: a1b2
"""


def _write_board(tmp_path, text: str):
    board = tmp_path / "BOARD.md"
    board.write_text(text)
    return board


def test_tree_hash_format():
    h = _tree_hash()
    assert re.fullmatch(r"no-git|dirty-[0-9a-f]{12}|[0-9a-f]{40}", h)


def test_board_snapshot_compact_and_excludes_bodies(tmp_path, monkeypatch):
    import src.mcp.project_server as srv

    monkeypatch.setattr(srv, "BOARD", _write_board(tmp_path, SAMPLE))
    data = json.loads(board_snapshot())
    assert [e["id"] for e in data["entries"]] == ["TASK-001", "MSG-004"]
    # compact fields only; no body/result leakage
    for e in data["entries"]:
        assert set(e.keys()) == {"id", "title", "type", "status"}
    assert data["entries"][0]["status"] == "IN_PROGRESS"
    assert data["entries"][1]["status"] == "DONE"
    # bodies are not in the JSON payload
    assert "long body that must be excluded" not in json.dumps(data)


def test_board_snapshot_missing_board(tmp_path, monkeypatch):
    import src.mcp.project_server as srv

    monkeypatch.setattr(srv, "BOARD", tmp_path / "nope.md")
    assert json.loads(board_snapshot()) == {"entries": []}


def test_board_next_id(tmp_path, monkeypatch):
    import src.mcp.project_server as srv

    monkeypatch.setattr(srv, "BOARD", _write_board(tmp_path, SAMPLE))
    assert board_next_id("MSG") == "MSG-005"
    assert board_next_id("TASK") == "TASK-002"
    assert board_next_id("bogus") == "MSG-005"  # invalid prefix falls back


def test_board_stats_shape(tmp_path, monkeypatch):
    import src.mcp.project_server as srv

    monkeypatch.setattr(srv, "BOARD", _write_board(tmp_path, SAMPLE))
    data = json.loads(board_stats())
    assert data["total"] == 2
    assert data["open"] == 1  # IN_PROGRESS
    assert data["terminal"] == 1  # DONE
    assert data["by_type"]["TEST"] == 1
    assert data["entry_lines"] > 0
    assert data["approx_tokens"] > 0


def test_board_stats_empty(tmp_path, monkeypatch):
    import src.mcp.project_server as srv

    monkeypatch.setattr(srv, "BOARD", _write_board(tmp_path, "# Board\n\nnone\n"))
    data = json.loads(board_stats())
    assert data["total"] == 0
    assert data["largest_entry_lines"] == 0
