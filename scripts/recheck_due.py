"""List the `recheck_dates` entries in staleness.json whose date has passed (TODO T-18).

Each entry names a date when a source is expected to change. Nothing else
compares those dates with today: 2026-11-02 passed unnoticed and left a stale
paragraph on the About page (docs/ASSUMPTIONS.md DA-7). refresh.yml's `recheck`
job runs this weekly and opens one issue per passed date.

With --out DIR, writes one issue body per passed date to DIR/<date>.md. Prints
the passed dates, one per line. Standard library only, so the job needs no
install step.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

STALENESS = Path(__file__).resolve().parents[1] / "site" / "public" / "data" / "staleness.json"


def due(entries, today):
    """Entries whose date is before today, grouped by date in date order."""
    out = {}
    for e in entries:
        if dt.date.fromisoformat(e["date"]) < today:
            out.setdefault(e["date"], []).append(e)
    return dict(sorted(out.items()))


def body(date, entries):
    lines = [f"The recheck date {date} in `site/public/data/staleness.json` has passed:", ""]
    lines += [f"- {e['what']} ({e['source_url']})" for e in entries]
    lines += [
        "",
        "Check the source and record what changed in `data/DATA.md`. Then, in the same PR, "
        "replace or remove the entry in `staleness.json` (the About page lists these dates) "
        "and close this issue. While the entry stays past, each Monday's refresh opens a new "
        "issue if none is open.",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.datetime.now(dt.timezone.utc).date())
    ap.add_argument("--file", type=Path, default=STALENESS)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    passed = due(json.loads(a.file.read_text(encoding="utf-8"))["recheck_dates"], a.today)
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
        for date, entries in passed.items():
            (a.out / f"{date}.md").write_text(body(date, entries), encoding="utf-8")
    for date in passed:
        print(date)


if __name__ == "__main__":
    main()
