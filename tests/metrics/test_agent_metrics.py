import json
import statistics
from datetime import UTC, datetime, timedelta

import pytest

from cli.agent_metrics import main
from src.agent_metrics import (
    AgentRecord,
    aggregate,
    append_record,
    diagnose,
    load_records,
    render_report,
)

TS = datetime(2026, 12, 20, 4, 0, 0, tzinfo=UTC)


def make_record(agent="tester", task="TASK-001", outcome="done", fp=True,
                fix=0, rblock=0, rerun=0, tokens=100, tools=None, dur=60):
    return AgentRecord(
        task=task,
        agent=agent,
        started=TS,
        finished=TS + timedelta(seconds=dur),
        outcome=outcome,
        first_pass_green=fp,
        fix_iterations=fix,
        review_blocking=rblock,
        tests_rerun=rerun,
        dispatch_brief_tokens=tokens,
        tools_requested=tools or [],
    )


def test_roundtrip(tmp_path):
    path = tmp_path / "metrics.jsonl"
    rec = make_record(tools=["websearch", "webfetch"])
    append_record(path, rec)
    loaded = load_records(path)
    assert len(loaded) == 1
    assert loaded[0].to_dict() == rec.to_dict()
    assert loaded[0].tools_requested == ["websearch", "webfetch"]


def test_rejects_bad_outcome():
    with pytest.raises(ValueError):
        make_record(outcome="meh")


def test_rejects_inverted_times():
    rec = make_record()
    rec.finished = rec.started - timedelta(seconds=1)
    with pytest.raises(ValueError):
        rec.validate()


def test_rejects_negative_counters():
    with pytest.raises(ValueError):
        make_record(rerun=-1)


def test_load_skips_blank_and_rejects_garbage(tmp_path):
    path = tmp_path / "metrics.jsonl"
    append_record(path, make_record())
    path.write_text(path.read_text() + "\n   \n")
    assert len(load_records(path)) == 1
    path.write_text("not json\n")
    with pytest.raises(ValueError):
        load_records(path)


def test_missing_file_is_empty(tmp_path):
    assert load_records(tmp_path / "nope.jsonl") == []


def test_aggregate_metrics():
    recs = [
        make_record(task="T1", dur=60, fp=True, rerun=0),
        make_record(task="T2", dur=120, fp=False, fix=1, rerun=2),
        make_record(agent="coder", task="T3", outcome="blocked", dur=30),
    ]
    agg = aggregate(recs)
    t = agg["tester"]
    assert t["tasks"] == 2
    assert t["done"] == 2
    assert t["completion"] == 1.0
    assert t["median_seconds"] == statistics.median([60, 120])
    assert t["error_rate"] == 0.5
    assert t["first_pass_green"] == 0.5
    assert t["tests_rerun_avg"] == 1.0
    assert agg["coder"]["blocked"] == 1


def test_diagnose_flags_reruns_and_tools():
    recs = [
        make_record(task="T1", rerun=2),
        make_record(task="T2", rerun=2),
        make_record(task="T3", tools=["websearch"]),
        make_record(task="T4", tools=["websearch"]),
    ]
    issues = diagnose(aggregate(recs))
    tester_issues = [issue for agent, issue, _ in issues if agent == "tester"]
    assert any("re-run" in issue for issue in tester_issues)
    assert any("websearch" in issue for issue in tester_issues)


def test_report_render_empty():
    assert "no records" in render_report({}, [])


def test_report_render_full():
    recs = [make_record(task="T1")]
    agg = aggregate(recs)
    out = render_report(agg, diagnose(agg))
    assert "tester" in out
    assert "Agent performance report" in out


def test_main_append_and_report(tmp_path, capsys):
    path = tmp_path / "m.jsonl"
    rc = main([
        "append", "--task", "TASK-9", "--agent", "debugger",
        "--started", TS.isoformat(), "--finished",
        (TS + timedelta(seconds=15)).isoformat(),
        "--outcome", "done", "--first-pass-green", "--file", str(path),
    ])
    assert rc == 0
    rc = main(["report", "--file", str(path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "debugger" in out
    assert json.loads(path.read_text().splitlines()[0])["agent"] == "debugger"
