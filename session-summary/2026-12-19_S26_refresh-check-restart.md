# Session handoff: 2026-12-19, S26. Refresh check, then park for the box restart

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `medium` (checked at handoff).
- **Date / session #:** 2026-12-15 to 2026-12-19 (UTC), S26.
- **PRs:** only this handoff's. No code changed this session.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:** read S25, check the late 2026-12-14 weekly refresh, list what to do next. Parked when `server` asked every session to hand off for tonight's disk grow and restart.

## 2. Current State
### ✅ Completed
- **Owner-run checks at session start:** none passed. NOT SENT is still 7, the community-league answer is not recorded, and T-3 and the browser-read items are still open. Sync and picker can't be checked from here.
- **The Monday 2026-12-14 refresh ran on its own**, at 2026-12-15 07:08 UTC (about 21 h after the cron's 10:00 UTC Monday). It was run 49485338565, on ede6f22, and it succeeded. I didn't trigger it. The owner had OK'd `gh workflow run refresh.yml` if needed, but it wasn't needed.
  - **First live T-20 run:** "Check each contact page names its holder" logged `pass (69 checked, 0 failed, 0 refused)`. No "ourcommons.ca refused the MP contact pages" issue opened. The recheck job succeeded.
  - It opened PR #140, which merged itself as adebf30. That PR changed only `site/public/data/officeholders.json`, `layers.json`, `neighbourhoods.json`, 16 address files and `addresses/manifest.txt`. `disagreements.json` and `midterm_changes.csv` aren't in it.
- **Answered the owner on private repos:** this project has no private repo. `data/raw/*` is gitignored, and nothing goes to `civic-docs-index-data` (eScribe text, owned by civic-docs-index) or `civic-research-profiles` (councillor research, its own repo). If something private turns up here, such as a reply from the City, there's no home for it yet.

### ⚠️ In Progress
- Nothing. The owner was offered a next-step list (§4) and hadn't picked one.

### ❌ Blocking Issues
- None. No open issues or PRs apart from this handoff.
- Scheduled refreshes keep starting 13 to 21 h after the cron time. All have succeeded. Not investigated.

## 3. Technical Learnings
- GitHub's schedule for `refresh.yml` (`0 10 * * 1`) has started 13 to 21 h late on the last three Mondays. Don't treat "hasn't run by Tuesday 00:00 UTC" as a failure. Check again Tuesday mid-day UTC before dispatching.
- Disk at handoff: 4.3 GB free (89%). `server` is growing it tonight.

## 4. Next Steps (prioritized)
1. **Still owed from S25: press Sync in the claude.ai Project** (#136 and #138 changed these):
   docs/BRIEF.md
   docs/SPEC_data_schema.md
   data/DATA.md
2. **Ask the owner which of these to start.** S26 offered them in this order:
   1. Draft the City defect report (7 NOT SENT rows in `docs/DATA_ISSUES.md`) and the community-league request together. Recommended, because sending them unblocks T-9.
   2. Evaluate the template update: `scripts/check_doc_citations.py` and its test, 7042c8e...53c9eba. Tell the owner the verdict; don't apply it unasked.
   3. Add `data/source_disagreements.csv` to the README licence table (carried).
   4. T-25 suburb block-mass trial (build steps in S24 handoff §4–§5).
   5. T-15 repeatable school-ward comparison. This is a new module, so propose the plan first.
   6. T-7 glyphs and T-6 data measurement (both need a phone test).
3. **Owner decisions:** T-24 (the card's date wording; with T-20 live, "last checked" can now mean the source and the official page agreed that week), and T-17/T-11 (density lens examples).
4. **Next refresh, Monday 2026-12-21:** confirm `69 checked` again, and that no MP-refused issue opened.
5. **Carried:**
   - when Ward F is filled, remove its `vacancies` entry and add a `midterm_changes.csv` row in one PR;
   - 2027-01-04, the first `recheck` issue (C469B ward report, T-2);
   - the T-3 email draft is in the S23 scratch with a `KEEP` file.

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`. Then run `gh issue list --state open`, `gh pr list` and `gh run list --workflow refresh.yml --limit 3`.
- The checks are unchanged from S25 §5 (pytest gives 383 on master; `check_doc_citations.py` has a baseline of 21 warnings).
- No background processes were started this session.
