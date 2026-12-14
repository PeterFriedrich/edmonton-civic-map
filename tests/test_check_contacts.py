"""src/check_contacts.py (T-20): each seat's official page must still name its
holder, and per-member pages must still mark them current. The network is a fake;
the page markers were read from real pages on 2026-12-11 (see the module)."""
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from src import check_contacts as cc  # noqa: E402
from src import download  # noqa: E402


def _row(body="edmonton_public_schools", name="Sherri O'Keefe", source_id="epsb_trustees", **kw):
    return {"seat_id": f"{body}:x", "body": body, "name": name, "vacant": False,
            "contact_url": f"https://example.test/{body}", "source_id": source_id, **kw}


def _page(main, nav="Home Board Trustees"):
    return f"<html><head><style>.x{{}}</style></head><body><nav>{nav}</nav><main>{main}</main></body></html>".encode()


@pytest.fixture
def pages(monkeypatch):
    routes = {}

    def get(url, timeout=None):
        assert timeout == cc.PAGE_TIMEOUT_S
        out = routes[url]
        if isinstance(out, Exception):
            raise out
        return out, {}

    monkeypatch.setattr(download, "_get", get)
    return routes


def test_a_page_naming_the_holder_passes(pages):
    r = _row()
    pages[r["contact_url"]] = _page("Trustee Sherri O’Keefe, Ward A")
    assert cc.check([r]) == {"result": "pass", "checked": 1, "failed": [], "refused": []}


def test_a_per_seat_page_naming_someone_else_fails(pages):
    r = _row()
    pages[r["contact_url"]] = _page("Trustee Jane Doe, Ward A")
    rep = cc.check([r])
    assert rep["result"] == "fail" and "O'Keefe" in rep["failed"][0]["problem"]


def test_the_surname_must_be_a_whole_word(pages):
    r = _row(body="legislative_assembly_of_alberta", name="Gurtej Singh Brar", source_id="ab_mlas")
    pages[r["contact_url"]] = _page("Mr Ravi Brarson MLA for Calgary-North East Current Member")
    assert "does not name 'Brar'" in cc.check([r])["failed"][0]["problem"]


def test_a_surname_only_in_a_script_does_not_count(pages):
    r = _row()
    pages[r["contact_url"]] = (b"<html><body><script>var t = \"Sherri O'Keefe\";</script>"
                               b"<main>Trustee Jane Doe</main></body></html>")
    assert cc.check([r])["result"] == "fail"


def test_an_mla_page_must_say_current_member(pages):
    r = _row(body="legislative_assembly_of_alberta", name="Peggy Wright", source_id="ab_mlas")
    pages[r["contact_url"]] = _page("Members Peggy Wright Former Member Constituency Map",
                                    nav="The Legislative Assembly Former Members' Legacy")
    assert cc.check([r])["failed"][0]["problem"] == "page does not say 'Current Member'"
    pages[r["contact_url"]] = _page("Ms Peggy Wright New Democratic Party MLA for Edmonton-Beverly-Clareview Current Member")
    assert cc.check([r])["result"] == "pass"


def test_an_mp_page_saying_no_longer_fails(pages):
    r = _row(body="house_of_commons", name="Randy Boissonnault", source_id="ca_mps")
    pages[r["contact_url"]] = _page("Randy Boissonnault Historical Information The Honourable Randy "
                                    "Boissonnault is no longer a Member of Parliament.",
                                    nav="Historical Information (PARLINFO)")
    assert "no longer" in cc.check([r])["failed"][0]["problem"]
    pages[r["contact_url"]] = _page("Kerry Diotte Member of Parliament for Edmonton Griesbach",
                                    nav="Historical Information (PARLINFO)")
    assert cc.check([_row(body="house_of_commons", name="Kerry Diotte", source_id="ca_mps")])["result"] == "pass"


def test_a_page_that_moved_fails(pages):
    r = _row()
    pages[r["contact_url"]] = download.DownloadError("HTTP 404 from x")
    assert cc.check([r])["failed"][0]["problem"] == "HTTP 404 from x"


def test_a_refusal_is_tolerated_only_where_the_download_tolerates_one(pages):
    mp = _row(body="house_of_commons", name="Kerry Diotte", source_id="ca_mps")
    trustee = _row()
    pages[mp["contact_url"]] = download.BlockedError("HTTP 403 from mp")
    pages[trustee["contact_url"]] = download.BlockedError("HTTP 403 from epsb")
    rep = cc.check([mp, trustee])
    assert [f["seat_id"] for f in rep["refused"]] == [mp["seat_id"]]
    assert [f["seat_id"] for f in rep["failed"]] == [trustee["seat_id"]]


def test_vacant_seats_are_skipped_and_a_holder_without_a_page_fails(pages):
    rep = cc.check([_row(vacant=True, name=None, contact_url=None), _row(contact_url=None)])
    assert rep["checked"] == 0 and rep["failed"][0]["problem"] == "no contact_url"


def test_main_writes_the_report_and_exits_1_on_a_failure(pages, tmp_path):
    r = _row()
    pages[r["contact_url"]] = _page("Trustee Jane Doe")
    (tmp_path / "oh.json").write_text(json.dumps([r]))
    assert cc.main(["--officeholders", str(tmp_path / "oh.json"), "--report", str(tmp_path / "rep")]) == 1
    assert json.loads((tmp_path / "rep" / "contacts.json").read_text())["result"] == "fail"
    assert "holds the refresh" in (tmp_path / "rep" / "contacts.md").read_text()


def test_every_published_holder_has_a_page_or_is_vacant():
    rows = json.loads((REPO / "site" / "public" / "data" / "officeholders.json").read_text())
    assert all(r["vacant"] or r["contact_url"] for r in rows)
    assert {r["body"] for r in rows} >= set(cc.MUST_SAY) | set(cc.MUST_NOT_SAY)


def test_seats_past_the_time_budget_fail_rather_than_outlast_the_job(pages):
    """A cancelled job files no issue; a failed step does."""
    r = _row()
    pages[r["contact_url"]] = _page("Trustee Sherri O'Keefe")
    rep = cc.check([r], budget_s=-1)
    assert rep["result"] == "fail" and "budget" in rep["failed"][0]["problem"]
