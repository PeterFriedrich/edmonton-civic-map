# Session handoff: 2026-12-05 → 2026-12-08, S21. Office-holder audit brief

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** started 2026-12-05, handoff 2026-12-08, S21.
- **PRs:** #126 (merged by the owner), and this handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:** read S20, then write the read-cold audit brief for district → office holder (ledger "Never audited" #2). The brief only, not a run.

## 2. Current State
### ✅ Completed
- **S20 read; owner-run confirms run.** None passed: `grep -c "NOT SENT" docs/DATA_ISSUES.md` is 7, T-3 and the community-league and browser-read items are open, and the two claude.ai items are checked on the owner's side (asked, no answer).
- **PR #126, merged; fbc0be0 is on origin/master** (`merge-base --is-ancestor`, checked). It contains:
  - `docs/AUDIT_officeholders.md`, modelled on `docs/AUDIT_district_assignment.md`: why this target, an 8-step grounding order, the L0–L5 decision stack, out of scope, output shape. No findings.
  - `docs/AUDIT_LEDGER.md`: listed under "Queued — briefed, not yet run"; inventory #2 says "Briefed 2026-12-05".
- **Questions the brief puts to the run** (pointers for the runner, not findings):
  - L0/L5: a holder who left while the source still names them. The refresh changes only `last_verified`, passes `check_refresh_diff.py`, and the card's "last checked" moves forward.
  - L1: councillors come from the ward layer's `councillor` column (`b4er-5rp2`). DATA_ISSUES 2026-10-10 shows that kind of column going stale on the school-ward layers.
  - L2: list every path through `build()` that publishes `vacant: true` with no confirmed vacancy, and the guard for each. Example: a blank `councillor` gives `name=None` with no cross-check, and `vacancy_problems` never reads the ward layer: only the EPSB, ECSD, MLA and MP metadata are passed (`src/build_officeholders.py:258-261`, `:339`). The diff check holds a `vacant` change for review.
  - L3: the MLA cross-check is a substring test (`norm(last) in norm(listed_name)`, `:299`). Council is checked against the contacts table `e9qt-cc3j`, not updated since 2025-10-29. Mayor and trustees are checked against the 2025 results, which stop being valid at the first mid-term change. MPs have no cross-check.
  - L4: `last_verified` is the source's `retrieved_at[:10]` (`:228`), a download date. The `contact_url` pages were fetched only once, on 2026-10-16.
- **The 2026-12-07 weekly refresh is clean** (run 47944198713, PR #127 merged by the run):
  - the `recheck` job printed "no recheck date has passed"
  - "Report a refused MP download" succeeded and the log shows no MP block
  - `disagreements.json` was unchanged
  - the commit touched only addresses, `layers.json`, `neighbourhoods.json` and `officeholders.json`, which `check_refresh_diff.py` limits to dates

### ⚠️ In Progress
- **T-3 emails** are with the owner to send. Drafts: `/tmp/claude-1000/-home-opc-edmonton-civic-map/77637559-c6e1-4fdc-9919-b4f5e20028ad/scratchpad/t3-school-ward-question.md` (it existed on 2026-12-05; that scratch folder is deleted after 7 days unused, around 2026-12-12). When they are sent, change the `docs/DATA_ISSUES.md` 2026-11-13 row from NOT SENT to the sent date.

### ❌ Blocking Issues
- None. No open issues.

## 3. Technical Learnings
- **`check_doc_citations.py` warns twice on a new audit brief.** It can't resolve `.claude/skills/project-audit/SKILL.md`, and the brief names a `FINDINGS_*.md` that doesn't exist yet. The baseline is now **22 warnings** (was 20). The FINDINGS warning goes when the run writes the file.
- **No TODO item covers office holders.** The audit is tracked only by the ledger's "Queued" entry.
- **`docs/ASSUMPTIONS.md` has no office-holder rows.** The run starts IDs at `OH-1`.

## 4. Next Steps (prioritized)
1. **Run the office-holder audit** (the owner's choice for after the brief). Use the `project-audit` skill and follow `docs/AUDIT_officeholders.md` in order.
   - Read the DECISIONS rows whole. Summarise `officeholders.json` with python; never `Read` it.
   - Fetch today's official pages with certifi's CA bundle.
   - Write `docs/FINDINGS_officeholders.md`, ending with "What this run got wrong".
   - Close the loop: add the ledger row and move the entry out of "Queued", add the `OH-n` rows to ASSUMPTIONS, add TODO follow-ups, and add NOT SENT rows to DATA_ISSUES for any publisher defect. Then open a PR.
2. **When the owner says the T-3 emails went:** update the DATA_ISSUES row. Record each answer in `data/DATA.md` "School wards". If a board objects, remove its rows from `data/source_disagreements.csv` and rebuild (DECISIONS 2026-12-05).
3. **Next drafts when asked:** the City email (the 7 NOT SENT rows plus the community-league request).
4. **T-15** (a repeatable school-ward comparison; a new module, so propose the plan first).
5. **Monday 2026-12-14 refresh:** the same checks as above (`gh run list --workflow refresh.yml`; recheck job output; MP-refused step; `disagreements.json` unchanged).
6. **2027-01-04:** the first real `recheck` issue (2026-12-31, the C469B ward report). Act on it per T-2.
7. **About 2027-06-03:** the T-13 entries reach 180 days. Re-query both board layers (S19 §3), then bump `last_verified` or remove rows.

## 5. Restoration Procedure
- `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`, then `gh issue list --state open`, `gh pr list` and `gh run list --status failure --limit 5`. The last failures are from 2026-11-24/25 (Pages, fixed by the job split).
- Checks, with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q`: 340 on master
  - `tools/todo_ids.py`, `scripts/make_brief.py --check`
  - `scripts/check_doc_citations.py` (22 warnings is the baseline), `check_assumptions.py`, `check_decisions_log.py --root .`
- Site checks: not run this session; no site code changed.
- Owner-run confirms: `grep -c "NOT SENT" docs/DATA_ISSUES.md` prints 7.
