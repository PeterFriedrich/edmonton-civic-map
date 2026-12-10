# Session handoff: 2026-12-05, S19. Template pull, T-13 source disagreements

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-12-05, S19.
- **PRs:** #119 (merged), #120 (open), and this handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:**
  - read S18
  - confirmed #117 landed
  - pulled the template update
  - built T-13, the owner's choice among the open items

## 2. Current State
### ✅ Completed
- **#117 landed** (the `ca_mps` refused-download issue): 766cfdd is on origin/master (`merge-base --is-ancestor`).
- **PR #119, template pull 16bf83c → 7c43fbf.**
  - The owner merged it as 6c69b99, and a96d5e0 is on origin/master.
  - It took all three files: `scripts/handoff_gap.py`, `tests/test_handoff_gap.py`, and the new `tests/test_pre_push.py`.
  - The local `SUBSTANTIVE` tuple (`site`, `smoke`, `prototype`, JS configs, `:(exclude)site/public/data`) survived the merge.
  - Break test: `exit 0` on line 2 of `.githooks/pre-push` turned `test_push_to_a_merged_prs_branch_is_blocked` red.
  - `.copier-answers.yml` `_commit: 7c43fbf`.

### ⚠️ In Progress
- **PR #120 is open and waits for the owner's merge (high risk). CI `test` is green.**
  - Branch `t13-source-disagreements`, commits 7b5e542 and c7d4f51.
  - **Plan approved in session:** show both trustees (not the City's trustee plus a note), for the 3 layer disagreements only. Not listed: the 2 addresses the EPSB layer puts in no ward, and the 3 addresses (903 Gateway Blvd, 104/106 101 St) where doubt rests only on our reading of the bylaw text.
  - **New `data/source_disagreements.csv`:** a hand-kept list; the owner approves every row. Columns: street, house_number, layer, city_district, other_district, publisher, city_source_url, source_url, last_verified, approved. Rows:
    - 15928 MANNING DRIVE NW and 17611 34 STREET NW: Catholic 72 on the City's layer, 73 on the board's
    - 610 CALGARY TRAIL NW: public I on the City's layer, H on the board's
    - all three re-queried against the azimuth layers on 2026-12-05
  - **`src/build_address_index.py`:**
    - `read_disagreements()` stops the build on:
      - an address missing from the index
      - the City's district no longer the one listed
      - `other_district` not another district of the layer
      - an empty field
      - a repeated row
      - a non-ISO date
    - `check_disagreement_age()` stops the build when `last_verified` is more than `staleness.json` `boundaries_days` (180) old. Only the City's side is re-checked automatically.
    - It writes `site/public/data/disagreements.json`. New CLI flag: `--disagreements`.
  - **`site/src/app.js`:**
    - `disputedReady` loads the file. If the load fails, it falls back to an empty map with a console warning.
    - `lookupAddress(label, recs, key)` takes key = `"<house> <STREET AS INDEXED>"`. Both callers pass it: `choose`, and `openLink` for `#a=` links.
    - The card adds the board's ward plus a note.
    - `state.sel.ids` excludes the board's ward, so a shared `#d=` link carries the City's answer only.
  - **Unchanged:** map clicks and neighbourhood search keep the City's answer. This is intended and recorded in DECISIONS.
  - **Also in the PR:**
    - `scripts/check_dist.mjs` now requires `data/disagreements.json`.
    - LICENSE carve-out 2 lists the CSV.
    - DECISIONS row 2026-12-05 (T-13).
    - DA-1 note in `docs/ASSUMPTIONS.md`, `data/DATA.md` "School wards", `docs/SPEC_data_schema.md` §9.2.
    - T-13 archived. The Done line's date was hand-corrected to 2026-12-05, because `todo_archive.py` took 2026-11-13 from the item's text.
  - **Tests and reviews:**
    - Tests: 339 pytest, 9 JS unit tests, 7 smoke (new: "an address where the board's map differs shows both trustees").
    - 8 break tests went red as expected (listed in the PR body).
    - Code review at medium: 6 findings, 5 fixed, 1 intended. Security review: 0 findings.
  - **Not run:** the full `src.build_address_index` rebuild, which needs `data/raw` and takes about 5½ minutes. `disagreements.json` was written by `read_disagreements` over the committed index, and `test_committed_disagreements_are_the_csv_checked_against_the_committed_index` holds it equal to that.
  - **Owner question raised in #120:** the boards' layers state no licence (T-15: "compare, do not publish"). The PR publishes 3 ward ids read from them plus the layer URLs, no geometry. I offered to drop the links or hold the PR.

### ❌ Blocking Issues
- None. No open issues.

## 3. Technical Learnings
- **`handoff_gap.py` flags a PR that merged after the handoff PR**, even when the handoff records it. The template does this on purpose (its docstring says so). Example: #117's ba2d70e and 766cfdd, which S18 records. A new handoff clears it.
- **The azimuth ArcGIS server answers point queries:** `.../Hosted/FC_ECSD_Wards_2025/FeatureServer/227/query?geometry=<lon>,<lat>&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=name&returnGeometry=false&f=json` (EPSB: `EPSB_Wards_2025/FeatureServer/264`, field `epsb_ward2021_name`). It needs certifi's CA bundle (`.venv/bin/python`; `python3.12` has no certifi). It returned one transient 503, and a retry worked.
- **`tests/test_license.py` reads tracked files only**, so a new data file passes until it is committed. Run the suite after `git add`.
- **`tools/todo_archive.py` takes the Done-line date from a date inside the item's title.** Check the line it writes. (S16 noted this as optional feedback for `template`; still not sent.)
- **Playwright's Chromium had to be reinstalled** (`npx playwright install chromium`, 115 MB). Disk was 4.7 GB free afterwards.
- **`/code-review`** runs forked in the background; its result arrives as a task notification.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project:**
   docs/BRIEF.md
   data/DATA.md
   docs/SPEC_data_schema.md
   (after merging #120, which changes all three again)
2. **#120:** at the next turn, run `gh pr view 120 --json state`. If the owner answered the licence question, act on it. Once merged, run `git merge-base --is-ancestor c7d4f51 origin/master`.
3. **Monday 2026-12-07 scheduled refresh:**
   - check `gh run list --workflow refresh.yml` and that a `bot/refresh-*` PR merged
   - check that the `recheck` job printed "no recheck date has passed"
   - check that "Report a refused MP download" exited 0 without an issue
   - if #120 merged by then: check the refresh rebuilt `disagreements.json` unchanged, since `check_refresh_diff.py` fails on any change
4. **2027-01-04:** the first real `recheck` issue (2026-12-31, the C469B ward report). Act on it per T-2.
5. **2027-06-03 or so:** the T-13 entries reach 180 days (`last_verified` 2026-12-05). The refresh will stop. Re-query both layers (§3), then bump `last_verified` or remove rows. If a board or Edmonton Elections answers first (audit fix 1), replace the entry with the answer.
6. **Drafts for the owner, when asked:** the City defect report (7 NOT SENT rows) with the community-league request, and the school-ward question (T-3).
7. **Next audit:** district → office holder. It needs a brief first.
8. **Optional:** tell `template` about the `todo_archive.py` title-date stub (§3).

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git checkout master && git pull`, then `gh issue list --state open`, `gh pr list` and `gh run list --status failure --limit 5`.
- Run the checks with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q`: 329 on master, 339 with #120
  - `tools/todo_ids.py`
  - `scripts/make_brief.py --check`
  - `scripts/check_doc_citations.py` (20 warnings is the baseline), `check_assumptions.py`, `check_requirements.py`, `check_fit_table.py --base origin/master` and `check_decisions_log.py --root .`
- Site: `npm ci && npm run build && npm run check:dist && npm run test:js && npx playwright test`. Chromium is installed now.
- Owner-run confirms: `template-a104a5f` still exists, and `grep -c "NOT SENT" docs/DATA_ISSUES.md` prints 7. The rest are unchanged.
