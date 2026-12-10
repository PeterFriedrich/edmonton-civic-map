# AUDIT LEDGER — what has been audited, when, and what came back

One row per **executed audit run**. This is the coverage map the audit docs
don't give individually: briefs are reusable *instruments*, findings docs record
*one run's output*, and the `project-audit` skill deliberately picks ONE target
per session — so nothing else says what has and hasn't been looked at. This does.

Rules: add a row when an audit **executes** (not when a brief is written); every
row carries a **pointer to the findings doc**; verdicts are **point-in-time** — a
row says the target was audited *as of that date*, not that it's still clean
after later changes. Not part of any session's mandatory reading — open it to
scope an audit or to check what has already been covered. Audits are framed
top-down, fundamental decisions first.

## Executed audits

| Date | Target / scope | Instrument | Output | Verdict (one line) | Outstanding |
|------|----------------|------------|--------|--------------------|-------------|
| 2026-11-13 | Address → district assignment: the chain from a typed or clicked address to its five districts (decision audit, L0–L5) | `docs/AUDIT_district_assignment.md` | `docs/FINDINGS_district_assignment.md` | No level UNSOUND. L3 (processing) and L5 (browser) SOUND. L0, L1, L2, L4 CONDITIONAL: the build is right on the layers it is given, but the school-ward layers are not proven to be the lines the boards' bylaws describe, and the 20 m note does not cover source disagreement. | Six addresses to put to Edmonton Elections and the boards; a per-address "sources disagree" flag; the council ward bylaw unread; no trigger on `recheck_dates`; parcels across a line unmeasured (`TODO.md`; `docs/ASSUMPTIONS.md` DA-1 to DA-8) |
| 2026-12-10 | District → office holder: the card's name, vacancy, contact link and "last checked" date for all 71 seats (decision audit, L0–L5) | `docs/AUDIT_officeholders.md` | `docs/FINDINGS_officeholders.md` | No level UNSOUND; L2 (join) SOUND. L0, L1, L3, L4, L5 CONDITIONAL: every source change is caught, but a holder who left while the source still names them passes with a fresh date, and for council the source's promptness is unproven; the first mid-term change has no route through the cross-check except a false `agrees: true`. All 71 seats correct on 2026-12-10. | A weekly contact-page check; a mid-term cross-check route; a council vacancy with a cited entry; whole-word MLA surname match; the card's date wording (`TODO.md` T-20 to T-24; `docs/ASSUMPTIONS.md` OH-1 to OH-4) |

## Queued — briefed, not yet run

- None.

## Never audited (candidates, roughly ranked)

Ranked by harm to the site's one answer, "who represents me?" (2026-11-13).

1. ~~Address → district assignment.~~ Run 2026-11-13, row above. Re-run when a board or Edmonton Elections answers, when a school-ward or council layer is republished, or when a new provincial map is enacted.
2. ~~District → office holder.~~ Run 2026-12-10, row above (brief `docs/AUDIT_officeholders.md`). Re-run after the first mid-term change in any seat, or when fix 1 (T-20) lands.
3. **What an unattended refresh can publish.** `data/diff_rules.json` severities, `scripts/check_refresh_diff.py`, "new addresses pass without review" (SPEC §9.6), and the two November carve-outs (vacancies, kept MP rows). List every path from a source change to the live site with no person in it.
4. **"An address never leaves the browser."** Per-street fetches show the host which street was looked up (hashing was rejected 2026-10-13). Also: share links, console and error output, and the "no outside requests" rule (`check:dist`, smoke).
5. **Source of record and currency.** Each `source_url` opens a page that shows the fact, the staleness thresholds (45 and 180 days) against how often each source really changes, licences and attribution (TODO "Exact attribution text").
6. Neighbourhood search and the lenses (lower: the answer comes from the address index).
