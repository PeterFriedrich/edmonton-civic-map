"""Guards on src/download.py. The network is a fake: these pin that a short or
miscounted download fails, leaves the previous good copy in place, and that a
good one writes the §2 fields of docs/SPEC_data_schema.md."""
import datetime as dt
import importlib.util
import io
import json
import urllib.error
import urllib.parse
import zipfile
from pathlib import Path

import pytest
import shapefile

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("download", REPO / "src" / "download.py")
dl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dl)


@pytest.fixture
def net(monkeypatch):
    """Route URLs to canned (body, headers). A handler may raise."""
    routes = []
    seen = []

    def get(url):
        seen.append(url)
        for match, handler in routes:
            if match(url):
                out = handler(url)
                return out if isinstance(out, tuple) else (out, {})
        raise AssertionError(f"unexpected URL {url}")

    monkeypatch.setattr(dl, "PAUSE_S", 0)
    monkeypatch.setattr(dl, "_get", get)
    return routes, seen


def _socrata(routes, ds, count, pages, fmt="geojson"):
    """pages: rows returned per page request, in order."""
    it = iter(pages)
    routes.append((lambda u: u.startswith(f"{dl.SOCRATA}/api/views/{ds}.json"),
                   lambda u: json.dumps({"rowsUpdatedAt": 1759622400}).encode()))
    routes.append((lambda u: f"/resource/{ds}.json?" in u and "count" in u,
                   lambda u: json.dumps([{"count": str(count)}]).encode()))

    def page(u):
        n = next(it)
        if fmt == "csv":
            return ("h1,h2\n" + "".join(f"{i},x\n" for i in range(n))).encode()
        return json.dumps({"features": [{"type": "Feature", "properties": {"i": i}, "geometry": None}
                                        for i in range(n)]}).encode()
    routes.append((lambda u: f"/resource/{ds}.{fmt}?" in u, page))
    routes.append((lambda u: u == f"{dl.SOCRATA}/d/{ds}", lambda u: b"<html>"))


def _shp_zip(n):
    shp, shx, dbf = io.BytesIO(), io.BytesIO(), io.BytesIO()
    with shapefile.Writer(shp=shp, shx=shx, dbf=dbf, shapeType=shapefile.POLYGON) as w:
        w.field("ID", "N")
        for i in range(n):
            w.poly([[[0, 0], [0, 1], [1, 1], [0, 0]]])
            w.record(i)
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w") as zf:
        for ext, b in (("shp", shp), ("shx", shx), ("dbf", dbf)):
            zf.writestr(f"inner/ED.{ext}", b.getvalue())
    return z.getvalue()


def test_good_socrata_download_writes_fetch_json(net, tmp_path):
    routes, _ = net
    _socrata(routes, "b4er-5rp2", 12, [12])
    dl.download("coe_wards", tmp_path)
    rec = json.loads((tmp_path / "coe_wards" / "fetch.json").read_text())
    for k in ("id", "publisher", "title", "landing_url", "fetch_url", "licence", "attribution",
              "retrieved_at", "publisher_updated_at", "sha256", "row_count", "expected_row_count"):
        assert k in rec
    assert rec["row_count"] == rec["expected_row_count"] == 12
    assert rec["publisher_updated_at"] == "2025-10-05"
    assert len(json.loads((tmp_path / "coe_wards" / rec["file"]).read_text())["features"]) == 12


# T-22: a council vacancy is listed like the other bodies', but the ward layer's
# count is its 12 polygons, which a vacancy doesn't change.
def test_a_council_vacancy_is_recorded_and_leaves_the_ward_count(net, tmp_path, monkeypatch):
    v = {"seat_id": "council_ward:papastew", "name": "papastew", "confirmed": "2026-12-11", "source_url": "https://x/"}
    monkeypatch.setitem(dl.SOURCES, "coe_wards", {**dl.SOURCES["coe_wards"], "vacancies": [v]})
    _socrata(net[0], "b4er-5rp2", 12, [12])
    rec = dl.download("coe_wards", tmp_path)
    assert rec["row_count"] == rec["expected_row_count"] == 12
    assert [v["seat_id"] for v in rec["vacancies"]] == ["council_ward:papastew"]


def test_paging_runs_until_a_short_page_and_orders_on_id(net, tmp_path, monkeypatch):
    routes, seen = net
    monkeypatch.setattr(dl, "PAGE", 3)
    _socrata(routes, "ut27-nrpn", 7, [3, 3, 1], fmt="csv")
    rec = dl.download("coe_parcels", tmp_path)
    assert rec["row_count"] == 7
    pages = [urllib.parse.parse_qs(urllib.parse.urlsplit(u).query) for u in seen if "/resource/ut27-nrpn.csv?" in u]
    assert [p["$offset"] for p in pages] == [["0"], ["3"], ["6"]]
    assert all(p["$order"] == [":id"] and p["$where"] == ["object_type='PARCEL'"] for p in pages)
    lines = (tmp_path / "coe_parcels" / "ut27-nrpn.csv").read_text().splitlines()
    assert lines[0] == "h1,h2" and len(lines) == 8


def test_truncated_download_fails_against_the_server_count(net, tmp_path):
    routes, _ = net
    _socrata(routes, "ut27-nrpn", 298453, [1000], fmt="csv")
    with pytest.raises(dl.DownloadError, match="server count"):
        dl.download("coe_parcels", tmp_path)


def test_fixed_count_mismatch_fails(net, tmp_path):
    routes, _ = net
    _socrata(routes, "b4er-5rp2", 13, [13])
    with pytest.raises(dl.DownloadError, match="expected 12"):
        dl.download("coe_wards", tmp_path)


def test_zero_rows_fails(net, tmp_path):
    routes, _ = net
    _socrata(routes, "ut27-nrpn", 0, [0], fmt="csv")
    with pytest.raises(dl.DownloadError, match="zero rows"):
        dl.download("coe_parcels", tmp_path)


def test_failure_keeps_the_previous_good_copy(net, tmp_path):
    routes, _ = net
    good = tmp_path / "coe_wards"
    good.mkdir()
    (good / "fetch.json").write_text("previous")
    _socrata(routes, "b4er-5rp2", 11, [11])
    with pytest.raises(dl.DownloadError):
        dl.download("coe_wards", tmp_path)
    assert (good / "fetch.json").read_text() == "previous"
    assert not (tmp_path / "coe_wards.partial").exists()


def test_zip_source_counts_shapefile_rows(net, tmp_path):
    routes, _ = net
    routes.append((lambda u: u.endswith(".zip"),
                   lambda u: (_shp_zip(343), {"last-modified": "Wed, 11 Sep 2024 16:00:00 GMT"})))
    routes.append((lambda u: u == dl.SOURCES["fed_ridings"]["landing_url"], lambda u: b"<html>"))
    rec = dl.download("fed_ridings", tmp_path)
    assert rec["row_count"] == 343 and rec["publisher_updated_at"] == "2024-09-11"
    assert rec["file"] == "inner/ED.shp"


def test_dead_landing_page_fails_and_keeps_the_previous_copy(net, tmp_path):
    routes, _ = net
    (tmp_path / "fed_ridings").mkdir()
    (tmp_path / "fed_ridings" / "fetch.json").write_text("previous")
    routes.append((lambda u: u.endswith(".zip"), lambda u: _shp_zip(343)))

    def gone(u):
        raise dl.DownloadError(f"HTTP 404 from {u}")
    routes.append((lambda u: u == dl.SOURCES["fed_ridings"]["landing_url"], gone))
    with pytest.raises(dl.DownloadError, match="404"):
        dl.download("fed_ridings", tmp_path)
    assert (tmp_path / "fed_ridings" / "fetch.json").read_text() == "previous"


def test_zip_source_with_wrong_count_fails(net, tmp_path):
    routes, _ = net
    routes.append((lambda u: u.endswith(".zip"), lambda u: _shp_zip(342)))
    with pytest.raises(dl.DownloadError, match="expected 343"):
        dl.download("fed_ridings", tmp_path)


def _arcgis(routes, count, n, truncated=False):
    layer = dl.SOURCES["ab_ridings"]["fetch_url"]
    routes.append((lambda u: u.startswith(f"{layer}/query?") and "returnCountOnly" in u,
                   lambda u: json.dumps({"count": count}).encode()))
    fc = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"EDNUMBER": str(i), "EDNAME": f"ED {i}"}, "geometry": None} for i in range(n)]}
    if truncated:
        fc["exceededTransferLimit"] = True
    routes.append((lambda u: u.startswith(f"{layer}/query?") and "f=geojson" in u, lambda u: json.dumps(fc).encode()))
    routes.append((lambda u: u == dl.SOURCES["ab_ridings"]["landing_url"], lambda u: b"<html>"))


def test_arcgis_source_writes_geojson_and_checks_the_service_count(net, tmp_path):
    routes, seen = net
    _arcgis(routes, 87, 87)
    rec = dl.download("ab_ridings", tmp_path)
    assert rec["row_count"] == rec["server_row_count"] == 87 and rec["licence"] == "Open Government Licence – Alberta"
    assert len(json.loads((tmp_path / "ab_ridings" / rec["file"]).read_text())["features"]) == 87
    assert any("outSR=4326" in u for u in seen)


@pytest.mark.parametrize("count,n,truncated,match", [
    (87, 80, False, "service count"), (87, 87, True, "truncated"), (86, 86, False, "expected 87")])
def test_arcgis_source_fails_short_truncated_or_miscounted(net, tmp_path, count, n, truncated, match):
    routes, _ = net
    _arcgis(routes, count, n, truncated)
    with pytest.raises(dl.DownloadError, match=match):
        dl.download("ab_ridings", tmp_path)


def test_network_errors_retry_but_http_errors_do_not(monkeypatch):
    monkeypatch.setattr(dl, "PAUSE_S", 0)
    calls = []

    def flaky(req, timeout, context):
        calls.append(req.full_url)
        raise urllib.error.URLError("reset")
    monkeypatch.setattr(dl.urllib.request, "urlopen", flaky)
    with pytest.raises(dl.DownloadError, match="after 3 tries"):
        dl._get("https://example.test/a")
    assert len(calls) == dl.RETRIES + 1

    calls.clear()

    def forbidden(req, timeout, context):
        calls.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(dl.urllib.request, "urlopen", forbidden)
    with pytest.raises(dl.DownloadError, match="HTTP 403"):
        dl._get("https://example.test/a")
    assert len(calls) == 1


def test_gateway_errors_retry_then_fail(monkeypatch):
    monkeypatch.setattr(dl, "PAUSE_S", 0)
    calls = []

    def gateway(req, timeout, context):
        calls.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, 504, "Gateway Timeout", {}, None)
    monkeypatch.setattr(dl.urllib.request, "urlopen", gateway)
    with pytest.raises(dl.DownloadError, match="HTTP 504"):
        dl._get("https://example.test/a")
    assert len(calls) == dl.RETRIES + 1


def test_main_reports_failure_with_exit_code(net, tmp_path):
    routes, _ = net
    _socrata(routes, "b4er-5rp2", 13, [13])
    assert dl.main(["coe_wards", "--out", str(tmp_path)]) == 1



def _epsb_page(wards):
    return "".join(f'<a href="/ourdistrict/board/trustees/ward-{w.lower()}/">Ward {w} - Trustee T{w}</a>'
                   for w in wards).encode()


@pytest.fixture
def epsb_one_vacancy(net, monkeypatch):
    """epsb_trustees with a single listed vacancy, whatever the live list holds."""
    v = {"seat_id": "public_school_ward:F", "name": "Ward F", "confirmed": "2026-11-03", "source_url": "https://x/"}
    monkeypatch.setitem(dl.SOURCES, "epsb_trustees", {**dl.SOURCES["epsb_trustees"], "vacancies": [v]})
    return net[0]


def test_a_listed_vacancy_lowers_the_expected_count_and_is_recorded(epsb_one_vacancy, tmp_path):
    epsb_one_vacancy.append((lambda u: "epsb.ca" in u, lambda u: _epsb_page("ABCDEGHI")))
    rec = dl.download("epsb_trustees", tmp_path)
    assert rec["row_count"] == rec["expected_row_count"] == 8
    assert [v["seat_id"] for v in rec["vacancies"]] == ["public_school_ward:F"]


def test_a_filled_vacancy_fails_until_its_entry_is_removed(epsb_one_vacancy, tmp_path):
    epsb_one_vacancy.append((lambda u: "epsb.ca" in u, lambda u: _epsb_page("ABCDEFGHI")))
    with pytest.raises(dl.DownloadError, match="9 rows, expected 8"):
        dl.download("epsb_trustees", tmp_path)


def test_a_vacancy_listed_under_its_confirmed_label_is_not_a_holder(epsb_one_vacancy, tmp_path, monkeypatch):
    v = {**dl.SOURCES["epsb_trustees"]["vacancies"][0], "listed_as": "TD and Trustee TI"}
    monkeypatch.setitem(dl.SOURCES["epsb_trustees"], "vacancies", [v])
    page = _epsb_page("ABCDEGHI") + b'<a href="/ourdistrict/board/trustees/ward-f/">Ward F - Trustee TD and Trustee TI</a>'
    epsb_one_vacancy.append((lambda u: "epsb.ca" in u, lambda u: page))
    assert dl.download("epsb_trustees", tmp_path)["row_count"] == 8


def test_a_vacancy_listed_under_another_name_still_fails(epsb_one_vacancy, tmp_path, monkeypatch):
    v = {**dl.SOURCES["epsb_trustees"]["vacancies"][0], "listed_as": "TD and Trustee TI"}
    monkeypatch.setitem(dl.SOURCES["epsb_trustees"], "vacancies", [v])
    page = _epsb_page("ABCDEGHI") + b'<a href="/ourdistrict/board/trustees/ward-f/">Ward F - Trustee New Person</a>'
    epsb_one_vacancy.append((lambda u: "epsb.ca" in u, lambda u: page))
    with pytest.raises(dl.DownloadError, match="9 rows, expected 8"):
        dl.download("epsb_trustees", tmp_path)


def test_every_vacancy_names_one_seat_and_cites_its_source():
    for sid, src in dl.SOURCES.items():
        seats = [v["seat_id"] for v in src.get("vacancies", [])]
        assert len(seats) == len(set(seats)), sid
        assert not seats or len(seats) < src["expected_row_count"], sid
        for v in src.get("vacancies", []):
            assert set(v) - {"listed_as"} == {"seat_id", "name", "confirmed", "source_url"}, sid
            assert v.get("listed_as", "x"), sid
            assert "listed_as" not in v or sid == "epsb_trustees", f"{sid}: only parse_epsb reads listed_as"
            assert v["seat_id"].count(":") == 1 and v["name"], sid
            assert v["source_url"].startswith("https://"), sid
            dt.date.fromisoformat(v["confirmed"])


def _mp_csv(n):
    return ("Name,End Date\n" + "".join(f"M{i},\n" for i in range(n))).encode()


@pytest.fixture
def no_pause(monkeypatch):
    slept = []
    monkeypatch.setattr(dl.time, "sleep", slept.append)
    return slept


def _refused(u):
    raise dl.BlockedError(f"HTTP 403 from {u}")


def test_a_refused_commons_download_tries_again_then_marks_it_blocked(net, tmp_path, no_pause):
    routes, seen = net
    routes.append((lambda u: "ourcommons.ca" in u, _refused))
    assert dl.main(["ca_mps", "--out", str(tmp_path)]) == 0
    assert (tmp_path / "ca_mps.blocked").read_text().endswith("HTTP 403 from " + dl.SOURCES["ca_mps"]["fetch_url"] + "\n")
    assert len(seen) == dl.BLOCKED_TRIES and no_pause == [dl.BLOCKED_PAUSE_S] * (dl.BLOCKED_TRIES - 1)
    assert not (tmp_path / "ca_mps").exists()


def test_a_refused_landing_page_keeps_the_fresh_file(net, tmp_path, no_pause):
    routes, _ = net
    routes.append((lambda u: u == dl.SOURCES["ca_mps"]["fetch_url"], lambda u: _mp_csv(37)))
    routes.append((lambda u: u == dl.SOURCES["ca_mps"]["landing_url"], _refused))
    assert dl.main(["ca_mps", "--out", str(tmp_path)]) == 0
    assert not (tmp_path / "ca_mps.blocked").exists()
    assert json.loads((tmp_path / "ca_mps" / "fetch.json").read_text())["row_count"] == 37


def test_a_later_success_clears_the_blocked_marker(net, tmp_path, no_pause):
    routes, _ = net
    tries = iter([_refused, lambda u: _mp_csv(37)])
    routes.append((lambda u: u == dl.SOURCES["ca_mps"]["fetch_url"], lambda u: next(tries)(u)))
    routes.append((lambda u: u == dl.SOURCES["ca_mps"]["landing_url"], lambda u: b"<html>"))
    (tmp_path / "ca_mps.blocked").write_text("old")
    assert dl.main(["ca_mps", "--out", str(tmp_path)]) == 0
    assert not (tmp_path / "ca_mps.blocked").exists()
    assert json.loads((tmp_path / "ca_mps" / "fetch.json").read_text())["row_count"] == 37


def test_a_403_from_any_other_source_still_fails_the_run(net, tmp_path, no_pause):
    routes, _ = net
    routes.append((lambda u: "epsb.ca" in u, _refused))
    assert dl.main(["epsb_trustees", "--out", str(tmp_path)]) == 1
    assert not (tmp_path / "epsb_trustees.blocked").exists()


def test_a_wrong_commons_count_still_fails_the_run(net, tmp_path, no_pause):
    routes, _ = net
    routes.append((lambda u: u == dl.SOURCES["ca_mps"]["fetch_url"], lambda u: _mp_csv(36)))
    routes.append((lambda u: u == dl.SOURCES["ca_mps"]["landing_url"], lambda u: b"<html>"))
    assert dl.main(["ca_mps", "--out", str(tmp_path)]) == 1
    assert not (tmp_path / "ca_mps.blocked").exists()
