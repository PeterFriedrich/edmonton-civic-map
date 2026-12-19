# Session handoff: 2026-12-10 to 12-11, S23. T-21 mid-term route; far-zoom buildings trial

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch. The `/code-review medium` on #131 ran as a forked agent on the same model.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-12-10 to 2026-12-11, S23.
- **PRs:**
  - #131 (T-21) merged; 80df2f4 is on origin/master (`merge-base --is-ancestor` checked).
  - #132 (buildings trial) merged 2026-12-11T17:09Z; its tip 419de5c is on origin/master (checked).
  - This handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:**
  - read S22 and run the owner-run checks;
  - plan and build T-21, the route for the first mid-term change through the cross-check;
  - on the owner's question, trial simpler buildings for the zoomed-out view.

## 2. Current State
### ✅ Completed
- **Owner-run checks:** none passed. `grep -c "NOT SENT" docs/DATA_ISSUES.md` is 7. The community-league answer is not recorded, and T-3 and the browser reads are still open. I asked the owner about the claude.ai Sync, the sends, the template update and T-24; there has been no answer yet.
- **The T-3 draft is kept:** I added a `KEEP` file beside `/tmp/claude-1000/-home-opc-edmonton-civic-map/77637559-c6e1-4fdc-9919-b4f5e20028ad/scratchpad/t3-school-ward-question.md`, so the 7-day scratch cleanup skips it.
- **T-21, #131, merged.** The owner approved the plan in session.
  - New `data/midterm_changes.csv` (`seat_id,name,changed,source_url,approved,note`), empty for now.
  - In `src/build_officeholders.py`:
    - `load_midterm()` validates the list: fields present, ISO dates, `2025-10-20 < changed <= approved`, no seat listed twice, values stripped.
    - `build(..., published, midterm)` gets a new required last argument.
    - The `results_check` closure replaces the three results `check()` calls: the mayor, EPSB and ECSD.
    - A listed seat whose holder matches publishes `cross_check: null`.
    - The build stops when:
      - the listed name isn't the holder;
      - the 2025 results already name the listed holder;
      - a listed seat isn't checked against the results;
      - a seat is in both `name_variants.csv` and the new list.
  - Tests: the repo's first end-to-end build test (`_raw()` synthetic fixture in `tests/test_build_officeholders.py`). The committed-data test now ties a null mayor or trustee cross-check to the list, and `test_license.py` asserts the new carve-out.
  - Docs: DECISIONS row 2026-12-10, SPEC §4, `data/DATA.md` "Mid-term changes", and the LICENSE and README carve-out.
  - Published output: master's code and the new code give identical rows on the same raw data.
  - Every guard was broken on purpose and its test went red. Review: medium, one round, 5 nits, all fixed.
- **Buildings below z10, #132, merged (trial only; the main map is unchanged).**
  - Finding: the main map opens at about z8.9 on a 390 px phone and z9.5 at 1280 px. That is below the z10 where `buildings.pmtiles` starts, so the opening view has **no buildings**.
  - `prototype/far_buildings.py` writes two z8–z9 inputs from `rooflines.ndjson`: 4,174 buildings, ≥ 1,600 m² at z9 and ≥ 6,400 m² at z8.
  - Published files: `site/public/data/buildings-far-footprints.pmtiles` (68 kB) and `buildings-far-boxes.pmtiles` (47 kB, `shapely.oriented_envelope`), each with a manifest.
  - `site/buildings-test.html` and `site/src/buildings-test.js`:
    - three buttons: "None below z10", "Largest, outlines", "Largest, boxes";
    - a "Whole city" `fitBounds` to the council wards' extent;
    - minZoom 8;
    - the far layers have `maxzoom: 10`.
  - Notes: `prototype/README.md`, "Buildings at z8 and z9". A new owner-run line is in `TODO.md`.
  - Headless screenshots: outlines and boxes can't be told apart at this scale.

### ⚠️ In Progress
- **The owner is comparing the trial on the phone** (owner-run line in `TODO.md`). If they choose boxes, fold them into `buildings.pmtiles`: features with `maxzoom: 9`, the tippecanoe build from `-Z8`, and the second file removed. This needs a fresh download of the rooflines, about 3 minutes and 400 MB of scratch. I deleted the working copy.

### ❌ Blocking Issues
- None. No open issues.

## 3. Technical Learnings
- **`build()` has no default for `midterm`, on purpose.** A caller that forgets it gets a TypeError instead of silently ignoring the list. Scratch rebuild: `bo.build(raw, layers, bo.load_variants(), published, bo.load_midterm())`.
- **A `cross_check` change is a diff-check `seat_other_field` change**, so the refresh that brings it is held. No change to `check_refresh_diff.py` was needed.
- **Rooflines re-download (2026-12-11)** matches the manifest's sha256 `258d687f…`: the City hasn't changed `jpxi-a9a5`. 384,228 rows, 325 invalid outlines (the same as before), about 3 minutes.
- **Footprint sizes:**
  - ≥ 400 m²: 15,351 buildings;
  - ≥ 1,000 m²: 6,294;
  - ≥ 2,000 m²: 3,284;
  - ≥ 5,000 m²: 911;
  - ≥ 10,000 m²: 327.
- **At z9, one screen pixel is about 90–100 m.** Equal on-screen size per zoom means multiplying the area cut-off by 4 for each zoom out.
- **Headless map screenshots work** with Playwright Chromium and `--use-angle=swiftshader --enable-unsafe-swiftshader`, against `npx vite preview --port 4173`. Import Playwright through `createRequire("/home/opc/edmonton-civic-map/package.json")`. PIL is not in `.venv`.
- **`check_doc_citations.py` reads `` `prototype/README.md` "Title" `` as a root `README.md` citation** and warns. Cite prototype sections without a quoted title. The baseline is still 21 warnings.
- **Gotcha:** I gated a commit on `gh pr view 131` after #131 had merged. That prints MERGED with exit 0, so it isn't a gate. Gate on the PR for the branch being pushed.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project** (#131 and #132 changed these):
   docs/BRIEF.md
   docs/SPEC_data_schema.md
   data/DATA.md
2. **The owner's answers from S23's first message:** whether Sync was done and the picker ticked; whether the City report, the league request or T-3 went; whether to evaluate the template update (7c43fbf...7042c8e: `docs/CLAUDE_WEB.md`, `tests/test_todo_archive.py`, `tools/todo_archive.py`, per `docs/COPIER.md`); and T-24's wording.
3. **The far-zoom buildings choice** (owner-run line). If it's boxes, do the fold-in described under In Progress and add a DECISIONS row. Also check the T-8 size budget (28.0 MB today).
4. **T-20 plan** (a weekly contact-page check in `refresh.yml`). It changes CI, so propose it first. Match whole words in the page body.
5. **T-22 and T-23:** small changes, with tests from E1 and E6. Break each guard on purpose to confirm its test goes red.
6. **Monday 2026-12-14 refresh:** check `gh run list --workflow refresh.yml`, the recheck job, the MP-refused step, and that `disagreements.json` is unchanged. This is the first refresh to load `midterm_changes.csv`; it should change nothing.
7. **When the owner says the T-3 emails went:** date the DATA_ISSUES 2026-11-13 row, and record the answers in `data/DATA.md` "School wards".
8. **When Ward F is filled:** remove its `vacancies` entry in `src/download.py` and add a `midterm_changes.csv` row (seat, the name as the EPSB page gives it, the date, the EPSB page URL, the owner's approval date) in one PR.
9. **2027-01-04:** the first real `recheck` issue (2026-12-31, the C469B ward report). Handle it per T-2.
10. **Pre-existing, not fixed:** the README licence table's data row doesn't list `data/source_disagreements.csv`, though `LICENSE` covers it. It's a one-word PR.

## 5. Restoration Procedure
- Run `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`. Then run `gh issue list --state open`, `gh pr list`, and `gh run list --status failure --limit 5`.
- Checks, with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q`: 358 pass on master.
  - `tools/todo_ids.py`.
  - `scripts/make_brief.py --check`.
  - `scripts/check_doc_citations.py`: 21 warnings is the baseline.
  - `check_assumptions.py`.
  - `check_decisions_log.py --root .`.
  - `check_fit_table.py`.
  - `check_requirements.py`.
- Site: `npx vite build && node scripts/check_dist.mjs dist site/public`, then delete `dist/`.
- Building tools for the fold-in: `python3.12 -m venv <scratch>/venv && <scratch>/venv/bin/pip install tippecanoe==2.72.0 'shapely>=2.1' numpy pmtiles`. Run `df -h /` first: 5.2 GB free on 2026-12-11.
