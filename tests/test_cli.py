import json
from slawatch.cli import main

# One already-breached ticket (opened Mon 9:00, 2h SLA) and one calm one.
TICKETS = {"tickets": [
    {"id": "INC1", "priority": 1, "opened_at": "2026-06-01T09:00:00", "sla_minutes": 120},
    {"id": "REQ2", "priority": 4, "opened_at": "2026-06-01T14:00:00", "sla_minutes": 600},
]}
NOW = "2026-06-01T15:00:00"


def _write(tmp_path, data=TICKETS):
    p = tmp_path / "tickets.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


def test_human_report_exits_1_when_breached(tmp_path, capsys):
    code = main([_write(tmp_path), "--now", NOW])
    out = capsys.readouterr().out
    assert code == 1
    assert "INC1" in out and "breach" in out


def test_exits_0_when_nothing_breached(tmp_path, capsys):
    data = {"tickets": [{"id": "OK1", "priority": 4, "opened_at": "2026-06-01T14:30:00",
                         "sla_minutes": 600}]}
    code = main([_write(tmp_path, data), "--now", NOW])
    assert code == 0


def test_json_output_is_valid(tmp_path, capsys):
    code = main([_write(tmp_path), "--now", NOW, "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 1
    assert {a["ticket_id"] for a in payload} == {"INC1", "REQ2"}
    assert all("breach_at" in a for a in payload)


def test_html_dashboard_written(tmp_path):
    out = tmp_path / "board.html"
    main([_write(tmp_path), "--now", NOW, "--html", str(out)])
    html = out.read_text(encoding="utf-8")
    assert "<table" in html and "INC1" in html


def test_missing_file_exits_2(tmp_path, capsys):
    code = main([str(tmp_path / "nope.json"), "--now", NOW])
    assert code == 2
    assert "cannot read" in capsys.readouterr().err
