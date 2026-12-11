# TODO

The source of truth for what's left. Read first every session; update in place.

**Format contract** (`tools/todo_archive.py` depends on it): top-level items are
`- [ ]` / `- [x]` lines directly under `## Open work`; `###` sub-headings may
group them; closed items are moved to `docs/TODO_archive.md` by the tool, which
leaves a one-line stub under `## Done`. An open item can be stale — reproduce the
symptom and re-measure the stated cause before acting on it.

**Item IDs** (`tools/todo_ids.py`, checked by `tests/test_todo_ids.py`): each
item line starts `- [ ] **T-12. Title.**`. An ID is never reused or renumbered,
and the `## Done` stub keeps it. `python tools/todo_ids.py --next` gives the next
free one; `--assign` numbers items that have none (the check is off until a repo's
first ID). Sub-steps are cited as
"T-12 step 3". `Owner runs:` lines take no ID.

**By-hand actions** only the owner can do (a command a session's permissions
block, a settings change) go under `### Waiting on the owner`, the last group in
`## Open work`, one line each, so they can be collated across repos with
`grep -n '^- \[ \] \*\*Owner runs:'` (anchored, so this example doesn't match):
``- [ ] **Owner runs:** `<command or action>` — why · confirm: `<check>` · urgency · since YYYY-MM-DD``
The SessionStart hook lists the open ones; run each `confirm:` check and tick
the lines that pass.

## Open work

### Next session

### Sources still to verify

- [ ] **T-1. Statistics Canada attribution wording**, before ward populations are published: quote the Statistics Canada Open Licence's required statement in `data/DATA.md` and on the About page.
- [ ] **T-2. Post-2025-election ward boundary report (Policy C469B; due Q4 2026).** Recheck after 2026-12-31; Council documents on eScribe answer 403 to scripts, so read by hand. Done when its status, any proposed adjustments, and its ward populations are recorded in `data/DATA.md` "Ward boundary review", including whether Yellowhead Corridor West moves.
- [ ] **T-3. School-ward boundaries used in the 2025 election.** Both ward bylaws are online and were read on 2026-11-13 (`data/DATA.md` "School wards"). As read, the site names the other ward at 15928 Manning Drive NW and 610 Calgary Trail NW; 17611 34 Street NW, 903 Gateway Boulevard NW, 106 and 104 101 Street NW are open too (`docs/DATA_ISSUES.md` 2026-11-13; `docs/FINDINGS_district_assignment.md` L1). Claude drafts the question, quoting the bylaw text, and asks each board for the terms of its ward layer (the site publishes the board's ward id at three addresses, DECISIONS 2026-12-05); the owner sends it to both boards and Edmonton Elections. Done when their answer on which lines the 2025 vote used at these six addresses is recorded.
- [ ] **T-4. Read the council ward bylaw by hand** (Bylaw 15142 as amended; the City's site answered 404 and 502 to scripts on 2026-11-13). Done when `data/DATA.md` "Council wards" records how it fixes the outer edge, against `docs/DATA_ISSUES.md` 2026-10-21.
- [ ] **T-5. Provincial boundaries: which map applies to the next election.** The committee reported on 2026-11-02 and no establishing bill was listed to 2026-11-05 (`data/DATA.md` "Provincial ridings", read 2026-11-13). Not verified: what the Assembly did with the report (a search result names a Government Motion 45), and the stack report's claim of 21 Edmonton divisions. Done when `data/DATA.md` records what was enacted and which map applies to the next provincial election.

### Map detail phase

- [ ] **T-6. Measure data used per view and per session, zoomed out and tilted.** A zoomed-out tilted session on the phone fetched 13.33 MB (`prototype/README.md`, "Buildings at z10 and z11"), most of it from the frame-rate fly-over. Done when the cost of the opening view and of a typical look around (zoom out, tilt, pan across the river) is recorded, and a size budget for one view is set, or the current cost is judged fine.
- [ ] **T-7. Build glyph files for Noto Sans and Noto Sans Canadian Aboriginal and test pihêsiwin and ᐱᐦᐁᓯᐏᐣ** on Android, iOS and desktop. Done when a test page shows both from our own files.
- [ ] **T-8. Find how much geographic detail the site can carry.** Start with "ghost buildings" (faint, translucent, from the 2019 rooflines layer `jpxi-a9a5`), then add terrain and detail in steps; at each step measure the published size against the host's limits, first-load time and frame rate on a mid-range phone. Done when the limits and the chosen level are recorded with their numbers, and a test holds the size budget. Zoomed out (2026-12-11): the owner chose boxes for the largest buildings at z8 and z9, folded into `buildings.pmtiles` (`prototype/README.md`, the z8 and z9 section).
- [ ] **T-25. Trial block masses for the suburbs at z10 to z12.** Below z13 the size cut-offs drop nearly every house, so the suburbs go blank while industry and downtown stay (owner, 2026-12-11). Trial on the test page: merge each block's small houses into one shape (grow a few metres, merge, shrink back, simplify), raised to the houses' median height, for z10 to z12 only. The open guess is the merge distance: across side yards, not across streets; back lanes are the risk. Measure size, the busiest z10 and z11 tiles, and frame rate tilted on the phone. Going beyond "rooflines pushed up" (DECISIONS 2026-10-13) needs a new DECISIONS row if taken.

### Lenses

- [ ] **T-9. Communities-of-interest lens** (`docs/SPEC_civic_map.md`, amendments). Before building: decide on community league boundaries: the City's GIS layer has 163 with no stated licence and covers 94% of addresses (`data/DATA.md`, "Community leagues — City GIS service"), so either ask the City to publish it under OGL or build the lens on neighbourhoods only; settle the threshold that separates a divided neighbourhood from a digitising sliver; decide what "shared services" means in data terms, if anything. Neighbourhoods are measured already (`data/DATA.md`, "Neighbourhoods").

- [ ] **T-10. Physical-and-natural-boundaries lens** (`docs/SPEC_civic_map.md`, amendments). Before building: download and check the road network's arterial classes; find primary sources for the river valley edge and rail lines (neither is a ready layer on the City portal). Candidates: `data/DATA.md`, "Buildings and physical barriers".

- [ ] **T-11. Population density lens** (`docs/SPEC_civic_map.md`, amendments): a density map with ward boundaries as an overlay, no number per ward. Parked until the owner has looked at 2D and 3D density maps. Growth is a later part: begin by finding how the City forecasts population and what it has stated (`data/DATA.md`, "Population and growth").

### Tier 2

### Build

- [ ] **T-12. `docs/ASSUMPTIONS.md` rows for the 2021 census population, when a published number first uses it** (`data/DATA.md` "Ward population"). Waiting: on 2026-12-04 nothing in `src/` or `site/` read `eg3i-f4bj`, and the index takes a row only once a published number rests on the premise (owner, S17). It fires with T-11 or with the lookup's ward-population line, whichever ships first. The premises to record then: the 4 renumbered neighbourhoods are joined by geometry, not number; all 860 Glenridding Ravine residents count in pihêsiwin; 34 neighbourhood edges moved since census day; a ward total is a sum of counts rounded to 5. Done when that build's PR adds a row for each premise its numbers rest on.
- [ ] **T-15. Repeatable City-versus-board school-ward comparison** through every address, and a sweep of the rest of both ward lines against the bylaw text (audit 2026-11-13, L4; run by hand twice so far). The boards' layers state no licence: compare, do not publish (beyond the ward ids of DECISIONS 2026-12-05). A new module: propose the plan first.
- [ ] **T-20. A weekly check of each `contact_url` page against the published holder** (`docs/FINDINGS_officeholders.md` fix 1, L5). The refresh fetches the 69 pages; a page that no longer names the holder's surname as a whole word in its body, or names someone for a seat published as vacant, holds the run. The only check that catches a holder who left while the source still names them (OH-1). Changes CI: propose the plan first.
- [ ] **T-22. A council vacancy needs a cited `vacancies` entry like the other bodies** (fix 3, L2). A blank `councillor` in `b4er-5rp2` builds as vacant, held only by the diff check (experiment E1). Give `coe_wards` a `vacancies` list and pass its metadata to `vacancy_problems`, with a test.
- [ ] **T-23. The MLA cross-check matches the surname as whole words of the listed surname** (fix 4, L3; OH-3), not as a substring of the whole listed name. With a test on the E6 case ("Brar" against "Brarson, Mr. Different").
### Waiting on the owner

- [ ] **T-24. What the card's date says** (`docs/FINDINGS_officeholders.md` fix 5, L4). "Last checked" means the source was read that day, not that the holder was confirmed. Owner's choice: keep it, say "source read <date>", or keep it once T-20 makes it mean two pages agreed. The About page wording is the owner's.
- [ ] **T-17. Reopen "3D never encodes a quantity" for the density lens, or not.** Waits on the owner seeing 2D and 3D density examples from the stack report.
- [ ] **Owner runs:** `claude.ai Project → Sync: docs/BRIEF.md, and data/DATA.md if not synced since S11` — PR #95 regenerated the brief and the web side can't tell it is stale · confirm: a new Project chat quotes the brief's DECISIONS row dated 2026-11-25 · before the next Claude web chat · since 2026-11-25
- [ ] **Owner runs:** `claude.ai Project picker: tick docs/BRIEF.md, docs/DECISIONS.md, docs/SPEC_civic_map.md, docs/SPEC_lenses.md, docs/SPEC_data_schema.md, data/DATA.md` — the 2026-10-12 chat saw only the first three (the stack research did later read the lens spec) · confirm: a new Project chat lists all six from its file list · low · since 2026-10-12
- [ ] **Owner runs:** `send the City one report of the NOT SENT rows in docs/DATA_ISSUES.md` — defects in City data stay unreported until it goes · confirm: `grep -c "NOT SENT" docs/DATA_ISSUES.md` prints 0 · no deadline · since 2026-10-10
- [ ] **Owner runs:** `send the City the community-league open-data request (Claude drafts on asking) via the portal's dataset request or Mapdesk@Edmonton.ca` — the communities lens uses neighbourhoods only until the City answers · confirm: the City's answer is recorded in `data/DATA.md` "Community leagues — City GIS service" · low, can go with the defect report · since 2026-10-17
  Request details (owner decided 2026-10-17 to ask). The layer exists: `GDB.V_COMMUNITY_LEAGUES` on `gis.edmonton.ca/arcgisintegration/.../DPIM/DPIM_FS/FeatureServer/12`, 163 leagues with bylaw boundary text, no licence stated; the City's printed league map (2024-04-02) is no-reproduction (`data/DATA.md`, "Community leagues — City GIS service"). Ask via the open data portal's dataset request or Mapdesk@Edmonton.ca: publish under OGL – City of Edmonton, without the staff-logon and mailing-address columns. Done when the City has answered and the answer is recorded.
- [ ] **Owner runs:** `send the school-ward question to both school boards and Edmonton Elections (Claude drafts on asking)` — which lines the 2025 vote used at six addresses; details in "School-ward boundaries used in the 2025 election" below · confirm: that item is closed with their answer recorded · no deadline · since 2026-11-14
- [ ] **Owner runs:** `read in a browser: Bylaw 15142 (council wards); the post-2025-election ward boundary report on eScribe; what the Assembly did with the provincial boundaries report` — the sites answer scripts with 403/404/502; each has its own item under "Sources still to verify" · confirm: each of those three items is closed · ward report after 2026-12-31, the rest no deadline · since 2026-11-13

## Done

Closed items moved out of `## Open work` live in **`docs/TODO_archive.md`** — one line each below, reasoning there.

- [x] **Owner runs:** compare the far-zoom building trial on the phone — DONE 2026-12-11 (boxes: outlines and boxes look the same zoomed out, boxes are smaller) · `docs/TODO_archive.md`
- [x] **T-21. A route for the first mid-term change through the cross-check** — DONE 2026-12-10 · `docs/TODO_archive.md`

- [x] **T-13. Flag addresses where sources disagree, whatever their distance from a line** — 2026-12-05 · `docs/TODO_archive.md`

- [x] **T-18. A trigger for a past `recheck_dates` entry: yes or no** — DONE 2026-12-04: refresh.yml `recheck` job opens one issue per passed date; DA-7 VERIFIED for detection · `docs/TODO_archive.md`

- [x] **T-16. Parcels that lie across a district line** — DONE 2026-12-01: 23 addresses with the point on the smaller part, 77 house lots cut by a riding line; DA-6 ACCEPTED (`data/DATA.md` "Parcel polygons — City GIS service") · `docs/TODO_archive.md`
- [x] **T-19. Confirm the first refresh that lands through a PR worked end to end.** — DONE 2026-11-30 · `docs/TODO_archive.md`
- [x] **Owner runs:** `git branch -D template-a104a5f` — DONE 2026-12-05 (deleted at the owner's request in session; it pointed at 0907fb2) · `docs/TODO_archive.md`
- [x] **Owner runs:** `HEARTBEAT_TOKEN` gets Pull requests read/write — DONE 2026-11-30 (refresh run 46530610547 opened PR #106) · `docs/TODO_archive.md`

- [x] **T-14. About page after the audit:** — DONE 2026-11-30 · `docs/TODO_archive.md`

- [x] **Measure weekly address churn, around 2026-11-27** — MEASURED 2026-11-29 · `docs/TODO_archive.md`

- [x] **Run the first audit: address → district assignment** — CLOSED 2026-11-13 · `docs/TODO_archive.md`

- [x] **The refresh can't fetch the MP list: ourcommons.ca answers 403 to the GitHub runner (issue #76).** — BUILT 2026-11-03 · `docs/TODO_archive.md`

- [x] **Survey what Tier 2 can say by automation.** — DONE 2026-10-17 · `docs/TODO_archive.md`

- [x] **A ward population newer than the 2021 Census** — CLOSED 2026-10-17 · `docs/TODO_archive.md`

- [x] **Join the 278 census neighbourhoods to the 407 neighbourhood polygons** — CLOSED 2026-10-17 · `docs/TODO_archive.md`

- [x] **Shareable view link** — CLOSED 2026-10-17 · `docs/TODO_archive.md`

- [x] **Neighbourhood search** — CLOSED 2026-10-17 · `docs/TODO_archive.md`

- [x] **Licence for the Elections Alberta boundary shapefile.** — DONE 2026-10-16 · `docs/TODO_archive.md`
- [x] **Exact attribution text for the Open Government Licence – Edmonton** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **Replace the template `README.md`** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **About and methodology page** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **Check every `landing_url` resolves** — DONE 2026-10-16 · `docs/TODO_archive.md`
- [x] **Weekly refresh workflow on GitHub Actions** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **Diff check and staleness guard** — DONE 2026-10-16 · `docs/TODO_archive.md`
- [x] **Boundary staleness in the page** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **The first lookup page.** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **Downloaders for the office-holder sources** — DONE 2026-10-16 · `docs/TODO_archive.md`

- [x] **Vite build and what it changes in CI** — DONE 2026-10-15 · `docs/TODO_archive.md`

- [x] **Build `src/build_address_index.py`** — DONE 2026-10-15 · `docs/TODO_archive.md`

- [x] **Boundary build** — DONE 2026-10-15 · `docs/TODO_archive.md`

- [x] **Districts worked out per address at build time: proposal written, waiting on the owner.** — DECIDED 2026-10-15 · `docs/TODO_archive.md`

- [x] **Terrain, step 2: draw the terrain under the buildings and decide whether 30 m is enough.** · `docs/TODO_archive.md`

- [x] **Terrain: read the Edmonton window of MRDEM-30, check it, and pack it as elevation PMTiles.** · `docs/TODO_archive.md`

- [x] **Buildings, step 2: draw the tile files in MapLibre on a real phone** · `docs/TODO_archive.md`

- [x] **Check that GitHub Pages serves a `.pmtiles` file by range request, uncompressed, from a test deploy.** — 2026-08-07 · `docs/TODO_archive.md`

- [x] **Buildings, step 1: one trial tippecanoe build of the rooflines to PMTiles, and record the size.** · `docs/TODO_archive.md`

- [x] **Tile files: committed under `site/public/data/` or built at deploy.** — DECIDED 2026-10-13 · `docs/TODO_archive.md`

- [x] **Map: pick the stack.** — 2026-10-13 · `docs/TODO_archive.md`

- [x] 2026-10-10 — Brief §10 tasks 1–4: sources located and verified (`data/DATA.md`), point-in-polygon prototype measured (`prototype/README.md`), schema drafted (`docs/SPEC_data_schema.md`).
