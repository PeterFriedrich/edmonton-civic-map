"""scripts/recheck_due.py: which recheck_dates entries count as passed (TODO T-18)."""
import datetime as dt
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recheck_due", ROOT / "scripts" / "recheck_due.py")
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)

ENTRIES = [
    {"date": "2026-12-31", "what": "ward report", "source_url": "https://example.ca/a"},
    {"date": "2029-10-15", "what": "municipal election", "source_url": "https://example.ca/b"},
    {"date": "2029-10-15", "what": "federal election", "source_url": "https://example.ca/c"},
]


def test_a_date_before_today_is_due_and_today_is_not():
    assert rd.due(ENTRIES, dt.date(2026, 12, 31)) == {}
    assert list(rd.due(ENTRIES, dt.date(2027, 1, 1))) == ["2026-12-31"]


def test_entries_on_one_date_make_one_issue():
    passed = rd.due(ENTRIES, dt.date(2030, 1, 1))
    assert list(passed) == ["2026-12-31", "2029-10-15"]
    assert [e["what"] for e in passed["2029-10-15"]] == ["municipal election", "federal election"]


def test_out_writes_one_body_per_passed_date(tmp_path, capsys):
    f = tmp_path / "staleness.json"
    f.write_text(json.dumps({"recheck_dates": ENTRIES}), encoding="utf-8")
    rd.main(["--file", str(f), "--today", "2030-01-01", "--out", str(tmp_path / "out")])
    assert capsys.readouterr().out.split() == ["2026-12-31", "2029-10-15"]
    text = (tmp_path / "out" / "2029-10-15.md").read_text(encoding="utf-8")
    assert "municipal election (https://example.ca/b)" in text and "federal election" in text
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["2026-12-31.md", "2029-10-15.md"]


def test_the_published_file_parses():
    """A malformed date would crash the weekly job, not just skip an entry."""
    rd.due(json.loads(rd.STALENESS.read_text(encoding="utf-8"))["recheck_dates"], dt.date(2026, 1, 1))
