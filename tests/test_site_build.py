"""scripts/check_dist.mjs, the build guard that stands in for cache-busting
stamps (docs/WEB_CACHE_BUSTING.md "Guard it"): passes a good dist, and fails a
dist with an unhashed script or with published data missing or changed."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


def run(dist, public):
    return subprocess.run(["node", str(REPO / "scripts" / "check_dist.mjs"), str(dist), str(public)],
                          capture_output=True, text=True)


@pytest.fixture
def site(tmp_path):
    public = tmp_path / "public" / "data"
    public.mkdir(parents=True)
    for name in ["layers.json", "staleness.json", "disagreements.json", "buildings.pmtiles", "terrain.pmtiles", "addresses/streets.json"]:
        (public / name).parent.mkdir(parents=True, exist_ok=True)
        (public / name).write_text(name)
    (public.parent / "licenses").mkdir()
    for lib in ["maplibre-gl", "pmtiles"]:
        (public.parent / "licenses" / f"{lib}.txt").write_text(lib)
    dist = tmp_path / "dist"
    shutil.copytree(tmp_path / "public", dist)
    (dist / "assets").mkdir()
    (dist / "assets" / "index-Bh1Xiy5i.js").write_text("")
    (dist / "assets" / "index-DBE96hFo.css").write_text("")
    (dist / "index.html").write_text(
        '<link rel="stylesheet" href="./assets/index-DBE96hFo.css">'
        '<script type="module" src="./assets/index-Bh1Xiy5i.js"></script>')
    return dist, tmp_path / "public"


def test_check_dist_passes_a_good_build(site):
    r = run(*site)
    assert r.returncode == 0, r.stderr


def test_check_dist_flags_an_unhashed_file(site):
    dist, public = site
    (dist / "assets" / "app.js").write_text("")
    r = run(dist, public)
    assert r.returncode == 1 and "unhashed asset: assets/app.js" in r.stderr


def test_check_dist_flags_published_data_missing_or_changed(site):
    dist, public = site
    (dist / "data" / "layers.json").write_text("stale")
    (dist / "data" / "terrain.pmtiles").unlink()
    r = run(dist, public)
    assert r.returncode == 1
    assert "changed in" in r.stderr and "data/layers.json" in r.stderr
    assert "missing from" in r.stderr and "data/terrain.pmtiles" in r.stderr


def test_about_page_links_every_source():
    """The about page names every source the build downloads (src/download.py)."""
    sys.path.insert(0, str(REPO))
    from src import download
    page = (REPO / "site" / "about.html").read_text(encoding="utf-8")
    for sid, s in download.SOURCES.items():
        url = f"{download.SOCRATA}/d/{s['dataset']}" if s["kind"] == "socrata" else s.get("landing_url", s["fetch_url"])
        assert f'href="{url}"' in page, f"{sid}: {url} is not linked on site/about.html"


@pytest.mark.parametrize("licence", ["City of Edmonton", "Alberta", "Canada"])
def test_about_page_carries_each_prescribed_attribution_verbatim(licence):
    """Each OGL prescribes this exact sentence when the provider gives none of its own
    (read from each licence 2026-10-16); a reworded credit is not compliance."""
    text = re.sub(r"<[^>]+>", "", (REPO / "site" / "about.html").read_text(encoding="utf-8"))
    assert f"Contains information licensed under the Open Government Licence – {licence}." in text


# DECISIONS 2026-12-11: the map opens fitted to the city (about z8.9 on a phone),
# so the building tiles must start at or below the map's minZoom or the opening
# view has none. PMTiles v3 header: min zoom is byte 100.
def test_building_tiles_start_at_the_maps_min_zoom():
    min_zoom = float(re.search(r"minZoom: ([\d.]+)", (REPO / "site" / "src" / "map.js").read_text()).group(1))
    header = (REPO / "site" / "public" / "data" / "buildings.pmtiles").read_bytes()[:127]
    assert header[:8] == b"PMTiles\x03"
    assert header[100] <= min_zoom
