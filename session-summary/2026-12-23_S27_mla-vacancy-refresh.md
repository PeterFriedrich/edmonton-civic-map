# Session handoff: 2026-12-23, S27. Held refresh fixed: Calgary-South East vacancy

## 0. Session Metadata
- **Model:** Opus 5.6 (`claude-opus-5-6`) for the whole session, no switch seen.
- **Effort:** `$CLAUDE_EFFORT` reads `medium` (checked at handoff).
- **Date / session #:** 2026-12-22 to 2026-12-23 (UTC), S27.
- **PRs:** #143 (fix, merged by the owner as 7d31f2e), #144 (the refresh's own PR, merged as 3d873fe), and this handoff's.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:** read S26, find out why the 2026-12-21 weekly refresh was held (#142), fix it and re-run.

## 2. Current State
### ✅ Completed
- **Diagnosed #142** (run 50881851115 failed at "Download every source"). Two separate causes:
  - `ab_mlas` and `ab_mla_list` had 85 rows, expected 86. Matt Jones (Calgary-South East, division 24) left; the Assembly's member page reads "Former Member", service ended 2026-12-15.
  - `ab_ridings`: geospatial.alberta.ca closed the connection on all 3 tries. It worked on 2026-12-22 and 2026-12-23 with no change from us.
- **#143:** added `provincial_riding:24` to `AB_MLA_VACANCIES` in `src/download.py` and a note in `data/DATA.md`. The seat is off the map, so no published seat changed. `/code-review medium` and the security review both had 0 findings.
- **Re-ran the refresh** (run 51234006102, by `gh workflow run refresh.yml --ref master`, with the owner's OK). It succeeded in about 10 minutes: diff check pass (480 addresses added, 18 removed, 10 points moved within the same districts in the pre-merge scratch run; the workflow reported the same finding counts), contact pages `69 checked, 0 failed, 0 refused`. Landed as #144; Tests and Pages succeeded on 3d873fe. #142 is closed.

### ⚠️ In Progress
- Nothing. The owner was offered the City defect report plus community-league request and hasn't answered.

### ❌ Blocking Issues
- None. No open issues; no open PRs apart from this handoff.

## 3. Technical Learnings
- **Rehearse a refresh locally before merging a fix for a held one.** Download with `--out <scratch>/raw`, run the four builds with `--raw <scratch>/raw --out <scratch>/new`, then `src.diff_check --new <scratch>/new --report <scratch>/report` and `src.check_contacts --officeholders <scratch>/new/officeholders.json --report <scratch>/report`. The raw download was 52 MB; the address index takes a few minutes.
- `build_address_index --disagreements` is an **input** file. Leave it at its default; pointing it at a scratch path fails at the end of the build.
- When either vacant Assembly seat (24 or 67) is filled, the download count goes up and the refresh stops until its `AB_MLA_VACANCIES` entry comes out.
- `data/raw/` in this clone still dates from 2026-12-11; the scratch copy was deleted. Download again before measuring anything against current data.
- Disk was grown to 139 GB; 109 GB free on 2026-12-22.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project** (owner; not confirmed done this session). The first two are carried from S25/S26, `data/DATA.md` changed again in #143:
   docs/BRIEF.md
   docs/SPEC_data_schema.md
   data/DATA.md
2. **Ask the owner which to start**, in this order:
   1. Draft the City defect report (7 lines match NOT SENT in `docs/DATA_ISSUES.md`) and the community-league request together. Recommended: the league answer would settle T-9's boundary question.
   2. Evaluate the template update. It has grown to 19 files (7042c8e...4577756), now including `.githooks/`, `.github/workflows/tests.yml` and a new `scripts/check_private_data.py`. Not evaluated. Tell the owner the verdict; don't apply it unasked.
   3. Add `data/source_disagreements.csv` to the README licence table (carried).
   4. T-25 suburb block-mass trial (build steps in the S24 handoff §4–§5, now in `session-summary/archive/`).
   5. T-15 repeatable school-ward comparison. New module, so propose the plan first.
   6. T-7 glyphs and T-6 data measurement (both need a phone test).
3. **Owner decisions:** T-24 (the card's date wording) and T-17/T-11 (density lens examples).
4. **Next scheduled refresh, Monday 2026-12-28.** Recent ones started 9 to 21 h after the 10:00 UTC cron. Confirm `69 checked` and no new `refresh` issue.
5. **Carried:**
   - when Ward F is filled, remove its `vacancies` entry and add a `midterm_changes.csv` row in one PR;
   - 2027-01-04, the first `recheck` issue (C469B ward report, T-2);
   - the T-3 email draft was in the S23 scratch with a `KEEP` file; not checked since the box restart.

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`. Then `gh issue list --state open`, `gh pr list` and `gh run list --workflow refresh.yml --limit 3`.
- Checks: `.venv/bin/python -m pytest tests -q` gives 383; `scripts/check_doc_citations.py` has a baseline of 21 warnings.
- No background processes are left running from this session.

---

# Session handoff: 2026-12-23, S28. Template update to 1363c36

Appended here because the S27 file already used today's old-style name. **From 2026-12-24, name handoffs `YYYY-MM-DD_HHMM.md` (UTC), one file per session.** S28's next steps replace S27's §4 items 1 and 2.2; the rest of S27 §4 still stands.

## 0. Session Metadata
- **Model:** Opus 5.6 (`claude-opus-5-6`), no switch seen.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at the final handoff).
- **PRs:** #146 (template update, merged by the owner), #147 (fit-table row, markdown only, self-merged on green CI), and this handoff's.

## 1. Goal
- Evaluate the 19-file template update, then apply it (owner said yes to a branch and PR).
- Then: fix the stale `/code-review` line in the fit table, and explain the City defect report to the owner.

## 2. Current State
### ✅ Completed
- Dry run in a scratch clone (deleted), then `copier update` on branch `template-update-4577756`. The branch name is the evaluated commit; the template moved on, so the applied one is `1363c36`. The extra delta was read before taking it.
- Conflicts in `CLAUDE.md` and the fit table in `docs/CHANGE_PIPELINE.md` resolved by hand. All fit answers kept; the two `/code-review` rows lost "(trial)". Nothing declined.
- 554 tests pass, guards pass, `/code-review low` 0 findings, security review 0 findings.

### ⚠️ In Progress
- Nothing half-done. **An offer is open:** the owner asked what the City defect report is, got the explanation, and hasn't said whether to draft it. Nothing is drafted and the live data has not been re-checked.

### ❌ Blocking Issues
- None.

## 3. Technical Learnings
- `copier update` takes the template's HEAD at run time, not the commit evaluated. Compare `_commit` in `.copier-answers.yml` with the evaluated commit before resolving conflicts.
- The private-data check is off here (no `private-data-check.json`). Its tests take the suite from about 15 s to 70–100 s.
- Fit row "Fixes after a merge are counted" is now adopted from #146 (owner): count from the `Cause:` lines of merged bug-fix PRs, so every bug-fix PR needs one.

- **What the City defect report holds** (rows of `docs/DATA_ISSUES.md` with NOT SENT). Four go to the City:
  1. 2026-10-10: `d7pj-rist` and `pwzf-sjj2` still name 2021-2025 trustees (5 of 9 public wards, 2 of 7 Catholic). The clearest error.
  2. 2026-10-21: the 2026-10-19 republish of `b4er-5rp2` moved the outer edge in four wards, up to 80 m, away from `qqvh-dp5m`. A question: which edge is right isn't known.
  3. 2026-10-17: `65fr-66s6` gives Anthony Henday South East (6665) the ward Sspomitapi; its addresses are all in Karhiio.
  4. 2026-10-15: neighbouring wards overlap slightly or leave gaps. Minor. The provincial part of that row is Elections Alberta's, not the City's.
- The other two NOT SENT rows (2026-11-13 and 2026-10-17, school-ward lines at six addresses) go to both school boards and Edmonton Elections: a separate message (T-3).
- **The `confirm:` check on the City-report line in `TODO.md` can't pass.** `grep -c "NOT SENT" docs/DATA_ISSUES.md` prints 7: six rows plus the status legend on line 19. It also counts the two rows meant for the boards. Not fixed.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project** (owner; not confirmed done; skip any already synced). #146 changed the brief; the other two are carried from S27:
   docs/BRIEF.md
   docs/SPEC_data_schema.md
   data/DATA.md
2. **If the owner says yes to the City report:** re-check the four problems above against the live datasets first (evidence is from October 2026; `data/raw/` here dates from 2026-12-11, so download again), then draft one message, with the community-league licence request (details in `TODO.md`, "Waiting on the owner") included. The owner sends it. Then set those rows to SENT with the date.
3. In the same PR, fix that `confirm:` check so it counts only table rows addressed to the City.
4. From here on, every bug-fix PR carries a `Cause:` line; the fixes-after-merge count reads them.
5. Then S27 §4 items 2.3 to 2.6, 3, 4 and 5, unchanged. The next refresh is Monday 2026-12-28.

## 5. Restoration Procedure
- As S27 §5, but `pytest` gives 554 (51 to 102 s on the server), and the citation guard's baseline is 22 warnings.
- No background processes are left running.
