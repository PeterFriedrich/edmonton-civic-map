# Session handoff: 2026-12-14, S25. T-20 contact-page check

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `medium` (checked at handoff). S24 was `high`.
- **Date / session #:** 2026-12-11 to 2026-12-15 (UTC), S25.
- **PRs:**
  - #138 (T-20) merged as 53f0e45. b5af830 is on origin/master (`merge-base --is-ancestor` checked).
  - This handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:** read S24, propose the T-20 plan and build it once the owner approved.

## 2. Current State
### ✅ Completed
- **Owner-run checks at session start:** none passed. NOT SENT is still 7, the community-league answer is not recorded, and T-2, T-3 and T-4 are still open.
- **T-20, #138, merged.** The owner chose to hold the run on a failure, not report only.
  - `src/check_contacts.py` runs in `refresh.yml` after the diff check, on `$SCRATCH/officeholders.json`. Every holder's `contact_url` must answer 200 and contain the surname (last word of the name) as a whole word, with scripts and styles left out.
  - **The finding that shaped it:** Assembly and Commons pages are per member, and they stay up and keep the name after the member leaves. So a name-only check is blind for MLAs and MPs.
    - MLA pages must also say "Current Member". Former MLAs Getson (`mid=0917`) and Loyola (`mid=0856`) read "Former Member", and all 28 current pages say "Current Member".
    - MP pages must not say "is no longer a Member of Parliament". Former MP Boissonnault's page `/Members/en/randy-boissonnault(89147)` does.
    - "Historical Information" can't be the MP test, because it is in the Commons site menu on every page.
  - Council, EPSB and ECSD pages are per seat. No page names more than 2 of the other members of its body, so the surname check can tell holders apart.
  - A 403 is tolerated only for a source with `keep_published_on_403`, which is `ca_mps`. Those seats go into `refused`, and the step "Report unchecked MP contact pages" opens one issue, "ourcommons.ca refused the MP contact pages". The issue is not commented weekly. It closes when a run has no MP seat in `refused` or `failed`.
  - Limits: 30 s per page (`_get` in `src/download.py` gained a `timeout` argument) and a 15-minute budget. Seats past the budget fail, so the step fails and the issue gets filed. A job that hits its own timeout is cancelled and files no issue.
  - The failure issue's body now includes `contacts.md`. `report.md` is cut at 44,000 bytes so the body stays under GitHub's 65,536-character limit.
  - Tests: 12 in `tests/test_check_contacts.py` and 2 in `tests/test_refresh_workflow.py`. Each rule was broken on purpose and went red. The workflow's MP-issue script was dry-run on fake reports.
  - Live run against the published data on 2026-12-14: 69 checked, 0 failed, 0 refused.
  - Code review (medium): 1 important finding, the timeout, fixed. Two nits fixed: the issue size, and the MP issue closing when MP pages failed. Not fixed: a name ending in a suffix such as "Jr.", and a surname split across inline tags. No current name hits either.
  - Docs: DECISIONS row 2026-12-14, SPEC §8, `data/DATA.md` "Office holders in use", ASSUMPTIONS OH-1/OH-2 ("if wrong" now at most a week), FINDINGS L5 note. T-20 is archived.

### ⚠️ In Progress
- Nothing.

### ❌ Blocking Issues
- None. No open issues.
- **The Monday 2026-12-14 scheduled refresh had not run by 2026-12-15 00:00 UTC.** The last run is 47944198713 (2026-12-07 23:25). The workflow is `active`, and scheduled runs here have come about 13 h late before. Not investigated.

## 3. Technical Learnings
- The per-member page fact above is also recorded in `data/DATA.md`.
- `scripts/check_decisions_log.py` reads any `check_x.py` in a DECISIONS row as a guard name, which must exist in `scripts/`. Write `python -m src.check_contacts` instead of `src/check_contacts.py` in a row.
- A test that asserts a path appears in a workflow step can pass on an `if [ -f ... ]` line. Assert the line that uses the file (`head -c 20000 "$REPORT/contacts.md"`).
- To dry-run a workflow's bash step, extract `run` with `yaml.safe_load`, stub the `gh` calls, and run it with fake `$REPORT` and `$RUNNER_TEMP`.
- Fetching the 69 contact pages takes about 2.5 min from this server at the 1.5 s pace.
- Disk: 5.8 GB free. The T-20 scratch was deleted.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project** (#136 and #138 changed these):
   docs/BRIEF.md
   docs/SPEC_data_schema.md
   data/DATA.md
2. **Check the 2026-12-14 refresh:** `gh run list --workflow refresh.yml --limit 3`. If it never ran, find out why, or run it with `gh workflow run refresh.yml` (ask the owner first). When a run exists, check:
   - the recheck job and the MP-refused step;
   - that `disagreements.json` is unchanged;
   - that `midterm_changes.csv` and the `coe_wards` vacancies changed nothing.
   - The first run with T-20 is whichever runs after 53f0e45. Read its "Check each contact page names its holder" step log for `69 checked`, and see whether an "ourcommons.ca refused the MP contact pages" issue opened.
3. **T-24** (the card's date wording) is the owner's call. With T-20, "last checked" can now mean that the source and the official page agreed that week.
4. **T-25 trial** (suburb block masses), when the owner wants it. The S24 handoff §4 and §5 have the build steps.
5. **Still waiting on the owner:**
   - the City defect report (7 NOT SENT);
   - the league request;
   - the T-3 emails (the draft is in the S23 scratch with a `KEEP` file);
   - the picker tick.
6. **Carried:**
   - when Ward F is filled, remove its `vacancies` entry and add a `midterm_changes.csv` row in one PR;
   - 2027-01-04, the first `recheck` issue (the C469B ward report);
   - the README licence table doesn't list `data/source_disagreements.csv`.

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`. Then run `gh issue list --state open`, `gh pr list` and `gh run list --workflow refresh.yml --limit 3`.
- Checks, with `set -o pipefail` and chained with `&&`:
  - `.venv/bin/python -m pytest tests -q` (383 on master after #138);
  - `tools/todo_ids.py`;
  - `scripts/make_brief.py --check`;
  - `scripts/check_doc_citations.py` (21 warnings is the baseline);
  - `check_assumptions.py`;
  - `check_decisions_log.py --root .`;
  - `check_fit_table.py`;
  - `check_requirements.py`.
- Live contact check: `.venv/bin/python -m src.check_contacts --officeholders site/public/data/officeholders.json --report <scratch>` (about 2.5 min).
- Site: `npx vite build && node scripts/check_dist.mjs dist site/public`, then delete `dist/`.
