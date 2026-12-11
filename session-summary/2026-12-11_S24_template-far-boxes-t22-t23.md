# Session handoff: 2026-12-11, S24. Template pull; far-zoom boxes shipped; T-22 and T-23

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-12-11, S24.
- **PRs:**
  - #134 (template update) merged. 34f5ac3 is on origin/master (`merge-base --is-ancestor` checked).
  - #135 (far-zoom boxes) merged. 586b5e4 is on origin/master (checked). The Pages deploy succeeded.
  - **#136 (T-22, T-23) is OPEN**, waiting on the owner. It changes `src/`, so it is not self-mergeable.
  - This handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:**
  - read S23;
  - evaluate the template update;
  - explain the far-zoom building trial and ship the owner's choice;
  - do T-22 and T-23.

## 2. Current State
### ✅ Completed
- **Owner-run checks at session start:** none passed. `grep -c "NOT SENT" docs/DATA_ISSUES.md` is still 7, and the community-league answer is not recorded. The owner answered only about the template and the buildings.
- **Template 7c43fbf → 7042c8e, #134, merged.** All three files were taken, with no conflicts:
  - `tools/todo_archive.py`: an unmarked closed item gets `archived <date>`;
  - its tests;
  - `docs/CLAUDE_WEB.md`: the Research-mode note.
  - Putting the old fallback back turned 2 tests red.
- **Far-zoom boxes, #135, merged.**
  - The owner chose boxes: outlines and boxes look the same zoomed out, and boxes are smaller.
  - `prototype/rooflines.py` now also writes a box (`shapely.oriented_envelope`) with tippecanoe `{"minzoom": 8|9, "maxzoom": 9}` for each footprint ≥ 6,400 m² (z8) or ≥ 1,600 m² (z9). The constant is `FAR_MIN_AREA`. The build is `-Z8 -z15`.
  - `buildings.pmtiles`: z8 is 2 tiles and 6,371 bytes, z9 is 1 tile and 39,201 bytes. The z10–z15 tiles are byte-identical to the 2026-10-14 build (compared tile by tile, raw and decompressed). The total is 28,064,309 bytes of tiles.
  - The manifest is updated. Its `tiles_sha256` method is now stated in the file; the old value's method was never recorded and couldn't be reproduced.
  - Removed: `prototype/far_buildings.py`, both `buildings-far-*.pmtiles` and their manifests, and the test page's three comparison buttons. "Whole city" stays.
  - Guard: `tests/test_site_build.py::test_building_tiles_start_at_the_maps_min_zoom` checks the PMTiles header byte 100 against `minZoom` in `site/src/map.js`. It is red on the old z10 file.
  - Headless 390 px screenshots: the opening view shows the faint boxes now and nothing with the old file.
  - Docs: a DECISIONS row dated 2026-12-11; the `prototype/README.md` z8/z9 section rewritten; a note under T-8; the owner-run line archived.
  - **New T-25:** a trial of suburb block masses at z10–z12. The owner noticed that the suburbs blank out zoomed out because houses fall under the size cut-offs. Buffer-merge-shrink, at the median height.
- **T-22 and T-23, #136, OPEN.**
  - **T-23:** `surname()` in `src/build_officeholders.py` cuts at the first comma and normalises. The check is now `f" {surname(contacts)} " in f" {surname(listed)} "`. Real `contacts.csv` has "Amery, KC" and "Jean, KC" as last names, which is why both sides are cut.
  - **T-22:**
    - `SOURCES["coe_wards"]["vacancies"] = []`.
    - `_expected()` subtracts vacancies for `kind == "page"` only, because the ward count is 12 polygons.
    - `download()` records `vacancies` for page sources or any source that declares them.
    - `build()` raises if `coe_wards` `fetch.json` lacks `vacancies`, and passes `wards_meta` to `vacancy_problems`.
  - Tests:
    - in `tests/test_build_officeholders.py`, `_build_with`, the E6 cases, the post-nominal case and `_blank_councillor` (unlisted, listed, missing list);
    - in `tests/test_download.py`, a council vacancy is recorded and leaves the count at 12.
  - Every guard was broken on purpose and went red. Real raw data, using a scratch copy with `vacancies: []` added, rebuilt all 71 seats unchanged (`last_verified` excluded).
  - Docs: a DECISIONS row dated 2026-12-11 for T-22; `data/DATA.md` "Office holders in use" and the MLA "Use" line; `docs/SPEC_data_schema.md` §2. T-22 and T-23 are archived.

### ⚠️ In Progress
- Nothing mid-edit. #136 is waiting on the owner's merge.

### ❌ Blocking Issues
- None. No open issues.

## 3. Technical Learnings
- **The local `data/raw/coe_wards/fetch.json` (2026-10-21) has no `vacancies` key.** After #136, a local `python -m src.build_officeholders` stops with "coe_wards fetch.json has no vacancies list" until `python -m src.download` runs again. CI's refresh downloads every source, so it is unaffected.
- **Folding low-zoom stand-ins into one PMTiles:** give the features `minzoom`/`maxzoom` in the `tippecanoe` member and lower `-Z`. The z≥10 tiles came out byte-identical, so the change can be proven by a tile-by-tile comparison: `pmtiles.reader.all_tiles(MmapSource(f))`.
- **The PMTiles v3 header** has min zoom at byte 100 and max zoom at byte 101. No library is needed.
- **Headless screenshot of the main map:** the map is below the fold at 390×844, so screenshot `.maplibregl-canvas`, not the page. `npx vite preview --port 4173` serves at `/`, not `/edmonton-civic-map/`.
- **`.venv` has `certifi`; `python3.12` doesn't.** For curl: `--cacert "$(.venv/bin/python -c 'import certifi;print(certifi.where())')"`.
- `make_brief.py --write` is needed whenever a DECISIONS row is added. `test_committed_brief_is_current` catches it.
- On disk: 5.1 GB free after deleting the scratch.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project** (#135 changed it):
   docs/BRIEF.md
   After #136 merges, also:
   docs/SPEC_data_schema.md
   data/DATA.md
2. **#136:** check its state. Once it has merged, confirm with `git merge-base --is-ancestor <merge sha> origin/master`. Then refresh the local raw data (`python -m src.download`, about 30 s and 43 MB) so local builds work.
3. **T-20 plan** (a weekly `contact_url` check in `refresh.yml`). It changes CI, so propose it first. Match the surname as a whole word in the page body. It costs about 70 requests at a 1.5 s pace.
4. **Monday 2026-12-14 refresh:** check `gh run list --workflow refresh.yml`, the recheck job, the MP-refused step, and that `disagreements.json` is unchanged. It is the first run to load `midterm_changes.csv` and, if #136 has merged, the `coe_wards` vacancies. Both should change nothing.
5. **T-25 trial** (suburb block masses), when the owner wants it. It needs the rooflines re-download (about 3 min and 400 MB of scratch; run `df -h /` first) and the build venv (§5).
6. **Still waiting on the owner:**
   - the City defect report (7 NOT SENT rows);
   - the league request;
   - the T-3 emails (the draft is kept in the S23 scratch with a `KEEP` file);
   - T-24's wording;
   - the picker tick.
7. **Carried from S23:**
   - when Ward F is filled, remove its `vacancies` entry and add a `midterm_changes.csv` row in one PR;
   - 2027-01-04, the first `recheck` issue, which is the C469B ward report;
   - the README licence table doesn't list `data/source_disagreements.csv` (a one-word PR).

## 5. Restoration Procedure
- Run `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`. Then run `gh issue list --state open`, `gh pr list` and `gh run list --status failure --limit 5`. The last failures, from 2026-11-25, are old.
- Checks, with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q`: 362 on master after #134 and #135; #136 adds 10.
  - `tools/todo_ids.py`.
  - `scripts/make_brief.py --check`.
  - `scripts/check_doc_citations.py`: 21 warnings is the baseline.
  - `check_assumptions.py`.
  - `check_decisions_log.py --root .`.
  - `check_fit_table.py`.
  - `check_requirements.py`.
- Site: `npx vite build && node scripts/check_dist.mjs dist site/public`, then delete `dist/`.
- Building tools: `python3.12 -m venv <scratch>/venv && <scratch>/venv/bin/pip install tippecanoe==2.72.0 'shapely>=2.1' numpy pmtiles`. Then run `prototype/rooflines.py <dir>` and the tippecanoe command in the buildings manifest.
