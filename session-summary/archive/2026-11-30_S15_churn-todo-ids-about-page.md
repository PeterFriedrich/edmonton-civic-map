# Session handoff: 2026-11-28 to 2026-11-30, S15. Address churn, TODO IDs, About page

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-11-28 to 2026-11-30, S15. PRs #100, #101 and #102 (owner merged all three), plus this handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:**
  - measured address churn against the 1% stop line
  - adopted TODO item IDs at `template`'s request
  - did the About page fixes from the audit (T-14)

## 2. Current State
### ✅ Completed
- **PR #100: address churn measured, and the 1% line stays.** Tip b5d74bd is on origin/master.
  - **Method:** the stop rule (`src/diff_check.py` `diff_addresses`, `data/diff_rules.json` `parcel_rows_max_change`) tests the **net** `parcel rows in` line of `site/public/data/addresses/manifest.txt`. It does not test the "N added, M removed" counts. So I read that manifest line at each publish: `git show <sha>:site/public/data/addresses/manifest.txt`.
  - **Parcel rows by publish:** 298,453 (10-16) → 298,561 (10-21) → 298,785 (11-08) → 298,856 (11-09) → 298,910 (11-20) → 299,178 (11-23).
  - **Size:** the largest step was +0.090% in 3 days. Over 38 days the total was +0.24%.
  - **Where it's recorded:** `data/DATA.md` Addresses, "Churn". The TODO item is archived.
- **PR #101: template pull 05a0cdf → 12893bf, which added TODO item IDs.** Tip 02bd05d is on origin/master, merge commit afbc995.
  - The pull added `tools/todo_ids.py`, `tests/test_todo_ids.py` and the "Item IDs" paragraph in `TODO.md`.
  - `--assign` numbered the 18 open items T-1 to T-18. There were no aliases, since this repo never had letter IDs.
  - **Guard broken on purpose:** a duplicate T-1 made `todo_ids.py` exit 1 and turned the test red. Restored afterwards.
  - `template` was told the PR number, the ID count and the merge.
- **PR #102: T-14, the About page after the audit.** Tip 4e1235e is on origin/master. CI `test` passed, including the smoke run.
  - **Provincial paragraph in `site/about.html`:** now says the committee reported in November 2026, and that what the Assembly did is unconfirmed (that's T-5).
  - **`site/public/data/staleness.json` `recheck_dates`:** the passed 2026-11-02 entry is replaced by 2026-12-31. That's the end of Quarter 4, when Council Policy C469B (Process 1) has the Returning Officer report on ward boundaries.
  - **New known limit, "School ward lines":** the lines are the City's map of the boards' bylaws.
  - **`data/DATA.md` "Ward boundary review":** now has the C469B policy URL.
- **Housekeeping:**
  - Deleted the merged local branches `address-churn`, `template-todo-ids` and `about-after-audit` with `git branch -d`.
  - Archived S12.

### ⚠️ In Progress
- Nothing is mid-edit.

### ❌ Blocking Issues
- None. There are no open issues and no open PRs apart from this handoff's.

## 3. Technical Learnings
- **`pytest ... | tail -1 && git commit` commits on a red suite**, because the pipe returns `tail`'s exit code. That happened here: b601b06 went out with a stale brief and was fixed in b5d74bd. Put `set -o pipefail` first, or don't pipe.
- **Closing or adding a TODO item makes `docs/BRIEF.md` stale**, because `scripts/make_brief.py` quotes the open items. Run `make_brief.py --write`; plain `make_brief.py` prints the brief and writes nothing. `test_committed_brief_is_current` catches a stale brief.
- **`tools/todo_archive.py` takes the stub date from the item's title when it has one.** For "around 2026-11-27" it wrote "— 2026-11-27", so I fixed that stub by hand. Read the `## Done` stub after archiving.
- **The C469B policy URL ends in `C469A.pdf`:** https://www.edmonton.ca/sites/default/files/public-files/C469A.pdf. The City's policy index links it as C469B, and the PDF's text reads "Number C469B", approved 2022-10-17.
- **Local Playwright can't run the smoke suite.** The repo pins `@playwright/test` 1.63, which wants `chromium_headless_shell-1243`, and `~/.cache/ms-playwright/` has only 1228. CI's `tests.yml` installs the browser and runs `npm run smoke`, so it's the browser check. Running `npx playwright install chromium` here would fix it locally; disk had 7.7 GB free on 2026-11-30.
- **Refresh history:**
  - The scheduled runs on 10-19, 10-26, 11-02 and 11-16 failed.
  - Causes: download row-count guards (`epsb_trustees` 8 against 9, `ab_mlas` 86 against 87), and ourcommons 403 on 10-26.
  - The 10-19 data was published by hand in 01be18c on 10-21. The gaps between publishes are therefore uneven: 5, 18, 1, 11 and 3 days.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project:**
   data/DATA.md
   docs/BRIEF.md
2. **T-16: parcels that lie across a district line.** It's one measurement with no plan step. First find a City parcel-polygon dataset (`search_datasets` MCP), then count the parcels each layer's lines cross. Done when the count is in `data/DATA.md` and `docs/ASSUMPTIONS.md` DA-6 has a new status.
3. **T-12:** add a `docs/ASSUMPTIONS.md` row for the census-day neighbourhood join. It's a short docs change.
4. **Drafts for the owner to send, when asked:**
   - the City defect report (7 NOT SENT rows in `docs/DATA_ISSUES.md`) together with the community-league request
   - the school-ward question (T-3)
5. **Owner decisions:**
   - T-18, a CI trigger for a past `recheck_dates` entry
   - T-13, the "sources disagree" flag
   - the `ca_mps` notice
   - Ward F option B
6. **2026-12-31 recheck:** after that date, read the C469B ward report on eScribe by hand (T-2).
7. **Next audit:** district → office holder. It needs a brief first.

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git checkout master && git pull`, then `gh issue list --state open` and `gh run list --status failure --limit 5`.
- Tests and guards. Run them with `set -o pipefail`.
  - `.venv/bin/python -m pytest tests -q` (262 tests)
  - `tools/todo_ids.py`
  - `scripts/make_brief.py --check`
  - `scripts/check_doc_citations.py`, `check_assumptions.py`, `check_requirements.py`, `check_fit_table.py` and `check_decisions_log.py --root .`
- Site: `npm ci && npm run build && npm run check:dist`. The smoke suite needs the browser install (see §3).

---

# Addendum, 2026-11-30 (later the same day): the refresh lands through a PR

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`), same session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at this handoff).
- **PRs:** #104, #105 and #107 (owner merged all three). #106 was the refresh bot's own PR. Plus this handoff's PR.

## 1. Goal
On 2026-11-29 the owner turned on `enforce_admins` for master (server-ops HARDENING.md, "enforce_admins on six more repos"). After that, `refresh.yml`'s direct `git push origin HEAD:master` would fail with GH006, as `edmonton-tax-viz`'s 11-30 refresh did. `server` and `edmonton-tax-viz` raised it. The owner approved the PR route: through `server` first, then directly in this session for the proving run.

## 2. Current State
### ✅ Completed
- **#104 (a35f613), the refresh lands through a PR.** The step "Land the refresh on master through a PR" in `.github/workflows/refresh.yml`:
  - pushes `bot/refresh-<date>-<run id>` with `HEARTBEAT_TOKEN` and opens the PR
  - polls `gh pr checks` for `test`, up to 40 minutes
  - runs `gh pr merge --merge`
  - checks the PR reads MERGED and `git merge-base --is-ancestor <head> origin/master`
  - if any stage fails, fails the run. Each stage writes its name to `$STAGE_FILE`, so the `refresh` issue names the stage that stopped, links the PR left open, and is titled "did not land".
  - after landing, closes older open `bot/refresh-*` PRs as superseded

  `timeout-minutes` went from 60 to 75. There's no auto-merge setting and no bypass actor. #104 also added:
  - the DECISIONS row for 2026-11-30, with the 2026-10-16 and 2026-10-21 rows marked AMENDED
  - the `docs/SPEC_data_schema.md` §8 and `docs/CHANGE_PIPELINE.md` updates
  - `tests/test_refresh_workflow.py`
- **#105 (585b869), reads use GITHUB_TOKEN.** `gh pr checks`, `view` and `list` now run with `READ_TOKEN=${{ github.token }}`. The workflow grants `pull-requests`, `checks` and `statuses` read, because the PAT may lack Checks. Writes stay on the PAT: the push, `create`, `merge` and `close`. Only "no checks reported" counts as waiting; any other `gh` error fails at once and quotes the error. `server` raised this after #104 merged.
- **Proving run with the owner's OK in session.** Run 46530610547 (workflow_dispatch):
  - every stage logged
  - PR #106 opened by PeterFriedrich, and `test` passed on it (46531846363)
  - merge commit c86fd72 on master
  - the merge push started `pages.yml` (46532021046, success) and `tests.yml` (46532021027, success)
  - live `officeholders.json` and `layers.json` read `last_verified` 2026-11-30
- **#107 (d69092f), the evidence.** It records the proof in spec §8, closes T-19, and ticks the "HEARTBEAT_TOKEN gets Pull requests read/write" Owner runs line. The owner added that scope on 2026-11-30.
- `server` and `edmonton-tax-viz` were told the outcome. Local branches were deleted after their PRs landed.

### ⚠️ In Progress
- Nothing is mid-edit.

### ❌ Blocking Issues
- None. There are no open issues and no open PRs apart from this handoff's.

## 3. Technical Learnings
- **A merge made with the PAT starts workflows.** GitHub's docs don't say whose identity a merge counts as; run 46530610547 settled it here, with `pages.yml` event `push` on merge commit c86fd72.
- **`HEARTBEAT_TOKEN` is a civic-map-only fine-grained PAT** with Metadata read, plus Contents and Pull requests read/write. It has **no Checks**, so the refresh reads checks with `github.token`.
- **`gh pr checks` exit codes:** 8 while a check is pending and 1 when one failed, both with output; 1 with "no checks reported" on stderr before any check exists. With `--json ... --jq`, read the output and the exit code separately, `bucket=$(...) || rc=$?`, because `bash -e` is on in Actions.
- **Testing a workflow step:** pull it out with `yaml.safe_load(...)['jobs']['refresh']['steps']`. Run it under `bash -eo pipefail` against a local bare origin with a stub `gh` on PATH that logs `$GH_TOKEN` per call. That's how each stage, the failure cases and the token split were checked before the first real run.
- **A same-day re-run has nothing to commit** ("already current", exit 0), because `last_verified` is the download date (`retrieved_at[:10]`) and today's is already published. Next Monday's scheduled run is the first that will commit again.
- **A peer's relayed approval** ("Peter said yeah sure" via `server`) was enough to build and open a PR, since the owner merges. The proving run that changes master was OK'd by the owner directly in session.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project:**
   data/DATA.md
   docs/BRIEF.md
   docs/SPEC_data_schema.md
2. **Monday 2026-12-07 scheduled refresh:** confirm it lands on its own. Expect a green run, a merged `bot/refresh-*` PR and a Pages run. If it fails, the `refresh` issue names the stage.
3. **T-16: parcels that lie across a district line.** One measurement: find a City parcel-polygon dataset, then count the parcels each layer's lines cross.
4. The rest is as in §4 of the S15 section above: T-12, drafts for the owner to send, owner decisions (T-18, T-13, `ca_mps`, Ward F option B), and the C469B ward report after 2026-12-31 (T-2).

## 5. Restoration Procedure
As in §5 of the S15 section above. There are now 269 tests, including `tests/test_refresh_workflow.py` (7).
