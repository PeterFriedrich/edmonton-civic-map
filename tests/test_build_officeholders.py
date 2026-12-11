"""src/build_officeholders.py: the parsers against markup copied from the live
pages (2026-10-16), each failing to an empty result when the layout changes, and
the committed officeholders.json against the committed boundary files."""
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from src import build_officeholders as bo  # noqa: E402
from src import download  # noqa: E402

DATA = REPO / "site" / "public" / "data"

EPSB = ('<h3>WARDS</h3>\n<p><a href="/ourdistrict/board/trustees/ward-a/">Ward A - Trustee Sherri O\'Keefe</a><br />'
        '<a href="/ourdistrict/board/trustees/ward-b/">Ward B - Trustee Linda Lindsay</a></p>'
        # the side menu links the same pages with ward letters only
        '<li><a href="/ourdistrict/board/trustees/ward-a/">Ward A</a></li>')
ECSD = ('<div class="editor-layoutItem"><p class="editor-paragraph"><img src="/images/x" alt="Trustee - Leah Fiorillo"/></p>'
        '<h3 class="editor-heading-h3" dir="ltr"><span style="white-space: pre-wrap;">Leah Fiorillo</span></h3>'
        '<p class="editor-paragraph" dir="ltr"><a class="editor-link" href="https://x.sharepoint.com/y"><b>'
        '<strong class="editor-text-bold">WARD 71</strong></b></a></p><div monaco-code-embed=""> <div class="row no-gutters">\n'
        '<a class="btn btn-primary btn-block btn-lg" href="https://www.ecsd.net/ward-71" style="display:block">Learn More</a>')
ASSEMBLY = ('<tr>\n<td>\n<img class="MemPhoto" src="/x/ph-mla0911.jpg" alt="Rakhi Pancholi"></td>\n<td>\n'
            '<a href="/members/members-of-the-legislative-assembly/member-information?mid=0911&legl=31&from=mla_home">'
            'Pancholi, Ms. Rakhi </a></td>\n<td>\nNDP</td>\n<td>\nEdmonton-Whitemud</td>\n</tr>'
            '<tr>\n<td>\n<img class="MemPhoto" src="/x/ph-mla0791.jpg" alt="Rachel Notley"></td>\n<td>\n'
            '<a href="/members/members-of-the-legislative-assembly/member-information?mid=0791&legl=31&from=mla_home">'
            'Notley, ECA, The Honourable Rachel </a></td>\n<td>\n&nbsp;</td>\n<td>\n'
            '<i style="color:brown"><span style="color:#fff;">z</span>Former Member</i></td>\n</tr>')
MLA_CSV = ('Date file created\r\n"2026-Oct-15 17:59:39 -06:00"\r\n\r\n'
           '"Constituency Number","Constituency Name","MLA Title","MLA First Name","MLA Middle Names","MLA Last Name","Caucus","Address Type","Address Type"\r\n'
           '"46","Edmonton-Whitemud","Ms.","Rakhi","","Pancholi","NDP","Legislature Office","Constituency Office"\r\n').encode()


def test_parse_epsb_reads_trustee_links_and_ignores_the_menu():
    assert bo.parse_epsb(EPSB, []) == {
        "A": ("Sherri O'Keefe", "https://www.epsb.ca/ourdistrict/board/trustees/ward-a/"),
        "B": ("Linda Lindsay", "https://www.epsb.ca/ourdistrict/board/trustees/ward-b/"),
    }


def test_parse_ecsd_pairs_the_name_heading_with_its_ward():
    assert bo.parse_ecsd(ECSD) == {"71": ("Leah Fiorillo", "https://www.ecsd.net/ward-71")}


def test_parse_assembly_list_skips_former_members():
    assert bo.parse_assembly_list(ASSEMBLY) == {"edmonton whitemud": ("0911", "Pancholi, Ms. Rakhi")}


def test_parse_mla_csv_skips_the_banner():
    rows = bo.parse_mla_csv(MLA_CSV)
    assert [(r["Constituency Number"], r["MLA Last Name"], r["Caucus"]) for r in rows] == [("46", "Pancholi", "NDP")]


@pytest.mark.parametrize("label, kept", [("Sherri O'Keefe", ["B"]), ("Sherri O'Keefe and Trustee X", ["A", "B"])])
def test_parse_epsb_drops_a_vacancy_only_under_its_exact_label(label, kept):
    v = {"seat_id": "public_school_ward:A", "listed_as": label}
    assert sorted(bo.parse_epsb(EPSB, [v])) == kept


@pytest.mark.parametrize("parse, page", [
    (lambda page: bo.parse_epsb(page, []), EPSB.replace(" - Trustee ", ": ")),
    (bo.parse_ecsd, ECSD.replace("<h3", "<h4").replace("</h3>", "</h4>")),
    (bo.parse_assembly_list, ASSEMBLY.replace("<td>", "<td class='x'>")),
])
def test_parsers_find_nothing_when_the_layout_changes(parse, page):
    assert parse(page) == {}


def test_page_download_fails_on_a_changed_layout(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "_get", lambda url: (EPSB.replace(" - Trustee ", ": ").encode(), {}))
    with pytest.raises(download.DownloadError, match="zero rows"):
        download.download("epsb_trustees", tmp_path)
    assert not (tmp_path / "epsb_trustees").exists()


def test_results_winners_counts_an_acclaimed_candidate_with_zero_votes():
    rows = [{"contest": "C", "wardname": "Ward 75", "candidatename": "SMITH, Ann", "votes": "0", "acclaimed": "Yes"},
            {"contest": "M", "wardname": "City-Wide", "candidatename": "A, B", "votes": "5", "acclaimed": "No"},
            {"contest": "M", "wardname": "City-Wide", "candidatename": "C, D", "votes": "9", "acclaimed": "No"}]
    assert bo.results_winners(rows) == {("C", "Ward 75"): "SMITH, Ann", ("M", "City-Wide"): "C, D"}
    assert bo.given_surname("O'KEEFE, Sherri") == "Sherri O'Keefe"


def test_norm_joins_the_spellings_sources_use():
    assert bo.norm("Ward pihêsiwin ᐱᐦᐁᓯᐏᐣ".removeprefix("Ward ")) == bo.norm("pihêsiwin")
    assert bo.norm("O-day’min") == bo.norm("O-day'min")
    assert bo.norm("Sherwood Park—Fort Saskatchewan") == bo.norm("Sherwood Park-Fort Saskatchewan")


def test_a_name_mismatch_passes_only_when_approved():
    variants = bo.load_variants()
    assert bo.same_person("council_ward:pihesiwin", "Mike Elliott", "Michael Elliott", variants)
    assert not bo.same_person("council_ward:dene", "Mike Elliott", "Michael Elliott", variants)
    assert not bo.same_person("council_ward:pihesiwin", "Mike Elliott", "Someone Else", variants)


def test_committed_officeholders_cover_every_district_once():
    rows = json.loads((DATA / "officeholders.json").read_text(encoding="utf-8"))
    districts = set()
    for layer in json.loads((DATA / "layers.json").read_text(encoding="utf-8")):
        fc = json.loads((DATA / layer["file"]).read_text(encoding="utf-8"))
        districts |= {f["properties"]["district_id"] for f in fc["features"]}
    seats = [r["district_id"] for r in rows if r["district_id"]]
    assert sorted(seats) == sorted(districts)
    assert [r["seat_id"] for r in rows if r["district_id"] is None] == ["edmonton_council:mayor"]
    assert len({r["seat_id"] for r in rows}) == len(rows)
    for r in rows:
        assert r["source_url"] and r["last_verified"], r["seat_id"]
        assert r["vacant"] == (r["name"] is None), r["seat_id"]
        assert r["vacant"] or r["contact_url"], r["seat_id"]
        assert r["cross_check"] is None or r["cross_check"]["agrees"], r["seat_id"]
        # The results check the mayor and trustees; only a listed mid-term change skips it.
        if not r["vacant"] and (r["seat_id"] == "edmonton_council:mayor" or r["body"].endswith("_schools")):
            listed = r["seat_id"] in bo.load_midterm()
            assert r["cross_check"] == (None if listed else {"source_id": "coe_election_results_2025", "agrees": True}), r["seat_id"]
        # Affiliation only on MLA and MP rows (docs/SPEC_data_schema.md §7 point 1)
        if r["body"] not in ("legislative_assembly_of_alberta", "house_of_commons"):
            assert r["affiliation"] is None, r["seat_id"]


def _seat(seat_id, vacant, source_id="epsb_trustees"):
    return {"seat_id": seat_id, "vacant": vacant, "source_id": source_id}


@pytest.mark.parametrize("rows, listed, problem", [
    ([_seat("public_school_ward:F", True)], ["public_school_ward:F"], None),
    ([_seat("public_school_ward:G", True)], ["public_school_ward:F"], "public_school_ward:G: vacant but not"),
    ([_seat("public_school_ward:F", False)], ["public_school_ward:F"], "public_school_ward:F: in epsb_trustees vacancies but has a holder"),
    ([_seat("provincial_riding:1", False, "ab_mlas")], ["provincial_riding:67"], None),  # listed seat off the map
])
def test_vacant_seats_must_match_the_listed_vacancies(rows, listed, problem):
    meta = {"id": "epsb_trustees" if rows[0]["source_id"] == "epsb_trustees" else "ab_mlas",
            "vacancies": [{"seat_id": s} for s in listed]}
    got = bo.vacancy_problems(rows, [meta])
    assert (got == []) if problem is None else (len(got) == 1 and got[0].startswith(problem))


def test_committed_vacant_seats_are_the_listed_vacancies():
    rows = json.loads((REPO / "site" / "public" / "data" / "officeholders.json").read_text())
    listed = {v["seat_id"] for src in download.SOURCES.values() for v in src.get("vacancies", [])}
    assert {r["seat_id"] for r in rows if r["vacant"]} == listed & {r["seat_id"] for r in rows}


def _published(tmp_path, rows, limit=45):
    (tmp_path / "officeholders.json").write_text(json.dumps(rows))
    (tmp_path / "staleness.json").write_text(json.dumps({"officeholders_days": limit}))
    return tmp_path


def _mp(did, verified):
    return {"seat_id": did, "body": "house_of_commons", "district_id": did, "last_verified": verified}


def test_a_refused_commons_download_keeps_the_published_mp_rows(tmp_path):
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    pub = _published(tmp_path, [_mp("federal_riding:1", today), {"body": "edmonton_council", "district_id": None}])
    assert bo._published_mp_rows(pub, {"federal_riding:1": "A", "provincial_riding:2": "B"}) == [_mp("federal_riding:1", today)]


@pytest.mark.parametrize("verified, names, match", [
    ("2000-01-01", {"federal_riding:1": "A"}, "days old"),
    (None, {"federal_riding:1": "A", "federal_riding:2": "B"}, "do not match"),
])
def test_kept_mp_rows_stop_the_build_when_stale_or_mismatched(tmp_path, verified, names, match):
    pub = _published(tmp_path, [_mp("federal_riding:1", verified or dt.datetime.now(dt.timezone.utc).date().isoformat())])
    with pytest.raises(bo.BuildError, match=match):
        bo._published_mp_rows(pub, names)


def test_kept_mp_rows_need_a_published_file(tmp_path):
    with pytest.raises(bo.BuildError, match="no published"):
        bo._published_mp_rows(tmp_path, {"federal_riding:1": "A"})


def test_the_blocked_marker_wins_over_an_older_raw_copy(tmp_path):
    (tmp_path / "ca_mps").mkdir()
    (tmp_path / "ca_mps" / "fetch.json").write_text(json.dumps({"file": "members.csv"}))
    (tmp_path / "ca_mps" / "members.csv").write_text("old")
    assert bo._load_unless_blocked(tmp_path, "ca_mps")[1] == b"old"
    (tmp_path / "ca_mps.blocked").write_text("x")
    assert bo._load_unless_blocked(tmp_path, "ca_mps") == (None, None)


def test_kept_mp_rows_need_at_least_one_row(tmp_path):
    with pytest.raises(bo.BuildError, match="no MP rows"):
        bo._published_mp_rows(_published(tmp_path, []), {})


# --- a whole build on a small synthetic raw folder: one seat per body ------------

def _raw(tmp_path, mayor="Alex Mayor", epsb="Fran Trustee"):
    """Raw sources and one boundary file for five seats plus the mayor. The 2025
    results name Alex Mayor, Fran Trustee and Cam Catholic; `mayor` and `epsb`
    are who the sources of record name now."""
    raw = tmp_path / "raw"
    contacts = "electoral_area,first_name,last_name,url\n" + f"City-Wide,{mayor.replace(' ', ',', 1)},https://x/mayor\n"
    contacts += "Ward Papastew,Pat,Ward,https://x/papastew\n" + "".join(f"Ward X{i},A,B,https://x/{i}\n" for i in range(11))
    bodies = {
        "coe_wards": json.dumps({"features": [{"properties": {"name_1": "Papastew", "councillor": "Pat Ward"}}]}),
        "coe_council_contacts": contacts,
        "coe_election_results_2025": ("contest,wardname,candidatename,votes,acclaimed\n"
                                      'Mayor,City-Wide,"MAYOR, Alex",100,No\n'
                                      'Edmonton School Division,Ward F,"TRUSTEE, Fran",50,No\n'
                                      'Edmonton Catholic Separate School Division,Ward 76,"CATHOLIC, Cam",40,No\n'),
        "epsb_trustees": f'<a href="/ourdistrict/board/trustees/ward-f/">Ward F - Trustee {epsb}</a>',
        "ecsd_trustees": '<h3>Cam Catholic</h3><p>WARD 76</p><a href="https://www.ecsd.net/ward-76">',
        "ab_mlas": MLA_CSV.decode(),
        "ab_mla_list": ASSEMBLY,
        "ca_mps": "Person ID,First Name,Last Name,Constituency,Political Affiliation,End Date\n1,Morgan,Member,Edmonton Centre,Party,\n",
    }
    for sid, body in bodies.items():
        (raw / sid).mkdir(parents=True)
        (raw / sid / "body").write_text(body, encoding="utf-8")
        meta = {"id": sid, "file": "body", "landing_url": f"https://x/{sid}", "retrieved_at": "2026-12-10T00:00:00+00:00",
                "expected_row_count": 1, "vacancies": []}
        (raw / sid / "fetch.json").write_text(json.dumps(meta), encoding="utf-8")
    seats = {"council_ward:papastew": "Papastew", "public_school_ward:F": "EPSB Ward F", "catholic_school_ward:76": "Ward 76",
             "provincial_riding:46": "Edmonton-Whitemud", "federal_riding:48015": "Edmonton Centre"}
    layer = tmp_path / "districts.geojson"
    layer.write_text(json.dumps({"features": [{"properties": {"district_id": k, "name": v}} for k, v in seats.items()]}))
    return raw, [{"id": "all", "_path": layer}]


def _midterm(seat_id, name):
    return {seat_id: {"seat_id": seat_id, "name": name, "changed": "2027-02-01",
                      "source_url": "https://x/by-election", "approved": "2027-02-02"}}


def _build(tmp_path, variants=frozenset(), midterm=None, **holders):
    raw, layers = _raw(tmp_path, **holders)
    return {r["seat_id"]: r for r in bo.build(raw, layers, set(variants), tmp_path, midterm or {})}


@pytest.mark.parametrize("seat_id, holders", [
    ("public_school_ward:F", {"epsb": "New Person"}),
    ("edmonton_council:mayor", {"mayor": "New Person"}),
])
def test_a_listed_midterm_change_publishes_no_cross_check(tmp_path, seat_id, holders):
    rows = _build(tmp_path, midterm=_midterm(seat_id, "New Person"), **holders)
    assert rows[seat_id]["name"] == "New Person" and rows[seat_id]["cross_check"] is None
    results = {"source_id": "coe_election_results_2025", "agrees": True}
    assert [s for s in ("public_school_ward:F", "edmonton_council:mayor", "catholic_school_ward:76")
            if rows[s]["cross_check"] != results] == [seat_id]


@pytest.mark.parametrize("holders, seat_id", [({"epsb": "New Person"}, "public_school_ward:F"),
                                              ({"mayor": "New Person"}, "edmonton_council:mayor")])
def test_an_unlisted_midterm_change_stops_the_build(tmp_path, holders, seat_id):
    # docs/FINDINGS_officeholders.md E4/E5
    with pytest.raises(bo.BuildError, match=f"{seat_id}: 'New Person'"):
        _build(tmp_path, **holders)


def test_a_name_variant_for_a_listed_seat_stops_the_build(tmp_path):
    # docs/FINDINGS_officeholders.md E5b: a variant would publish agrees: true
    # against results that name someone else.
    variants = {("public_school_ward:F", bo.norm("New Person"), bo.norm("Fran Trustee"))}
    with pytest.raises(bo.BuildError, match="public_school_ward:F: in both name_variants.csv and midterm_changes.csv"):
        _build(tmp_path, variants, _midterm("public_school_ward:F", "New Person"), epsb="New Person")


@pytest.mark.parametrize("holders", [{}, {"epsb": "Third Person"}])
def test_a_listed_change_whose_holder_is_not_the_listed_name_stops_the_build(tmp_path, holders):
    # listed before the source changed, or the seat changed again since
    with pytest.raises(bo.BuildError, match="public_school_ward:F: midterm_changes.csv lists 'New Person'"):
        _build(tmp_path, midterm=_midterm("public_school_ward:F", "New Person"), **holders)


def test_a_listed_holder_the_results_already_name_stops_the_build(tmp_path):
    # an entry for the 2025 winner turns off a check that would pass
    with pytest.raises(bo.BuildError, match="public_school_ward:F: .*the entry should come out"):
        _build(tmp_path, midterm=_midterm("public_school_ward:F", "Fran Trustee"))


@pytest.mark.parametrize("seat_id", ["council_ward:papastew", "provincial_riding:46", "public_school_ward:Z"])
def test_a_listed_seat_not_checked_against_the_results_stops_the_build(tmp_path, seat_id):
    with pytest.raises(bo.BuildError, match=f"{seat_id}: in midterm_changes.csv but not a seat checked"):
        _build(tmp_path, midterm=_midterm(seat_id, "Pat Ward"))


@pytest.mark.parametrize("text, problem", [
    ("public_school_ward:F,New Person,2027-02-01,,2027-02-02,\n", "has no source_url"),
    ("public_school_ward:F,New Person,2027-02-01,https://x,2027-02-02,\n" * 2, "listed twice"),
    ("public_school_ward:F,New Person,2027-02-01,https://x,2027-02-02,\npublic_school_ward:F ,New Person,2027-02-01,https://x,2027-02-02,\n", "listed twice"),
    ("public_school_ward:F,New Person,soon,https://x,2027-02-02,\n", "YYYY-MM-DD"),
    ("public_school_ward:F,New Person,2025-10-01,https://x,2027-02-02,\n", "changed <= approved"),
    ("public_school_ward:F,New Person,2027-02-03,https://x,2027-02-02,\n", "changed <= approved"),
])
def test_every_midterm_change_is_complete_and_listed_once(tmp_path, text, problem):
    path = tmp_path / "midterm_changes.csv"
    path.write_text("seat_id,name,changed,source_url,approved,note\n" + text, encoding="utf-8")
    with pytest.raises(bo.BuildError, match=problem):
        bo.load_midterm(path)


def test_committed_midterm_changes_load():
    bo.load_midterm()


def _build_with(tmp_path, sid, old, new):
    raw, layers = _raw(tmp_path)
    body = raw / sid / "body"
    assert old in body.read_text(encoding="utf-8")
    body.write_text(body.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    return {r["seat_id"]: r for r in bo.build(raw, layers, set(), tmp_path, {})}


# docs/FINDINGS_officeholders.md E6: the surname matched as a substring of the
# whole listed name, so a new member whose surname contains the old one passed.
@pytest.mark.parametrize("listed", ["Pancholison, Mr. Different", "Smith, Ms. Pancholi"])
def test_the_mla_cross_check_needs_the_whole_listed_surname(tmp_path, listed):
    with pytest.raises(bo.BuildError, match="provincial_riding:46: 'Rakhi Pancholi'"):
        _build_with(tmp_path, "ab_mla_list", "Pancholi, Ms. Rakhi", listed)


def test_the_mla_cross_check_ignores_post_nominals_after_the_surname(tmp_path):
    # contacts.csv gives two surnames as "Amery, KC" (2026-11-03)
    rows = _build_with(tmp_path, "ab_mlas", '"Pancholi","NDP"', '"Pancholi, KC","NDP"')
    assert rows["provincial_riding:46"]["cross_check"] == {"source_id": "ab_mla_list", "agrees": True}


# T-22 (docs/FINDINGS_officeholders.md E1): a blank councillor built as vacant
# with no one confirming it; now it needs a coe_wards vacancies entry like the
# other bodies.
def _blank_councillor(tmp_path, listed):
    raw, layers = _raw(tmp_path)
    body = raw / "coe_wards" / "body"
    body.write_text(body.read_text(encoding="utf-8").replace('"Pat Ward"', '""'), encoding="utf-8")
    meta = json.loads((raw / "coe_wards" / "fetch.json").read_text(encoding="utf-8"))
    if listed is None:
        del meta["vacancies"]
    else:
        meta["vacancies"] = [{"seat_id": s} for s in listed]
    (raw / "coe_wards" / "fetch.json").write_text(json.dumps(meta), encoding="utf-8")
    return lambda: {r["seat_id"]: r for r in bo.build(raw, layers, set(), tmp_path, {})}


def test_an_unlisted_council_vacancy_stops_the_build(tmp_path):
    with pytest.raises(bo.BuildError, match="council_ward:papastew: vacant but not in coe_wards vacancies"):
        _blank_councillor(tmp_path, [])()


def test_a_listed_council_vacancy_publishes_vacant(tmp_path):
    rows = _blank_councillor(tmp_path, ["council_ward:papastew"])()
    assert rows["council_ward:papastew"]["vacant"] is True


def test_a_ward_download_without_a_vacancies_list_stops_the_build(tmp_path):
    with pytest.raises(bo.BuildError, match="coe_wards fetch.json has no vacancies list"):
        _blank_councillor(tmp_path, None)()
