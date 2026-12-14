# Findings: does each district name the person who holds it today? (run of 2026-12-10)

Output of one run of the decision audit briefed in `docs/AUDIT_officeholders.md`.
Verdicts are as of 2026-12-10. No code was changed; the fixes are follow-ups in `TODO.md`.

**Result: no level is UNSOUND. L2 is SOUND. L0, L1, L3, L4 and L5 are CONDITIONAL.**
Today every card names the right person. The guards catch every change a
source makes. They cannot catch a source that stops changing when the holder
does, and then the card's "last checked" date keeps advancing. For the boards,
the Assembly and the Commons, the sources have followed a change within days.
For council, how fast the City's two tables follow one is unproven
(`docs/ASSUMPTIONS.md` OH-1). The first mid-term change has no designed route
through the cross-check, and the only route the code offers would publish a
false `agrees: true`.

## Inputs and limits

- The eight office-holder sources, downloaded fresh on 2026-12-10 by
  `src.download` into scratch. All passed their counts. Rebuilt with
  `build()` against the committed layers, they reproduce the published
  `officeholders.json` exactly, apart from `last_verified`.
- Every published `contact_url` was fetched once on 2026-12-10: 69 pages, all
  answered 200, and each page's text contains the published holder's full name
  or surname. Two MLA pages give a middle name or initial ("Gurtej Singh Brar",
  "Naheed K. Nenshi"), so the full-name test missed them and the surname test
  passed. The two vacant seats have no page.
- Eight mutation experiments, E0–E8, each on a scratch copy of today's raw
  files with one change, rebuilt and compared through `src.diff_check.diff_seats`.
  The results are quoted under the level they bear on. The script was scratch
  and is not committed.
- Not read: the legal instruments that fix who holds each seat (oaths,
  declarations of election, the Speakers' notices of vacancy). They are named
  under L1 from general knowledge only, not quoted.

## Verdicts

### L0. The card states a current holder at the confidence it shows — CONDITIONAL
The card shows a name, "Official page and contact", "Source: … · last checked
<date>", and, after 45 days, "Not re-checked against its source … Check the
official page." What "last checked" covers is the source, not the holder: the
date says we read the source that week. A reader takes it to mean someone
confirmed the person still holds the seat. That reading holds only while the
source follows the holder (L1).

**Condition:** each source of record follows a change in holder within the
45-day threshold, or a second check that does follow it runs weekly (fix 1).
**Sharpest counter-argument:** the warning exists to cover exactly this gap,
and the case where it matters most can never trigger it. A holder who left while
the source still names them gets a fresh date every Monday (E2, L5).
**What would change it:** to SOUND, fix 1, or OH-1 shown SUPPORTED by a real
council change. The link to the official page is a partial correction:
for council it is a different City page from the tables the name comes from
(L3), so a reader who clicks may see the change first.

### L1. Each source of record is the authority on who holds the seat today — CONDITIONAL
| Body | Source read | Behaviour at a change, observed | Verdict |
|---|---|---|---|
| Council | ward layer `b4er-5rp2` column `councillor`; mayor from contacts `e9qt-cc3j` | None observed: no council seat has changed since the 2025 election. Contacts rows were last updated 2025-10-29. The ward layer's `rowsUpdatedAt` moved from 2026-10-19 to 2026-12-07 with byte-identical content (sha256 `621dd15a363e…` on 2026-10-21 and 2026-12-10), so the City re-stamps it without editing it, and the date says nothing about whether the column was reviewed | **UNVERIFIED** (OH-1) |
| EPSB | the board's trustees page | Ward F: the resignation took effect 2026-10-27, and the page read "Ward F - Vacant" by 2026-11-03. It has listed the interim cover since 2026-11-12 | prompt (OH-2) |
| ECSD | the board's trustees page | no change observed | assumed like EPSB (OH-2) |
| MLAs | the Assembly's `contacts.csv` | Division 67: the row left `contacts.csv` and the members page reads "Former Member" (2026-11-03) | prompt (OH-2) |
| MPs | the Commons CSV | Of 37 current Alberta members, one has a `Start Date` of 2025-08-18, a by-election, so the CSV carries a by-election winner. `End Date` is empty on every row: the export lists sitting members only | prompt (OH-2) |

The precedent the brief cites cuts both ways. In `docs/DATA_ISSUES.md`
2026-10-10, the City's school-ward layers kept the previous term's trustees.
The same row records that the council ward layer from the same publisher **was**
updated after the election. What is unproven is the mid-term case: whether the
City edits the `councillor` column and the contacts table when one member
leaves, and how fast.

The legal record behind each seat: for council and trustees, the returning
officer's declaration and the oath of office; for MLAs and MPs, the official
return and the Speaker's notice of a vacancy. Every council source is the
City's, so for council an independent check can only come from another City
surface (L3).

**Sharpest counter-argument:** the council row rests on a GIS attribute column
nobody at the City is known to treat as a roster, checked against a table that
hasn't changed in 13 months. Both could stay as they are through a resignation.
**What would change it:** a mid-term council change observed in both tables, or
fix 1, which takes the question out of the source's hands.

### L2. The join puts the right person on the right district — SOUND
Every path through `build()` that publishes `vacant: true`, and what holds it:

| Path | Code | Held by | Shown by |
|---|---|---|---|
| Ward layer `councillor` blank for a ward | `src/build_officeholders.py:258` | **Only the diff check** (`seat_name_or_vacant`, review) and `check_refresh_diff.py`. `vacancy_problems` is passed EPSB, ECSD, MLA and MP metadata only (`:339`), and `coe_wards` carries no `vacancies` | E1: the build passes; the diff reports the name→null and vacant false→true change |
| EPSB / ECSD ward missing from the page | `:269`, `:279` | `vacancy_problems`: a seat that is vacant but not in the source's `vacancies` stops the build. ECSD has no `vacancies` in `SOURCES`, but `download()` writes `[]` for every page source (`src/download.py:398`), so it is covered | the existing tests (`test_vacant_seats_must_match_the_listed_vacancies`) |
| MLA division missing from `contacts.csv` | `:290-293` | `vacancy_problems` (`ab_mlas`) | E8: the build stops, "provincial_riding:28: vacant but not in ab_mlas vacancies" |
| MP riding with no member, or a renamed riding | `:322-329` | `vacancy_problems` (`ca_mps` gets `[]`) | E7, renamed in the CSV only: the build stops. The message reads "vacant but not in ca_mps vacancies", not "renamed" |
| MP rows kept after a 403 | `:309-315` | `_published_mp_rows` and the vacancy check, with `SOURCES["ca_mps"]` vacancies | existing tests |

A renamed provincial division stops the build (the `contacts.csv` name against
the boundary name, `:294-295`). A federal rename stops it as a vacancy (E7).
Both fail closed.

**The one gap:** a council vacancy is the only kind that needs no cited
confirmation. It is still held for a person, so it is not published unseen,
but the person sees "vacant" with no record of who confirmed it, where every
other body needs a `vacancies` entry with a source (fix 3).
**Sharpest counter-argument:** the diff check holds it, so the gap only
changes what the reviewer is asked to cite. That is why this level is SOUND.

### L3. The cross-checks catch what they are for — CONDITIONAL
| Body | Can catch | Cannot catch |
|---|---|---|
| Mayor, against the 2025 results | a contacts table that names someone who didn't win | anything after a mid-term change, which **stops the build** (E4) |
| Trustees, against the 2025 results | a board page that names someone who didn't win | the same: Ward F filled by anyone **stops the build** (E5). A vacant seat skips the check |
| Councillors, against `e9qt-cc3j` | a mis-joined ward, a layer that alone changed | both City tables still naming someone who left (E2) |
| MLAs, against the members page | `contacts.csv` lagging the members page on a division | a new member whose listed name contains the old surname anywhere (E6: `contacts.csv` "Brar" against a listed "Brarson, Mr. Different" passes). The members page is the same publisher |
| MPs | nothing (`cross_check: null`) | a wrong row in the Commons export |

**The mid-term route is missing.** `docs/SPEC_data_schema.md` §4 says that
after a resignation or by-election "that seat's cross-check falls back to
none". The code has no fallback: `check()` compares with the 2025 winner
whatever has happened since. The only way a filled Ward F, or a new mayor,
gets through without a code change is a `data/name_variants.csv` entry pairing
the new holder with the 2025 winner. E5b did that, and the build passed and
published `cross_check: {"source_id": "coe_election_results_2025", "agrees": true}`
for a trustee the results don't name. That would be a false published record,
and the file's own rule ("approved as the same person") would be broken to make it.
Today it fails closed, and every refresh is held until someone acts. Ward F's
page gives no by-election date as of 2026-12-10.

`data/name_variants.csv`: both pairs are still the same person (the ward page
title reads "Mike Elliott", the ECSD Ward 76 page names Lisa Turchansky). The
key is (seat, name, name), so an approval does not carry over to a new holder.

MPs: no second primary source was found. A candidate not checked here is the
Library of Parliament's Parlinfo, a different body of Parliament from the
Commons publisher.

**Sharpest counter-argument:** every cross-check either shares a publisher with
its source or expires at the first mid-term change, so none tests the
question this audit is about.
**What would change it:** fix 2 for the mid-term route; fix 1 gives every body
a check against a page that does follow the holder.

### L4. `last_verified` means what the card says — CONDITIONAL
`last_verified` is the source's `retrieved_at[:10]`
(`src/build_officeholders.py:228`): the day we read the file. SPEC §4's wording,
"the date a refresh last confirmed this row against its source", is literally
true: the row matched its source that day. The card's "last checked" is read
as more than that.

- Paths where the date does not move: the kept MP rows after a 403 (`:311-312`),
  and a held refresh, which advances nothing. No other path in `build()`.
- `contact_url` pages: fetched once on 2026-10-16 and once by this run. Nothing
  in the refresh reads them.
- The source's own update date (`publisher_updated_at` in `fetch.json`) is
  recorded but not published. It would not help for the ward layer, whose date
  moves without edits (L1).

**Sharpest counter-argument:** a source that has not moved for 13 months
(`e9qt-cc3j`) gets the same "last checked this week" as one that changed this
week, and the reader can't tell them apart.
**What would change it:** fix 1 (the date then means two surfaces agreed this
week), or a wording change on the card (fix 5, the owner's call).

### L5. What an unattended refresh can publish about a holder — CONDITIONAL
`check_refresh_diff.py` lets `officeholders.json` differ only in `last_verified`.
E0–E8 confirm that every **change** in a source either stops the build or is
held by the diff check. The opposite case, a holder who left while the source
still names them (E2), is a run where nothing changes. It passes, publishes,
and moves every "last checked" forward.

What would show E2 to a person: no automated check. The 45-day warning never
fires, because the date keeps moving. The `recheck_dates` calendar has no entry
for it, because a resignation has no date to put there in advance. What is left is a reader who
clicks through to the official page, sees someone else, and uses the About
page's corrections link to open a GitHub issue. Every past holder change
(EPSB Ward F, division 67; issues #76 and #88) was caught because the
source changed its count, which is the case the guards cover.

**Condition:** OH-1 and OH-2 hold, that is, each source follows its holder
within the threshold.
**Sharpest counter-argument:** the refresh treats "the source did not change"
as "the fact is confirmed", and makes the card look fresher each week it stays
wrong.
**What would change it:** to SOUND, fix 1.

*Fix 1 applied 2026-12-14 (T-20, `src/check_contacts.py`). Per-member
Assembly and Commons pages keep naming a member who has left, so there the
check reads the page's own current/former status, not the name; see
`data/DATA.md` "Office holders in use". Not re-judged here.*

## Fixes, ranked (follow-ups; none applied)

1. **A weekly check of each `contact_url` page against the published holder**
   (T-20). Fetch the 69 pages in the refresh. A page that no longer contains the
   holder's surname as a whole word, or that names someone for a seat published
   as vacant, holds the run for review. This is the only proposal that catches
   E2, and for council it adds a City surface the name does not come from. It
   costs about 70 requests a week at the 1.5 s pace. It changes CI, so the plan
   is proposed first.
2. **A designed route for the first mid-term change** (T-21). An owner-approved
   list, like `vacancies`, giving the seat, the date and the publisher's page,
   that sets that seat's `cross_check` to null, as SPEC §4 already says. Plus a
   test that a `name_variants` entry against the election results cannot pair
   a seat listed there. Due before EPSB Ward F is filled, or any council or
   mayor change. It changes a data rule, so the plan is proposed first.
3. **A council vacancy needs a cited `vacancies` entry like the other bodies**
   (T-22). Give `coe_wards` a `vacancies` list and pass its metadata to
   `vacancy_problems`. Small; test it with E1.
4. **The MLA cross-check compares the surname as whole words of the listed
   surname** (the part before the comma), not as a substring of the whole
   listed string (T-23). Small; test it with E6.
5. **What the card's date says** (T-24, the owner's call). Options: keep "last
   checked"; say "source read <date>"; or, after fix 1, keep "last checked",
   which then means two surfaces agreed. The About page text was approved by
   the owner, so it is not changed here.

Not a fix: the `End Date` filter on the MP rows (`:319`) never removes
anything, because the export lists sitting members only. It is harmless, and
the count of 37 is the real guard. `data/DATA.md` "MPs" now says so.

No publisher defect was found, so nothing was added to `docs/DATA_ISSUES.md`.
The ward layer's re-stamped date is not wrong, only uninformative.

## What this run got wrong

- **I first read DATA_ISSUES 2026-10-10 as evidence that the council layer goes
  stale.** On reading the row whole, it says the opposite for council: the ward
  layer was updated correctly after the election. Only the school-ward layers
  were stale. The brief framed it the same way. OH-1 is therefore UNVERIFIED,
  not shown wrong, and L1's council row was rewritten.
- **The contact-page check in this run has the weakness L3 faults in the MLA
  check:** it tests a surname as a substring of the page text, and a
  first pass that grepped the MLA pages for "Former" matched the site's
  navigation on every page and meant nothing. The check proves 2026-12-10 only.
  Fix 1 must match whole words in the page body, not substrings of the page.
- **The brief, and the code comment at `:319`, assume `End Date` marks a
  departed MP.** It is never filled in this export. It does no harm, but
  "current members only (End Date empty)" described a filter that does nothing.
- **"Nothing would ever show E2 to a person" was the brief's framing, and my
  first draft repeated it.** It is a confident negative. A reader can: the
  official-page link and the About page's corrections route exist. The
  finding is "no automated check", and L5 says that.
- **E6 mutated the members page rather than `contacts.csv`.** That is the
  direction the cross-check exists for (`contacts.csv` stale, members page
  current), but it is a constructed name, not an observed one. How often a new
  member's name contains the previous member's surname is unmeasured.
