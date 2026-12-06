# Audit brief: does each district name the person who holds it today?

A read-cold instrument for a **decision audit** (`.claude/skills/project-audit/SKILL.md`,
family a) of the step from a district to the office holder the card names for
it. It holds the grounding order and the questions, never the findings: a run
writes `docs/FINDINGS_officeholders.md` and a row in `docs/AUDIT_LEDGER.md`.

**Why this target next.** The district audit (2026-11-13) checked that an
address gets the right districts. This one checks the card that hangs off each
district: the name, the vacancy, the contact link and the "last checked" date.
A wrong name here is less confident than a wrong district, because the card
links to the official page, but it is the line people read. The guards
in this step mostly check that the build agrees with itself and that two
lists agree with each other. The run has to find out whether any of them would
notice a source that is still answering and still being parsed, but no longer
current.

## Grounding order (read before writing any finding)

1. `docs/SPEC_civic_map.md` (the founding brief), then `docs/SPEC_data_schema.md`
   §4 (`officeholders.json`), §5, §6 and §8 in full.
2. Every `docs/DECISIONS.md` row about office holders, the refresh or staleness,
   **read whole, never cut**: 2026-10-09 "Currency by design", 2026-10-10
   staleness thresholds, party or caucus, and the weekly refresh; 2026-10-16
   "Office holders are built into `officeholders.json`", the diff check, the
   refresh workflow, and "A passing refresh may change dates and address files";
   2026-11-03 vacancies and the 403 from ourcommons.ca; 2026-11-17 `listed_as`;
   2026-11-30 the refresh PR; 2026-12-05 the refused MP download issue. Also
   any later row that amends one.
3. `docs/DATA_ISSUES.md`, every row. The 2026-10-10 row is this target: the
   City's school-ward layers carried the previous term's trustees in a column
   that describes itself as current, on a dataset refreshed that week.
4. `data/DATA.md`: "Sources" (the office-holder paragraphs, vacancies, name
   variants), "Council wards", "Mayor and councillor contacts", "2025 election
   results", "Trustees — board websites", "MLAs", "MLA list", "MPs".
   Then `data/name_variants.csv` and the `vacancies` entries in `src/download.py`.
5. The code: `src/build_officeholders.py`, the office-holder sources in
   `src/download.py` (counts, `vacancies`, `keep_published_on_403`),
   `data/diff_rules.json`, `src/diff_check.py` (seat rules),
   `scripts/check_refresh_diff.py`, and the card in `site/src/app.js`
   (where it shows `last_verified`, the stale note and the contact link).
6. `tests/test_build_officeholders.py` and the office-holder tests in
   `tests/test_download.py`: what each one breaks on.
7. `docs/ASSUMPTIONS.md`. It has no office-holder row as of 2026-12-05, so
   every premise below that no test proves is a candidate row (`OH-1` on).
8. GitHub history of the seats: refresh issues #52, #69, #88 and any
   `refresh` or "ourcommons.ca refused" issue since, open or closed.

Data rules: never `Read` `officeholders.json` or a raw source; summarise it with
a short python script (`docs/TOKEN_EFFICIENCY.md`). The raw sources are in
`data/raw/` on the server (gitignored). To compare with today's official pages,
fetch them with Python and certifi's CA bundle (the box's own bundle fails on
ourcommons.ca, edmonton.ca and elections.ca). eSCRIBE answers this server with
403: ask `civic-docs-index` for a council document instead of retrying.

## The decision stack (evaluate top-down; an UNSOUND level moots those below)

**L0. Should the card state a current holder at the confidence it shows?**
The card names one person, links the official page, and says "last checked
<date>". The 45-day threshold then warns "Not re-checked against its source".
Between a resignation, a death or a by-election and the next refresh, the card
is wrong. After the refresh it is right only if the source of record moved.
Does the card's wording say more than the pipeline knows? Is "the
official page" link enough of a correction for a reader, given that it is
the publisher's own page?

**L1. Is each source of record the authority on who holds the seat today?**
For each body, name the record that legally fixes who holds the seat (an
oath, a Clerk's or Returning Officer's record, a Speaker's notice, a writ).
Then check whether the source we read follows that record, and how fast:
- Council: councillors from the ward layer `b4er-5rp2` attribute `councillor`,
  mayor from the contacts table `e9qt-cc3j` (rows last updated 2025-10-29). Is a
  GIS layer's attribute column a roster? DATA_ISSUES 2026-10-10 shows the same
  kind of column on a sister layer going stale for a full term.
- Trustees: each board's trustees page, scraped (no export). EPSB Ward F
  showed an interim label from 2026-11-12 (`listed_as`). What does each board
  page do at a resignation, a by-election and an appointment?
- MLAs: the Assembly's `contacts.csv`. What does it do between a resignation
  and a by-election? Division 67 shows "Former Member" on the members page.
- MPs: the House of Commons CSV, the only source. What do `End Date` and a
  vacant riding look like in it?
The sharpest risk: a source that answers 200, parses to the right count and
still names someone who left.

**L2. Does the join put the right person on the right district?**
- Council: ward name through `norm()` (syllabics, apostrophe style, "Ward ").
- Trustees: ward letter or number from the page's link or heading.
- MLAs: division number, with a check that `contacts.csv`'s division name
  matches the boundary file's.
- MPs: constituency **name** only (`norm()` turns the em dash into a space),
  current members only (`End Date` empty), more than one is a problem.
- Neighbouring ridings (9 provincial, 4 federal) join the same way.
What happens when a federal riding is renamed by Act, or a division's name
changes between `contacts.csv` and the boundary layer? List every path through
`build()` where a seat publishes `vacant: true`. For each, name the guard
that stops or holds it when no vacancy was confirmed. Find the guard in the
code; don't settle for having found nothing that publishes it (the skill's
warning on confident negatives).

**L3. Do the cross-checks catch what they are for?**
Name, for each body, which error its cross-check can catch and which it can't:
- Mayor against the 2025 results, which stop being a valid check at the first
  mid-term change (SPEC §4). What does the build do then: fail, fall back to
  no check, or keep passing?
- Councillors against `e9qt-cc3j`: both City, and the contacts table has not
  changed since 2025-10-29. Do two stale City tables agree with each other?
- Trustees against the 2025 results: the same mid-term problem. Ward F is
  already past it. A vacant seat skips the check.
- MLAs against the members page: same publisher, and the test is whether the
  surname appears **inside** the listed name (`in`, not equality). What
  would that accept?
- MPs: no cross-check (`cross_check: null`). Is there a second primary source?
- `data/name_variants.csv`: each pair approved 2026-10-16. Is each still the
  same person, and does an approval for a seat survive a new holder there?

**L4. Does `last_verified` mean what the card says?**
`last_verified` is the source of record's `retrieved_at` date: the day we
downloaded a file, not the day the publisher last confirmed the fact. SPEC §4
says "the date a refresh last confirmed this row against its source". The card
says "last checked". For a source whose own update date is months old, what
did the refresh check? Kept MP rows (a 403 from ourcommons.ca) carry their old date. Is
that the only path where the date does not move? `contact_url` pages were all
fetched once on 2026-10-16. Does anything since confirm that each one still
names the holder?

**L5. What can an unattended refresh publish about a holder?**
`check_refresh_diff.py` lets `officeholders.json` differ only in
`last_verified`. So a changed name, vacancy, contact or affiliation is held,
and only a date passes on its own. Is that the whole set? The case to test
is the opposite one: a holder who left while the source still names them. That
refresh changes nothing but the date, passes, and advances "last checked".
Name what, if anything, would ever show that case to a person.

## Out of scope here (each is its own target in the ledger)
Address → district (run 2026-11-13), the refresh's guard coverage as a whole
(ledger #3, beyond the office-holder rows), the privacy promise (#4), and
whether the 45 and 180 day thresholds fit how often each source changes (#5).
L4 asks only whether the date shown means what the card says.

## Output shape
One verdict line per level (SOUND / CONDITIONAL / UNSOUND), with the sharpest
counter-argument and the evidence that would change it. Then fixes, ranked.
Then **What this run got wrong** (required, never empty). Finish with step 5 of
the skill: a ledger row, `docs/ASSUMPTIONS.md` rows (`OH-n`) for each unproven
premise found, TODO follow-ups and any DECISIONS row. Anything that should go to
a publisher goes in `docs/DATA_ISSUES.md` as NOT SENT.
