# TODO — archive of CLOSED items

Closed work moved out of `TODO.md` so the file that is read at the start of **every** session carries only live work. **Nothing here is a to-do.**

`TODO.md`'s `## Done` section keeps a one-line entry for each of these, so the *never redo a closed item without asking* rule still works by grepping there; this file holds the reasoning behind each one.

Items are verbatim as they were closed, newest-moved first in the order they appeared in `TODO.md`. Line numbers and "next up" markers inside them are historical — do not act on them.

---

- [x] **T-20. A weekly check of each `contact_url` page against the published holder** (`docs/FINDINGS_officeholders.md` fix 1, L5). The refresh fetches the 69 pages; a page that no longer names the holder's surname as a whole word in its body, or names someone for a seat published as vacant, holds the run. The only check that catches a holder who left while the source still names them (OH-1). Changes CI: propose the plan first. DONE 2026-12-14: `src/check_contacts.py` in `refresh.yml`; MLA and MP pages are per member, so they are checked on their current/former status too (DECISIONS 2026-12-14).

- [x] **T-22. A council vacancy needs a cited `vacancies` entry like the other bodies** — DONE 2026-12-11: `coe_wards` has a `vacancies` list; tests E1-based in `tests/test_build_officeholders.py`. (fix 3, L2). A blank `councillor` in `b4er-5rp2` builds as vacant, held only by the diff check (experiment E1). Give `coe_wards` a `vacancies` list and pass its metadata to `vacancy_problems`, with a test.

- [x] **T-23. The MLA cross-check matches the surname as whole words of the listed surname** — DONE 2026-12-11: both cut at the first comma (contacts.csv has "Amery, KC"); E6 test. (fix 4, L3; OH-3), not as a substring of the whole listed name. With a test on the E6 case ("Brar" against "Brarson, Mr. Different").

- [x] **Owner runs:** `on the phone, open the live buildings test page, press "Whole city", and compare "None below z10", "Largest, outlines" and "Largest, boxes", flat and tilted` — DONE 2026-12-11: the owner chose boxes ("at the highest zoom levels, its impossible to tell the difference. so it would be just best performance"). Folded into `buildings.pmtiles` from z8; the trial files and buttons removed. The owner's follow-on idea, block masses for the suburbs, is T-25. (opened 2026-12-11)

- [x] **T-21. A route for the first mid-term change through the cross-check** — DONE 2026-12-10: `data/midterm_changes.csv`, DECISIONS 2026-12-10 (fix 2, L3). Today a new mayor or a filled EPSB Ward F stops the build, and the only way through is a `data/name_variants.csv` entry that would publish a false `agrees: true` against the 2025 results. SPEC §4 says that seat's cross-check falls back to none: add an owner-approved list (seat, date, publisher's page) that does that, and a test that bars such a seat from a variant against the results. Due before Ward F is filled. Changes a data rule: propose the plan first.

- [x] **T-13. Flag addresses where sources disagree, whatever their distance from a line** (audit 2026-11-13, L0). A short hand-kept list with a `source_url` per entry; the card says the two maps differ there and links both lookups. A data-contract change: propose the plan first. **Closed 2026-12-05:** `data/source_disagreements.csv` → `site/public/data/disagreements.json`; the card shows both trustees (DECISIONS 2026-12-05).

- [x] **T-18. A trigger for a past `recheck_dates` entry: yes or no** — DONE 2026-12-04: owner chose option 2; refresh.yml's `recheck` job opens one issue per passed date (`scripts/recheck_due.py`), DA-7 VERIFIED for detection · (audit 2026-11-13, L4; `docs/ASSUMPTIONS.md` DA-7). Nothing compares those dates with today, and 2026-11-02 passed unnoticed. Options: a test that fails, or a refresh step that opens an issue. A CI change, so it waits for the owner.

- [x] **T-16. Parcels that lie across a district line** (audit 2026-11-13, L2). Find a City parcel-polygon source and count the parcels each layer's lines cross. Done when the count and the addresses are in `data/DATA.md`, and `docs/ASSUMPTIONS.md` DA-6 has a new status.

- [x] **T-19. Confirm the first refresh that lands through a PR worked end to end.** On the first `Weekly refresh` run after the 2026-11-30 change: its `bot/refresh-*` PR got a `test` run, the run merged it, and the merge started `pages.yml` (GitHub's docs don't say whose identity a merge counts as). If `pages.yml` did not start, the site is not redeployed: start it by hand and fix the trigger. Done when the run, PR and Pages run numbers are in the DECISIONS row of 2026-11-30's evidence or `docs/SPEC_data_schema.md` §8. — DONE 2026-11-30: run 46530610547 → PR #106 → merge c86fd72 → Pages 46532021046 success; recorded in `docs/SPEC_data_schema.md` §8.


- [x] **Owner runs:** `git branch -D template-a104a5f` — local branch with one commit (0907fb2) whose patch isn't on master; it's an old draft of the template pull that landed as #91 · confirm: `git branch --list template-a104a5f` prints nothing · low · since 2026-11-25. **Closed 2026-12-05:** deleted in session at the owner's request; the confirm prints nothing.
- [x] **Owner runs:** `GitHub → Settings → Developer settings → fine-grained token behind HEARTBEAT_TOKEN → add Pull requests: Read and write on edmonton-civic-map` — the refresh now opens and merges its own PR (DECISIONS 2026-11-30) · confirm: the next `Weekly refresh` run gets past the stage "open the PR" · before the next Monday refresh · since 2026-11-30

- [x] **T-14. About page after the audit:** update the "Provincial boundaries may change" paragraph and the passed 2026-11-02 entry in `recheck_dates`; add a known limit saying the school wards are the City's drawing of the boards' bylaws. — DONE 2026-11-30: provincial paragraph now says the committee reported and what the Assembly did is unconfirmed (T-5); the 2026-11-02 date is replaced by C469B's 2026-12-31 ward report date; known limit "School ward lines" added.

- [x] **Measure weekly address churn, around 2026-11-27** (after 4–6 refresh runs): read the "N added, M removed" counts in the `Weekly refresh` commit messages and check the 1% stop line (`data/diff_rules.json` `parcel_rows_max_change`) against real weeks. Unmeasured so far: the address dataset keeps no history. — MEASURED 2026-11-29: largest step +0.090% (3 days), 38 days +0.24%; the 1% line stays (`data/DATA.md` Addresses, "Churn").


- [x] **Run the first audit: address → district assignment** (owner asked 2026-11-13; a Fable session). Use the `project-audit` skill with the brief `docs/AUDIT_district_assignment.md`, the top of the ranked list in `docs/AUDIT_LEDGER.md`. Done when `docs/FINDINGS_district_assignment.md` exists with a "What this run got wrong" section, the ledger has its row, `docs/ASSUMPTIONS.md` has its first rows, and follow-ups are TODO items. **Closed 2026-11-13:** run; no level UNSOUND, four CONDITIONAL (`docs/FINDINGS_district_assignment.md`; ledger row 2026-11-13).


- [x] **The refresh can't fetch the MP list: ourcommons.ca answers 403 to the GitHub runner (issue #76).** Both dispatches on 2026-10-21 (runs 39643689274, 39644394951) failed in "Download every source" on `ca_mps`; the same URL returned 200 from this server the same hour, and runs on 10-16 and 10-19 got it. Read the Monday 2026-10-26 10:00 UTC run first. If it still fails, propose a fix to the owner (fetch that source elsewhere, or keep last week's copy and flag it; the second changes fail-closed `src/download.py`, so plan first). **Fix built 2026-11-03** (owner chose retry then keep the published rows): see `data/DATA.md` §MPs. Done when a refresh run gets past the download and #76 is closed. That run also owes the first proof that the `HEARTBEAT_TOKEN` push gets past branch protection and starts `pages.yml` once; report the run ID to the `template` session. **Closed 2026-11-08:** run 42525589251 passed, the push landed as 8476956 and started `pages.yml` once (42526187824); #76 closed, `template` told.

- [x] **Survey what Tier 2 can say by automation.** For each issue in brief §3 (potholes, snow clearing, zoning and infill, transit, policing, schools, water and stormwater, property tax and assessment), find whether a primary source states the responsible body and the way to engage in a form a script can fetch and diff: the City's 311 service catalogue and `q7ua-agfg`, City and EPCOR service pages, the governing bylaw or Act. Done when each issue is placed on a rung of the ladder in `docs/SPEC_civic_map.md` with its source, and reported to the owner before any entry is written. DONE 2026-10-17: `data/DATA.md` "Tier 2 sources". Rung 1: potholes, snow clearing, zoning and infill, transit, property tax and assessment. Rung 2: policing, schools, water and stormwater. Reported to the owner.


- [x] **A ward population newer than the 2021 Census**, from a primary source. Done when found, or when recorded as not existing. **Closed 2026-10-17:** none on the City portal; the Returning Officer's Q4 2026 report (item above) is the likely first source (`data/DATA.md` "Population and growth").

- [x] **Join the 278 census neighbourhoods to the 407 neighbourhood polygons** (`eg3i-f4bj` to `65fr-66s6`). Done when `data/DATA.md` says which of the other 129 are industrial or unpopulated and which, if any, are missing a census row. **Closed 2026-10-17:** `data/DATA.md` "Ward population": census rows sit on the census-day map `5bk4-5txu`; 4 populated neighbourhoods were renumbered since (Oliver → Wîhkwêntôwin and three more) and join by geometry; the other 129 are 53 industrial, 40 river valley/Henday/area, 36 unbuilt-in-2021 or institutional. None missing.

- [x] **Shareable view link** without the address unless the reader chooses  **Closed 2026-10-17:** `site/src/share.js`, a "Copy link" control on the results (`docs/SPEC_lenses.md` §5).


- [x] **Neighbourhood search** (`docs/SPEC_lenses.md` §3): type a neighbourhood, see its districts; a divided one shows each and asks for an address. Needs the 407 names from `65fr-66s6` published, which is a new published file: propose first. **Closed 2026-10-17:** `site/public/data/neighbourhoods.json` from `src/build_neighbourhoods.py`, in the refresh and the diff check; matched in the address box (`docs/SPEC_data_schema.md` §10).

- [x] DONE 2026-10-16: resolved by switching to the Government of Alberta's copy of the same divisions, under OGL – Alberta (`data/DATA.md`, "Provincial ridings"); no permission request needed. **Licence for the Elections Alberta boundary shapefile.** None is stated on the download page (`data/DATA.md`, "Provincial ridings"). Done when a written licence or permission is recorded there; until then the provincial layer cannot ship.

- [x] DONE 2026-10-16 (City part): "Contains information licensed under the Open Government Licence – City of Edmonton.", read from the licence via `data.edmonton.ca/stories/s/msh8-if28.json` (method from edmonton-tax-viz); on the About page and pinned by a test. Statistics Canada's wording waits until ward populations are published. **Exact attribution text for the Open Government Licence – Edmonton**, and Statistics Canada's for the ward populations. Done when `data/DATA.md` quotes both.

- [x] DONE 2026-10-16: what it is, how the data flows, running and rebuilding, where things are, licences. **Replace the template `README.md`** with one for this project.

- [x] DONE 2026-10-16: `site/about.html`, text approved by the owner in session; its numbers come from the published files; the council note cites MGA s.154 and s.182 and EPCOR's own Edmonton page. **About and methodology page** (brief §7): sources, verification dates, known limits, and the council note (council decides as a body; the mayor has one vote; much of what residents meet is delivered by administration, the province or EPCOR). Written content: draft for the owner's approval.

- [x] DONE 2026-10-16: `src/download.py` GETs each `landing_url` after the fetch; a non-200 fails that source. **Check every `landing_url` resolves** in `src/download.py` (§5 "stop" row; the diff check is offline and skips it). Belongs with the refresh workflow.

- [x] DONE 2026-10-16: `.github/workflows/refresh.yml`, Mondays 10:00 UTC; robots.txt checked once for all 13 sources (`data/DATA.md`). **Weekly refresh workflow on GitHub Actions** per `docs/SPEC_data_schema.md` §8: auto-publish when nothing changed, hold and file an issue otherwise. Changes CI, so propose the workflow before writing it.

- [x] DONE 2026-10-16: `src/diff_check.py` with severities in `data/diff_rules.json`; thresholds and recheck dates in `site/public/data/staleness.json` (DECISIONS row). **Diff check and staleness guard** per `docs/SPEC_data_schema.md` §5–§6, including the address-index rows in §9.4 (not built with the index; it compares against `site/public/data/addresses/manifest.txt`).

- [x] DONE 2026-10-16: the page reads `staleness.json` and warns per layer. **Boundary staleness in the page**: the cards warn after 45 days for office holders; boundaries (180 days, `layers.json` `last_verified`) have no warning yet.

- [x] DONE 2026-10-16: `site/index.html` is the lookup (address type-ahead, district list, map click, cards with source and date, near-edge and split notes, affiliation off by default); the tile test page moved to `buildings-test.html`; `pip.js` moved to `site/src/` so the build cross-checks the code the browser runs. **The first lookup page.**

- [x] DONE 2026-10-16: 7 sources in `src/download.py`, `src/build_officeholders.py` writes 71 seats, owner approved two name variants (`data/DATA.md`). **Downloaders for the office-holder sources** (`e9qt-cc3j`, `fv5x-8efu`, `eg3i-f4bj`, Assembly `contacts.csv`, House of Commons CSV, the two trustee pages), added to `src/download.py`, each checking its row count and writing `fetch.json`. The trustee scrapers must fail on a layout change, never return an empty roster. The six map and address sources are done (2026-10-15, `data/DATA.md` "In use").

- [x] **Vite build and what it changes in CI** — DONE 2026-10-15. Proposal approved in session; built as proposed: Vite with hashed file names, data in `site/public/data/`, `site/vendor/` replaced by npm, `scripts/check_dist.mjs` on every PR, Playwright check at deploy, Python tests before deploy (`docs/DECISIONS.md`).

- [x] **Build `src/build_address_index.py`** per `docs/SPEC_data_schema.md` §9: the street files and `manifest.txt` under `site/data/addresses/`, the §9.4 diff-check rows and the §9.5 tests. Needs the address downloader and the boundary build first (items below). Done when the index is committed and all four §9.5 tests pass. DONE 2026-10-15: `site/data/addresses/`, 2,800 street files; pip.js agrees with the build on all 298,453 parcel rows at full resolution and on all 288,534 records against the published boundaries.

- [x] **Boundary build**: reproject, clip provincial and federal layers to the city, simplify at the recorded tolerance, with a test that no parcel address changes district against full resolution. DONE 2026-10-15: `src/build_boundaries.py`, `site/data/boundaries/`, `site/data/layers.json`; every one of 298,453 parcel addresses keeps its district at 5 m on all five layers.

- [x] **Districts worked out per address at build time: proposal written, waiting on the owner.** `docs/SPEC_data_schema.md` §9 (2026-10-15) has the format, the 8 split addresses, the diff-check rows and the tests; §9.6 lists four points to settle. Done when the owner settles them and a DECISIONS row records it; building `src/build_address_index.py` is then its own item. DECIDED 2026-10-15: all four §9.6 points as recommended.

- [x] **Terrain, step 2: draw the terrain under the buildings and decide whether 30 m is enough.** Add `terrain.pmtiles` (2.69 MB, `prototype/README.md`) to the test page as hillshade and as 3D terrain, with buildings seated on it, and look at the river valley on the owner's phone. Then decide whether the 1 m federal lidar (`AB-Edmonton-1m`, 2.38 GB) resampled to about 5–10 m is worth its size. Done when the choice is recorded with the sizes and a phone frame rate.

- [x] **Terrain: read the Edmonton window of MRDEM-30, check it, and pack it as elevation PMTiles.** Sources are in `data/DATA.md`, "Terrain and elevation"; nothing has been read yet. Done when the ledger records CRS, vertical datum, the elevation range across the city and the depth of the river valley as the data shows it, and `prototype/README.md` has the PMTiles size (the report estimates 3–10 MB; encode at 0.1 m steps, since 1 m steps look blocky). Then decide whether the 1 m federal lidar (`AB-Edmonton-1m`, 2.38 GB) resampled to about 5–10 m is worth it.

- [x] **Buildings, step 2: draw the tile files in MapLibre on a real phone** (the owner's; this server has no GPU). With one stack chosen this is a feasibility check, not a comparison. Record first-load time and frame rate, flat and tilted, faint-solid against translucent buildings. Done when the numbers are in `prototype/README.md`.

- [x] **Check that GitHub Pages serves a `.pmtiles` file by range request, uncompressed, from a test deploy.** `edmonton-tax-viz` recorded Pages answering range requests on 2026-08-07, but not for this file type. Done when a test deploy reads one tile.

- [x] **Buildings, step 1: one trial tippecanoe build of the rooflines to PMTiles, and record the size.** Turn the 384,228 polygons of `jpxi-a9a5` into PMTiles at z12–z15, height as the only attribute, and record bytes per zoom (`pmtiles show`). Replaces the report's 10–30 MB estimate. Lives in `prototype/`. Done when `prototype/README.md` has the sizes.

- [x] **Tile files: committed under `site/data/` or built at deploy.** Decided 2026-10-13: committed, each with a text manifest beside it, while each file is under 100 MB (`docs/DECISIONS.md`).

- [x] **Map: pick the stack.** Chosen 2026-10-13: MapLibre GL JS 6 native layers, PMTiles, Vite with plain JavaScript, per-street address index (`docs/DECISIONS.md`; `docs/SPEC_lenses.md` §8). The report is filed at `/home/opc/research/edmonton-civic-map/stack_reply_2026-10-13.md`.
