"""Check that each seat's official page still names its published holder (T-20).

The office-holder sources can keep naming someone who has left (docs/ASSUMPTIONS.md
OH-1); this reads a second surface, the page the card links to. Run on the
rebuilt officeholders.json, before it is published:

    python -m src.check_contacts --officeholders DIR/officeholders.json --report DIR

A seat fails when its page does not answer 200, does not contain the holder's
surname as a whole word, or (for bodies whose pages belong to the person, not
the seat, and stay up after they leave) does not mark them as current. Any
failure exits 1, which holds the refresh. A 403 from a publisher already
allowed to refuse the download (keep_published_on_403) leaves that seat
unchecked instead, listed in the report. Vacant seats have no page; a filled
vacancy already stops the download on its count.
"""
import argparse
import html.parser
import json
import logging
import re
import sys
import time
from pathlib import Path

from src import download

log = logging.getLogger("check_contacts")

# Assembly and Commons pages are per member (mid=…, /Members/en/<id>) and stay
# up, still naming them, after they leave; only the page's own status says so.
# Measured 2026-12-11: former MLAs Getson and Loyola read "Former Member" and all
# 28 current pages "Current Member"; former MP Boissonnault reads "is no longer a
# Member of Parliament" and none of the 13 current pages does. "Historical
# Information" is in the Commons site menu on every page, so it can't be the test.
MUST_SAY = {"legislative_assembly_of_alberta": "Current Member"}
MUST_NOT_SAY = {"house_of_commons": "is no longer a Member of Parliament"}

# A page is small; the bulk-download timeout (300 s, three tries) on 69 pages
# could outlast the job, and a job cancelled by its timeout files no issue. Past
# the budget the remaining seats fail, which holds the run and files one.
PAGE_TIMEOUT_S = 30
BUDGET_S = 15 * 60


class _Text(html.parser.HTMLParser):
    SKIP = {"script", "style", "noscript", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        self._skip += tag in self.SKIP

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def page_text(body):
    p = _Text()
    p.feed(body.decode("utf-8", errors="replace"))
    return re.sub(r"\s+", " ", " ".join(p.parts)).strip()


def _words(s):
    return " " + " ".join(re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", s.replace("’", "'").casefold())) + " "


def surname(name):
    return name.split()[-1]


def page_problems(row, text):
    out = []
    if _words(surname(row["name"])) not in _words(text):
        out.append(f"page does not name {surname(row['name'])!r}")
    if row["body"] in MUST_SAY and MUST_SAY[row["body"]] not in text:
        out.append(f"page does not say {MUST_SAY[row['body']]!r}")
    if row["body"] in MUST_NOT_SAY and MUST_NOT_SAY[row["body"]] in text:
        out.append(f"page says {MUST_NOT_SAY[row['body']]!r}")
    return out


def check(rows, budget_s=BUDGET_S):
    failed, refused, checked = [], [], 0
    deadline = time.monotonic() + budget_s
    for row in rows:
        if row["vacant"]:
            continue
        if time.monotonic() > deadline:
            failed.append({"seat_id": row["seat_id"], "url": row.get("contact_url"), "problem": f"not checked: past the {budget_s} s budget"})
            continue
        url = row.get("contact_url")
        if not url:
            failed.append({"seat_id": row["seat_id"], "url": None, "problem": "no contact_url"})
            continue
        try:
            body, _ = download._get(url, timeout=PAGE_TIMEOUT_S)
        except download.BlockedError as e:
            if download.SOURCES.get(row["source_id"], {}).get("keep_published_on_403"):
                refused.append({"seat_id": row["seat_id"], "url": url, "problem": str(e)})
                continue
            failed.append({"seat_id": row["seat_id"], "url": url, "problem": str(e)})
            continue
        except download.DownloadError as e:
            failed.append({"seat_id": row["seat_id"], "url": url, "problem": str(e)})
            continue
        checked += 1
        for p in page_problems(row, page_text(body)):
            failed.append({"seat_id": row["seat_id"], "url": url, "problem": p})
    return {"result": "fail" if failed else "pass", "checked": checked, "failed": failed, "refused": refused}


def markdown(report):
    lines = [f"## Contact pages: {report['result']}", "",
             f"{report['checked']} pages checked against the rebuilt office holders."]
    for key, head in (("failed", "Failed (holds the refresh)"), ("refused", "Refused, so not checked this week")):
        if report[key]:
            lines += ["", f"### {head}", ""] + [f"- `{f['seat_id']}` {f['url'] or ''}: {f['problem']}" for f in report[key]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--officeholders", type=Path, required=True)
    ap.add_argument("--report", type=Path, help="write contacts.md and contacts.json here (default: contacts.md to stdout)")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    report = check(json.loads(args.officeholders.read_text(encoding="utf-8")))
    md = markdown(report)
    if args.report:
        args.report.mkdir(parents=True, exist_ok=True)
        (args.report / "contacts.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        (args.report / "contacts.md").write_text(md, encoding="utf-8")
    else:
        print(md)
    log.info("contact pages: %s (%d checked, %d failed, %d refused)",
             report["result"], report["checked"], len(report["failed"]), len(report["refused"]))
    return 0 if report["result"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
