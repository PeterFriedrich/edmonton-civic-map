# Session handoff: 2026-11-30 to 2026-12-03, S16. Template pull, T-16 parcels across district lines

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-11-30 to 2026-12-03, S16. PRs #110 and #111 (owner merged both), plus this handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:**
  - took the template update the session-start notice offered
  - did T-16, parcels that lie across a district line, which was S15's next measurement

## 2. Current State
### ✅ Completed
- **PR #110: template pull 12893bf → 288a0d6.** Merge commit 40687dd is on origin/master; I checked with `merge-base --is-ancestor`.
  - Took all six files, with no declines:
    - `tools/todo_archive.py`: keeps the blank line before the next `###` (template T-24), and keeps a bare-ID item's text in its Done stub
    - `tools/todo_ids.py`: exempts a struck-through `~~**Owner runs:**` line
    - `tests/test_todo_archive.py` (new) and `tests/test_todo_ids.py` (+2 tests)
    - `.gitignore`: `.claude/worktrees/`
    - `CLAUDE.md`: "`git fetch` first" on the `session-summary/` line
  - **Conflicts:** `CLAUDE.md` and `.gitignore` each came back as one conflict block. I took the template's new lines and kept the project's own: the three SPEC lines and `prototype/` in `CLAUDE.md`; `dist/`, `test-results/` and `playwright-report/` in `.gitignore`.
  - The fit table is unchanged.
  - **Break test:** with master's old `todo_archive.py` put back, 2 of the new tests failed.
- **PR #111: T-16 closed, DA-6 ACCEPTED.** Head 487e76c, merge bb6e813, on origin/master (checked).
  - **Source:** the open-data portal publishes parcel **centroids** only: `774r-kpz5`, `9tyx-zfd4`, `dm3i-bp8w` and `78hg-w763`, with `area` and a point. Their descriptions say the City stopped publishing parcel polygons on 2021-11-01, and AltaLIS now provides them.
  - **Polygons used:** the City GIS layer `V_PARCEL_TITLE_RELATIONS` at `https://gis.edmonton.ca/arcgisintegration/rest/services/WebSharedLayers/ControlledGeometryClickable/FeatureServer/0`. It has 283,684 polygons and states no licence. As with the community-league layer, it was measured in scratch only and no geometry was committed.
  - **Method:** each polygon was intersected with each layer at full resolution, using `bb.read_layer` on `data/raw`. Those raw files' sha256 equal the 2026-11-30 publish manifest's. Addresses came from the published index (289,025 records).
  - **Alignment check:** the layer's `WARD_NAME` agrees with our council ward at every parcel's representative point, except the 15 parcels the City lists in two wards. For each of those 15, our ward is one of the two.
  - **Result:** the full table and every address are in `data/DATA.md`, "Parcel polygons — City GIS service".
    - **23 addresses** have their point on the smaller part of a parcel that crosses a line. Most are railway (`Blk RLY`), right-of-way (`Blk RW`), rural or very large parcels.
    - **77 house lots** (under 2,000 m²) are cut by a riding line, with the point on the larger side: 64 federal (20 Avenue SW, Kimball Crescent SW and others) and 13 provincial (around 156 Street SW).
    - Council and school lines cut no house lot.
    - 15928 Manning Drive NW, which the audit named, crosses nothing.
  - **Owner's decision in session:** ACCEPTED, record only. The site shows nothing new. Recorded in:
    - `docs/DECISIONS.md`, row 2026-12-01, `[unverifiable]`
    - `docs/ASSUMPTIONS.md` DA-6
  - **TODO:** T-16 archived, with a stub reading DONE 2026-12-01.
- **Housekeeping:**
  - Deleted the local branches `template-288a0d6` and `t16-parcels-across-lines`.
  - Deleted the scratch parcel download (117 MB).
  - Archived S13.
- **Observed, not mine:** scheduled refresh run 46532186880 (2026-11-30 22:57 UTC, event `schedule`) landed on its own through PR #109, merged as a6bec81. So a scheduled run has already landed through the PR route. The S15 addendum expected a same-day run to have nothing to commit, but this one committed "diff check passed". I didn't look into why.

### ⚠️ In Progress
- Nothing is mid-edit.

### ❌ Blocking Issues
- None. There are no open issues, and no open PRs apart from this handoff's.

## 3. Technical Learnings
- **`gis.edmonton.ca` answers `urllib` with 403 but answers `curl`**, probably because of the User-Agent. Use `curl --cacert <certifi>` from Python through `subprocess`. Some folders, such as `Overlay_Public` and `AddressLookup/ALIM_FS`, return non-JSON.
- **The parcel layer pages with `resultOffset` + `orderByFields=OBJECTID`, 2,000 at a time:** 142 pages, about 4 minutes. `outSR=3776` returns the build's metric CRS directly. ESRI rings run clockwise for a shell and counter-clockwise for a hole.
- **The scratch scripts are gone with the scratch folder.** The method is written out in `data/DATA.md` well enough to redo, and the whole overlay took about 2 minutes.
- **`tools/todo_archive.py` still takes the stub date from a date in the item's title.** T-16's title has "audit 2026-11-13", so the stub said 2026-11-13; fixed by hand. The template's #108 fix doesn't cover this; it could be raised with `template`.
- **`check_doc_citations.py` prints 20 warnings on master;** that's the baseline, not new.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project:**
   data/DATA.md
   docs/BRIEF.md
   docs/SPEC_data_schema.md (carried over from S15; skip if already synced)
2. **T-12:** add a `docs/ASSUMPTIONS.md` row for the census-day neighbourhood join (`data/DATA.md` "Ward population"). It's a short docs change.
3. **Monday 2026-12-07 scheduled refresh:** check `gh run list --workflow refresh.yml` and that a `bot/refresh-*` PR merged. That's lower stakes now, since the 11-30 scheduled run already landed.
4. **Drafts for the owner to send, when asked:**
   - the City defect report (7 NOT SENT rows in `docs/DATA_ISSUES.md`) together with the community-league request
   - the school-ward question (T-3)
5. **Owner decisions:** T-18 (a CI trigger for a past `recheck_dates` entry), T-13 ("sources disagree" flag), the `ca_mps` notice, Ward F option B.
6. **After 2026-12-31:** read the C469B ward report on eScribe by hand (T-2).
7. **Next audit:** district → office holder. It needs a brief first.
8. **Optional:** tell `template` that `todo_archive.py` takes the stub date from a date inside the title (§3).

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git checkout master && git pull`, then `gh issue list --state open` and `gh run list --status failure --limit 5`.
- Run the checks with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q` (273 tests)
  - `tools/todo_ids.py`
  - `scripts/make_brief.py --check`
  - `scripts/check_doc_citations.py`, `check_assumptions.py`, `check_requirements.py`, `check_fit_table.py --base HEAD` and `check_decisions_log.py --root .`
- Site: `npm ci && npm run build && npm run check:dist`. The smoke suite needs `npx playwright install chromium` locally (S15 §3).
