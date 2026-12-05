# Session handoff: 2026-12-04, S17. Template pull for per-role handoffs, T-12 re-scoped

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-12-04, S17. PRs #113 and #114 (owner merged both), plus this handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:**
  - evaluated and took the template update the session-start notice offered
  - did T-12, S16's next item

## 2. Current State
### ✅ Completed
- **PR #113: template pull 288a0d6 → 16bf83c.** Merge commit 81e3000; I checked commit 9bfeacc is on origin/master with `merge-base --is-ancestor`.
  - **Wider than the notice:** the notice named 601eb10 (4 files), but the template HEAD had moved on to 16bf83c. That pulled in template T-27 too, so `scripts/handoff_gap.py` and `tests/test_handoff_gap.py` came along.
  - **Taken, 7 files, no declines, no conflicts:**
    - `tests/test_loaded_path.py` (keeps 3 handoffs per role)
    - `scripts/handoff_gap.py` and `tests/test_handoff_gap.py` (a `ROLES` tuple; the SessionStart notice is per role)
    - the per-role wording in `CLAUDE.md`, `docs/TOKEN_EFFICIENCY.md` and `.claude/skills/handoff/SKILL.md`
    - `.copier-answers.yml` `_commit`
  - **Fit:** `ROLES = ()` here, because this repo has no second session on a worktree. Every handoff counts as "main" and the hook keeps its old `last..HEAD` path, so behaviour is unchanged. The fit table is unchanged.
  - **Checks:** 278 tests pass, and all guards pass. The hook runs under system Python 3.6.
  - **Break test:** with the role lookup changed to always answer "main", 3 tests failed.
- **PR #114: T-12 re-scoped (owner's decision in session).** Merge commit 04c8f41; 9525fe3 checked on origin/master.
  - **Finding:** no code in `src/` or `site/` reads `eg3i-f4bj` (the ward population). The population lens (T-11) and the lookup's ward-population line aren't built. `docs/ASSUMPTIONS.md` takes a row only once a published number rests on a premise, so no row was added.
  - **T-12 now** waits for whichever ships first, T-11 or the lookup's ward-population line. It lists the four premises to record then:
    - the 4 neighbourhoods renumbered since census day, joined by geometry
    - all 860 Glenridding Ravine residents counted in pihêsiwin
    - 34 neighbourhood edges moved since census day
    - ward totals being sums of counts rounded to 5
  - `docs/BRIEF.md` was regenerated.
- **Housekeeping:**
  - Deleted the local branches `template-601eb10` and `t12-rescope`.
  - Archived S14.

### ⚠️ In Progress
- Nothing is mid-edit.

### ❌ Blocking Issues
- None. There are no open issues. The latest CI failures are Pages runs from 2026-11-25, from before S16.

## 3. Technical Learnings
- **The session-start template notice can understate the pull.** It names the commit it compared against (601eb10), but `copier update` takes template HEAD (16bf83c here). Diff `git status` after the update against the notice's file list, and evaluate any extra files before committing.
- **Never `git checkout <file>` to undo a break test on an uncommitted copier update.** That would have thrown away the template's changes to the file; the permission classifier blocked it. Copy the file to scratch, break it, then `cp` it back and `cmp`.
- **`ROLES` now lives in `scripts/handoff_gap.py`,** and `tests/test_loaded_path.py` imports it. If a second session ever runs on a worktree (`~/edmonton-civic-map-<role>`), list its role there.
- **Owner-run confirms checked this session:**
  - `git branch --list template-a104a5f` still prints the branch.
  - `grep -c "NOT SENT" docs/DATA_ISSUES.md` prints 7.
  - Both lines stay open.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project:**
   docs/BRIEF.md
   data/DATA.md (carried over from S16; skip if already synced)
   docs/SPEC_data_schema.md (carried over from S15; skip if already synced)
2. **Monday 2026-12-07 scheduled refresh:** check `gh run list --workflow refresh.yml` and that a `bot/refresh-*` PR merged.
3. **Drafts for the owner to send, when asked:**
   - the City defect report (7 NOT SENT rows in `docs/DATA_ISSUES.md`) together with the community-league request
   - the school-ward question (T-3)
4. **Owner decisions:** T-18 (a CI trigger for a past `recheck_dates` entry), T-13 ("sources disagree" flag), the `ca_mps` notice, Ward F option B.
5. **Next audit:** district → office holder. It needs a brief first. No small code item is left in the backlog.
6. **After 2026-12-31:** read the C469B ward report on eScribe by hand (T-2).
7. **Optional, carried from S16:** tell `template` that `tools/todo_archive.py` takes the stub date from a date inside the item's title.

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git checkout master && git pull`, then `gh issue list --state open` and `gh run list --status failure --limit 5`.
- Run the checks with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q` (278 tests)
  - `tools/todo_ids.py`
  - `scripts/make_brief.py --check`
  - `scripts/check_doc_citations.py` (20 warnings is the baseline), `check_assumptions.py`, `check_requirements.py`, `check_fit_table.py --base HEAD` and `check_decisions_log.py --root .`
- Site: `npm ci && npm run build && npm run check:dist`. The smoke suite needs `npx playwright install chromium` locally.
