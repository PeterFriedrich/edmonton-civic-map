# Session handoff: 2026-12-10, S22. Office-holder audit run

## 0. Session Metadata
- **Model:** Opus 5.5 (`claude-opus-5-5`) for the whole session, no switch.
- **Effort:** `$CLAUDE_EFFORT` reads `high` (checked at handoff).
- **Date / session #:** 2026-12-10, S22.
- **PRs:** #129 (merged by the owner 2026-12-10T15:03Z; 94acb05 is on origin/master, `merge-base --is-ancestor` checked), and this handoff's PR.

## 1. Goal
- **Project:** Edmonton Civic Map, a public lookup answering "who represents me, and who is responsible for what?" for any Edmonton address. Descriptive only.
- **This session:** read S21, run the owner-run confirms, then run the office-holder decision audit (`docs/AUDIT_officeholders.md`, ledger inventory #2).

## 2. Current State
### ✅ Completed
- **Owner-run confirms:** none passed. `grep -c "NOT SENT" docs/DATA_ISSUES.md` is 7. T-3, the community-league request and the browser reads are still open. The owner wasn't asked about the two claude.ai lines this session.
- **Template notice:** upstream changed `docs/CLAUDE_WEB.md`, `tests/test_todo_archive.py` and `tools/todo_archive.py` (7c43fbf...7042c8e). I told the owner; I didn't evaluate or apply them.
- **Audit run, PR #129, merged.** `docs/FINDINGS_officeholders.md`: no level UNSOUND; L2 SOUND; L0, L1, L3, L4 and L5 CONDITIONAL. All 71 seats are correct on 2026-12-10. Today's 8 sources rebuild to the published file exactly, and all 69 `contact_url` pages name the holder.
  - Findings from the mutation experiments (E0–E8, on scratch copies of the raw files):
    - E2: a holder who left while the source still names them passes the refresh with a fresh `last_verified`.
    - E4/E5: a mid-term change (a new mayor, or EPSB Ward F filled) stops the build. The only way through is a `name_variants` entry, which would publish a false `agrees: true` (E5b).
    - E1: a blank council `councillor` builds as vacant, held only by the diff check. Every other body needs a cited `vacancies` entry.
    - E6: the MLA surname substring test passes "Brar" against "Brarson, Mr. Different".
    - E7 (a renamed federal riding) and E8 (an MLA missing from `contacts.csv`) stop the build.
  - Loop closed:
    - `docs/AUDIT_LEDGER.md`: row added, "Queued" set to None, inventory #2 struck.
    - `docs/ASSUMPTIONS.md`: rows OH-1 to OH-4.
    - `TODO.md`: T-20 to T-23 under Build, T-24 under Waiting on the owner.
    - `data/DATA.md`: the ward layer's `rowsUpdatedAt` moves without edits; the MP `End Date` is never filled; the contact pages were re-fetched 2026-12-10.
    - `docs/BRIEF.md` regenerated.
  - No DECISIONS row; no DATA_ISSUES row (no publisher defect found).

### ⚠️ In Progress
- **T-3 emails** are still with the owner. The draft is at `/tmp/claude-1000/-home-opc-edmonton-civic-map/77637559-c6e1-4fdc-9919-b4f5e20028ad/scratchpad/t3-school-ward-question.md`. It still existed on 2026-12-10 and is deleted around 2026-12-12 unless kept. Copy it or add a `KEEP` file if it is still needed.

### ❌ Blocking Issues
- None. No open issues.

## 3. Technical Learnings
- **`scripts/make_brief.py` with no flag prints the brief to stdout. `--write` writes it.** `--check` fails `tests/test_brief.py` whenever `TODO.md`, `docs/ASSUMPTIONS.md` and the like change.
- **`check_doc_citations.py` baseline is now 21 warnings** (was 22; the FINDINGS file now exists).
- **The ward layer's `rowsUpdatedAt`, the Assembly's "Date file created" and `contacts.csv` are not currency signals.** The first moves with byte-identical content. The second is stamped at request time.
- **A scratch rebuild against fresh raw files:** `python -m src.download --out <scratch>/raw <sources…>`, then call `src.build_officeholders.build(raw, layers, load_variants(), Path("site/public/data"))`, with `layers[i]["_path"]` set to `site/public/data/<file>`. Compare with `src.diff_check.diff_seats(old, new)`. The experiment script isn't committed.
- **EPSB Ward F's page** (2026-12-10) names Anderson and Sawyer as cover, with no by-election date.

## 4. Next Steps (prioritized)
1. **Press Sync in the claude.ai Project** (changed by #129, merged):
   docs/BRIEF.md
   data/DATA.md
2. **T-21 plan** (a mid-term cross-check route). It is due before Ward F is filled. Propose the plan to the owner first: an owner-approved list (seat, date, source_url) that sets that seat's `cross_check` to null, per SPEC §4, plus a test barring a `name_variants` entry against the election results for such a seat.
3. **T-20 plan** (a weekly contact-page check in `refresh.yml`). It changes CI, so propose it first. Match whole words in the page body, not substrings of the page.
4. **T-22 and T-23:** small code changes, each with a test built from the E1 or E6 case. Break each guard on purpose to confirm its test goes red.
5. **Ask the owner about T-24** (the card's "last checked" wording) and the template update (evaluate per `docs/COPIER.md`).
6. **Monday 2026-12-14 refresh:** check `gh run list --workflow refresh.yml`, the recheck job output, the MP-refused step, and that `disagreements.json` is unchanged.
7. **When the owner says the T-3 emails went:** change the DATA_ISSUES 2026-11-13 row to the sent date. Record the answers in `data/DATA.md` "School wards".
8. **2027-01-04:** the first real `recheck` issue (2026-12-31, the C469B ward report). Handle it per T-2.

## 5. Restoration Procedure
- Run `cd ~/edmonton-civic-map && git fetch && git checkout master && git pull`. Then run `gh issue list --state open`, `gh pr list`, and `gh run list --status failure --limit 5`.
- Checks, with `set -o pipefail`:
  - `.venv/bin/python -m pytest tests -q`: 340 pass on master.
  - `tools/todo_ids.py`.
  - `scripts/make_brief.py --check`.
  - `scripts/check_doc_citations.py`: 21 warnings is the baseline.
  - `check_assumptions.py`.
  - `check_decisions_log.py --root .`.
- Owner-run confirms: `grep -c "NOT SENT" docs/DATA_ISSUES.md` prints 7.
