"""Guards on src/build_address_index.py and on the committed index.

The two pip.js cross-checks (docs/SPEC_data_schema.md §9.5, checks 1 and 2)
need the downloaded sources and node, so they run inside the build. Here: the
pieces they rest on, and §9.5 check 4, the shape of what is committed."""
import csv
import importlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
ai = importlib.import_module("src.build_address_index")
bb = importlib.import_module("src.build_boundaries")

ADDR = REPO / "site" / "public" / "data" / "addresses"


def test_street_file_names():
    assert ai.street_file("124 STREET NW") == "124-street-nw.json"
    assert ai.street_file("MASKÊKOSIHK TRAIL NW") == "maskekosihk-trail-nw.json"
    assert ai.street_file("AUSTIN O'BRIEN ROAD NW") == "austin-o-brien-road-nw.json"


def _records(rows, layers_per_row, near=None):
    lon = np.array([-113.5 + i * 1e-4 for i in range(len(rows))])
    lat = np.array([53.5] * len(rows))
    x, y = lon * 1e5, lat * 1e5
    dist = {lid: np.array([r[j] for r in layers_per_row], object) for j, lid in enumerate(ai.LAYERS)}
    near = np.array(near if near is not None else [0] * len(rows))
    return ai.build_records(rows, lon, lat, x, y, dist, near)


def test_rows_of_one_address_in_the_same_districts_become_one_record():
    rows = [{"street_name": "A ST", "house_number": "1"}] * 3
    streets, split = _records(rows, [("w", "s", "c", "p", "f")] * 3, near=[0, 2, 1])
    (rec,) = streets["A ST"]["1"]
    assert rec[2:7] == ["w", "s", "c", "p", "f"]
    assert rec[7] == 3  # the near-edge bits of all its rows
    assert split == []


def test_split_address_keeps_every_district_set():
    rows = [{"street_name": "A ST", "house_number": "1"}] * 3
    streets, split = _records(rows, [("w", "s", "c", "p1", "f"), ("w", "s", "c", "p2", "f"), ("w", "s", "c", "p1", "f")])
    assert sorted(r[5] for r in streets["A ST"]["1"]) == ["p1", "p2"]
    assert len(split) == 1 and split[0][:3] == ("A ST", "1", 3)


def test_record_point_is_one_of_the_rows():
    rows = [{"street_name": "A ST", "house_number": "1"}] * 3
    streets, _ = _records(rows, [("w", "s", "c", "p", "f")] * 3)
    (rec,) = streets["A ST"]["1"]
    assert rec[1] in [round(-113.5 + i * 1e-4, ai.DECIMALS) for i in range(3)]


def test_two_parcel_tie_goes_to_the_first_row_whatever_the_float_noise():
    """Two parcels are exactly as far from their midpoint, but float rounding can make the
    second come out 4e-6 m² nearer (this pair does). The first row must win, or two machines
    publish different points (2026-10-16)."""
    rows = [{"street_name": "A ST", "house_number": "1"}] * 2
    lon, lat = np.array([-113.5, -113.4]), np.array([53.5, 53.5])
    x = np.array([35991.87375346119, 25551.182264861367])
    y = np.array([5940070.262173496, 5935762.866264385])
    dist = {lid: np.array(["d", "d"], object) for lid in ai.LAYERS}
    streets, _ = ai.build_records(rows, lon, lat, x, y, dist, np.array([0, 0]))
    (rec,) = streets["A ST"]["1"]
    assert rec[1] == -113.5


# --- §9.5 check 4: the committed files -----------------------------------------


@pytest.fixture(scope="module")
def committed():
    if not (ADDR / "streets.json").exists():
        pytest.skip("no committed index")
    layers = json.loads((REPO / "site" / "public" / "data" / "layers.json").read_text(encoding="utf-8"))
    ids = {}
    for layer in layers:
        fc = json.loads((REPO / "site" / "public" / "data" / layer["file"]).read_text(encoding="utf-8"))
        ids[layer["id"]] = {f["properties"]["district_id"] for f in fc["features"]}
    return json.loads((ADDR / "streets.json").read_text(encoding="utf-8")), layers, ids


def test_every_listed_street_has_its_file_and_no_file_is_unlisted(committed):
    streets, _, _ = committed
    listed = {f for _, f in streets}
    on_disk = {p.name for p in ADDR.glob("*.json")} - {"streets.json"}
    assert listed == on_disk
    assert len(listed) == len(streets)


def test_every_record_names_districts_that_exist_in_layer_order(committed):
    streets, layers, ids = committed
    order = [layer["id"] for layer in layers]
    assert order == ai.LAYERS
    for _, name in streets:
        for house, recs in json.loads((ADDR / name).read_text(encoding="utf-8")).items():
            assert house.isdigit() and recs
            for r in recs:
                assert len(r) == 8
                assert 53.3 < r[0] < 53.8 and -113.8 < r[1] < -113.2
                for lid, d in zip(order, r[2:7]):
                    assert d in ids[lid], (name, house, d)
                assert 0 <= r[7] < 32


def test_manifest_accounts_for_every_parcel_row(committed):
    text = (ADDR / "manifest.txt").read_text(encoding="utf-8")
    rows_in = int(text.split("parcel rows in: ")[1].split("\n")[0])
    accounted = int(text.split("parcel rows accounted for: ")[1].split("\n")[0])
    assert rows_in == accounted > 0


# --- data/source_disagreements.csv (TODO T-13) ------------------------------------

ROW = {"street": "A ST", "house_number": "1", "layer": "catholic_school_ward",
       "city_district": "catholic_school_ward:72", "other_district": "catholic_school_ward:73",
       "publisher": "Edmonton Catholic Schools", "city_source_url": "https://data.edmonton.ca/d/pwzf-sjj2",
       "source_url": "https://example.org/layer", "last_verified": "2026-12-05", "approved": "2026-12-05"}
IDS = {lid: {f"{lid}:{d}" for d in ("72", "73", "w")} for lid in ai.LAYERS}


def _disagreements(tmp_path, rows, catholic=("catholic_school_ward:72",)):
    p = tmp_path / "source_disagreements.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ai.DISAGREEMENT_FIELDS)
        w.writeheader()
        w.writerows(rows)
    recs = [[53.5, -113.5, "w", "s", c, "p", "f", 0] for c in catholic]
    return ai.read_disagreements(p, {"A ST": {"1": recs}}, IDS)


def test_a_disagreement_that_still_holds_is_published_without_the_approval_date(tmp_path):
    (e,) = _disagreements(tmp_path, [ROW])
    assert e["address"] == "1 A ST" and e["other_district"] == "catholic_school_ward:73"
    assert e["source_url"] and e["last_verified"] and "approved" not in e


def test_a_disagreement_stops_the_build_once_the_city_district_changes(tmp_path):
    with pytest.raises(bb.BuildError, match="now gives"):
        _disagreements(tmp_path, [ROW], catholic=("catholic_school_ward:73",))


@pytest.mark.parametrize("change, message", [
    ({"house_number": "2"}, "not in the address index"),
    ({"other_district": "catholic_school_ward:72"}, "not another district"),
    ({"approved": ""}, "empty approved"),
    ({"last_verified": "Dec 5"}, "YYYY-MM-DD"),
])
def test_a_disagreement_entry_that_does_not_hold_stops_the_build(tmp_path, change, message):
    with pytest.raises(bb.BuildError, match=message):
        _disagreements(tmp_path, [dict(ROW, **change)])


def test_committed_disagreements_are_the_csv_checked_against_the_committed_index(committed):
    streets, layers, ids = committed
    index = {s: json.loads((ADDR / f).read_text(encoding="utf-8")) for s, f in streets}
    published = json.loads((ADDR.parent / "disagreements.json").read_text(encoding="utf-8"))
    assert published == ai.read_disagreements(ai.DISAGREEMENTS, index, ids)
    assert published, "the three addresses of TODO T-13 are listed"
    seats = {r["seat_id"] for r in json.loads((ADDR.parent / "officeholders.json").read_text(encoding="utf-8"))}
    assert {e["other_district"] for e in published} <= seats, "every board ward shown has a trustee"


def test_a_board_layer_contributes_only_a_ward_id_and_a_link(committed):
    """The boards' ward layers state no licence (DECISIONS 2026-12-05, licence row): we
    publish the ward id at each listed address and a link to the layer, never geometry
    or other attributes read from it."""
    published = json.loads((ADDR.parent / "disagreements.json").read_text(encoding="utf-8"))
    allowed = {"address", "layer", "city_district", "other_district", "publisher", "city_source_url",
               "source_url", "last_verified"}
    assert all(set(e) == allowed for e in published)


def test_a_disagreement_listed_twice_stops_the_build(tmp_path):
    with pytest.raises(bb.BuildError, match="listed twice"):
        _disagreements(tmp_path, [ROW, dict(ROW, other_district="catholic_school_ward:w")])


def test_a_disagreement_not_rechecked_within_the_boundary_threshold_stops_the_build():
    import datetime
    e = [{"address": "1 A ST", "layer": "catholic_school_ward", "last_verified": "2026-06-01"}]
    ai.check_disagreement_age(e, 180, datetime.date(2026, 11, 28))  # 180 days: still fine
    with pytest.raises(bb.BuildError, match="not re-checked"):
        ai.check_disagreement_age(e, 180, datetime.date(2026, 11, 29))
