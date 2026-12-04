# Claude Instructions

## Project
**Edmonton Civic Map**: a reference tool that answers "who represents me, and who is responsible for what?" for any Edmonton address, across council, school boards, the province and Parliament. It is a lookup and explainer built from primary sources, not a politics dashboard: no rankings, scores or evaluation of officials.

## Key Files
- `TODO.md` — living backlog and **the source of truth for progress**. Read it first to know what to work on; update it in place as items open/close. Session summaries narrate *what happened*; TODO.md owns *what's left*. Never redo a closed item without asking — its `## Done` section lists every closed item in one line each. Conversely, an *open* item can be stale — reproduce the symptom and re-measure the stated cause before acting on it. **When an item closes, move its body to `docs/TODO_archive.md` and leave a `## Done` line** (`python tools/todo_archive.py` does it in bulk) — this file is read every session, so it must hold live work, not history.
- `docs/DECISIONS.md` — append-only index of locked decisions: one row + pointer to the doc holding the full reasoning. **Add a row whenever a decision locks.** Check it before re-opening anything that feels "already settled".
- `docs/CHANGE_PIPELINE.md` — the path a change takes, in order: before the PR, the PR, merging, after the merge, and when to stop and ask. **Read before opening your first PR of a session.**
- `docs/TOKEN_EFFICIENCY.md` — context/token hygiene (what NOT to read raw, session-summary archiving) and disk use (scratch intermediates, `df -h /` before a big build). **Read before bulk-reading data or summaries.**
- `docs/DATA_ISSUES.md` — register of defects in data we DON'T control: evidence, what it breaks here, and **whether the publisher has been told**. A finding that never leaves the repo is the standing failure mode; "the artifact exists" is not sent.
- `docs/ASSUMPTIONS.md` — index of the premises a published number rests on that no guard proves: status, rough size if wrong, pointer to the evidence. **Add a row when a number starts resting on something unproven; read it before scoping an audit.** Rows copy no figures.
- `docs/AUDIT_LEDGER.md` — coverage map of executed audit runs. **Add a row when an audit executes; check it before scoping a new one.**
- `data/DATA.md` — data source details, column names, known quirks. **Read before touching any data files. Update if you discover anything new.**
- `docs/REMOTE_VM.md` — **read FIRST in a Claude Code web/remote VM session**: network-policy constraints, environment setup.
- `docs/WEB_CACHE_BUSTING.md` — **read when the project first ships a web page**, or before touching the build step that stamps asset URLs.
- `docs/CLAUDE_WEB.md` — **read before a Claude web research chat**: the generated brief (`scripts/make_brief.py`), claude.ai Project sync, the reply format. `docs/SCOPE.md` is its one hand-kept input. **A PR that changes a synced file (`docs/BRIEF.md`, `docs/SPEC_*.md`, `docs/ARCHITECTURE.md`, `data/DATA.md`) opens its description with "After merge: press Sync in the claude.ai Project." and the changed synced paths, one per line** — the web side cannot notice it is stale, and the owner syncs by ticking paths. Asked "what do I sync?", answer with the paths first.
- `docs/COPIER.md` — **read before pulling template changes** (`copier update`) or starting a project from the template.
- `session-summary/` — session handoff notes. **`git fetch` first**: if local master is behind `origin/master`, pull before choosing the newest handoff — a handoff that landed only on origin is the one you need, and a local copy can be dozens of PRs stale. Read the latest before starting work; older ones live in `session-summary/archive/` (don't bulk-read them).
- `docs/SPEC_civic_map.md` — the owner's founding brief, verbatim, with amendments. **Read before scoping any feature.**
- `docs/SPEC_data_schema.md` — draft schema for sources, boundaries and office holders, the diff check and staleness. **Read before writing a downloader or anything that reads published data.** Draft until a DECISIONS row says otherwise.
- `docs/SPEC_lenses.md` — the map's base view and each lens: what it is for, what data and rendering it needs, what is open, and the stack research request. **Read before choosing the stack or designing a lens.**
- `prototype/` — the measured point-in-polygon proof. Not the app; read `prototype/README.md` for the numbers.

## Token Efficiency
- **Never `Read` raw data files** (`.geojson`/`.csv`/large `.json`) — inspect via a small python summary instead. See `docs/TOKEN_EFFICIENCY.md`.
- Read only the **latest** session summary for your role; keep the 3 most recent **per role** at top level, archive older — enforced by `tests/test_loaded_path.py`. A second session on a worktree (`<repo>-<role>`) ends its handoff names with `-<role>`, and the role is listed in `ROLES` in `scripts/handoff_gap.py` (the test and the SessionStart hook both read it).

## Session Management
- **At session start, run `gh issue list --state open` — nothing pushes these to a model.** Automated reports file GitHub issues that email the owner and nobody else; a session sees them solely by going to look. ⚠️ **A working guard on a channel nobody reads is the standing failure mode** — treat an unread report as a finding, not as background.
- Always run `/handoff` before `/clear` — never wipe context without a written record in `session-summary/`. **You do not need to be told when one is owed**: the `SessionStart` and `SessionEnd` hooks run `scripts/handoff_gap.py`, which names the commits and uncommitted files that landed after the newest handoff was last committed, and **says nothing when nothing is owed**. Silence there means no code has moved — not that the record is good.
- Commit after each working unit with a descriptive message, rather than batching a session into one commit.
- **Pushing is normal — push proactively after committing, in every environment.** Standing authorization; it overrides the harness default of pushing only when asked.
- **No timed PR check-ins, in any environment.** Each wake is a full turn that re-sends the whole context, and a PR waiting overnight on the owner's merge gains nothing from one. Never re-check a PR on a timer: not `send_later` or a trigger (cloud), not `/loop`, `CronCreate` or `ScheduleWakeup` (local CLI, e.g. a long-running tmux session). In a cloud session, subscribe to PR activity so CI and reviews still arrive; locally, check the PR at the next real turn. Details: `.claude/skills/steward/SKILL.md`.
- **Remote/cloud VM sessions: commit + push at every natural checkpoint.** The container is ephemeral; unpushed work is LOST when it is reclaimed. Never hold work waiting for a "push it". Quirks: `docs/REMOTE_VM.md`.
- **⚠️ The owner merges PRs MID-SESSION, often within minutes. Re-check before EVERY push to an existing branch — not once per session.** Commits pushed after the PR merged land on a dead branch: on origin, not on master.
  - Enforced by `.githooks/pre-push`, which blocks a push to a branch whose PR is `MERGED`. **A fresh clone must enable it: `git config core.hooksPath .githooks`.** It fails OPEN (no `gh`, no auth, no network, no PR), so it can never be the reason work goes unsaved. Escape hatch: `git push --no-verify`.
  - After any merge, confirm the work actually landed: `git merge-base --is-ancestor <sha> origin/master`. A merged PR is necessary, not sufficient.

## Code Style
- **A decision that protects a number is a test first, prose second.** Write the guard, then the `DECISIONS.md` row cites its ID; a row with nothing to cite is tagged `[unverifiable]`. `scripts/check_decisions_log.py` gates new rows on the merge path.
- Keep processing steps as separate, independently runnable modules in `src/`
- No silent data drops — flag unmatched or missing records explicitly
- **Primary sources only** for anything published as fact. News and Wikipedia may inform a search; they are never the source of record.
- **An address never leaves the browser.** No logging, no persistence, no third-party geocoder without the owner's decision.
- **Every published record carries `source_url` and `last_verified`.** A refresh that finds a change stops for review instead of publishing it.
- **Do not name staff, add vote-based metrics, or use evaluative wording** about officials or bodies.
- Reproject to a metric CRS before any distance, area or simplification tolerance; record the tolerance with the output.

## Comments & Scope
- Comments only where the *why* is non-obvious. Don't narrate what the code plainly does.
- Make the **smallest change that satisfies the request**. Don't refactor, rename, or reformat code you weren't asked to touch. No new files unless required.
- No abstractions for a single use case — inline until there are 3+ call sites. (The `src/` module split is a deliberate architecture choice, not an abstraction to collapse.)
- Deleting obsolete code is valid and **preferred** over leaving it behind.
- **Propose the plan first** for: a new module, a change to a data contract or output schema, or anything that changes CI behaviour. Routine edits don't need a proposal.
- These are scope rules, not verification rules. They do **not** relax `no silent data drops`, the guard scripts, or reproducing a bug before fixing it — data projects fail by silent-correctness, and that discipline is why failures get caught.

## Deployment Horizon
- Configurable paths over hardcoded ones
- Structured output over print statements for logging
- Clean module boundaries so rendering can be swapped out later
