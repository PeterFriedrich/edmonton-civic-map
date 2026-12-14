"""Guards on how the weekly refresh lands on master (DECISIONS row 2026-11-30).

master requires the `test` check and enforces it on admins (since 2026-11-29),
so a direct push from refresh.yml fails with GH006. The refresh lands through a
PR it opens, waits on and merges itself. These read the workflow text: the
regressions they catch are a reintroduced direct push, a waited-for check that
no longer matches the job tests.yml runs, a merge made with GITHUB_TOKEN, and a
failure issue that no longer names the stage.
"""
import re
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"
REFRESH = (WORKFLOWS / "refresh.yml").read_text(encoding="utf-8")


def _step(name):
    """The text of one step, from its `- name:` line to the next step's."""
    m = re.search(rf"^      - name: {re.escape(name)}\n(.*?)(?=^      - name: |\Z)", REFRESH, re.M | re.S)
    assert m, f"refresh.yml has no step named {name!r}"
    return m.group(1)


LAND = _step("Land the refresh on master through a PR")


def test_refresh_never_pushes_to_master_directly():
    assert not re.search(r"git push[^\n]*\bmaster\b", REFRESH), "a direct push to master fails under enforce_admins"
    assert "Commit and push" not in REFRESH


def test_refresh_waits_for_the_check_tests_yml_runs():
    """The wait names a check by string; it must be the merge-gate job's id."""
    tests = (WORKFLOWS / "tests.yml").read_text(encoding="utf-8")
    jobs = re.findall(r"^  ([A-Za-z0-9_-]+):\n", tests.split("\njobs:\n", 1)[1], re.M)
    waited = re.search(r'select\(\.name == "([^"]+)"\)', LAND).group(1)
    assert waited in jobs, f"refresh waits for {waited!r}; tests.yml jobs are {jobs}"


def test_refresh_lands_with_the_pat_and_confirms_the_merge():
    """Writes run as the PAT: a GITHUB_TOKEN PR starts no checks, and its merge
    starts no deploy. Reads run as GITHUB_TOKEN, whose read scopes are granted
    in the workflow; the PAT may lack Checks."""
    assert "GH_TOKEN: ${{ secrets.HEARTBEAT_TOKEN }}" in LAND
    assert "READ_TOKEN: ${{ github.token }}" in LAND
    for write in ("gh pr create", "gh pr merge", "gh pr close"):
        line = next(l for l in LAND.splitlines() if write in l)
        assert "READ_TOKEN" not in line, f"{write} must run as the PAT"
    for read in ("gh pr checks", "gh pr view", "gh pr list"):
        line = next(l for l in LAND.splitlines() if read in l)
        assert 'GH_TOKEN="$READ_TOKEN"' in line, f"{read} should read with GITHUB_TOKEN"
    perms = REFRESH.split("\npermissions:\n", 1)[1].split("\n\n", 1)[0]
    for scope in ("pull-requests: read", "checks: read", "statuses: read"):
        assert scope in perms, f"GITHUB_TOKEN lacks {scope}"
    for need in ('!= "MERGED"', "git merge-base --is-ancestor"):
        assert need in LAND, f"landing step lost {need!r}"


def test_an_unreadable_check_fails_now_not_after_the_wait():
    """Only "no checks reported" may mean wait; any other gh error stops the run."""
    assert "2>/dev/null" not in LAND
    assert re.search(r'grep -q "no checks reported".*\n\s*echo "::error::cannot read the checks', LAND)


def test_refresh_branch_is_per_run_so_a_leftover_pr_blocks_nothing():
    assert re.search(r'branch="bot/refresh-\$day-\$GITHUB_RUN_ID"', LAND)


def test_refresh_job_outlasts_the_check_wait():
    wait = int(re.search(r"deadline=\$\(\(SECONDS \+ (\d+)\)\)", LAND).group(1)) // 60
    timeout = int(re.search(r"timeout-minutes: (\d+)", REFRESH).group(1))
    assert timeout >= wait + 20, f"job timeout {timeout} min leaves under 20 min for the refresh before a {wait} min wait"


def test_failure_issue_names_the_stage_that_stopped():
    issue = _step("File the held change or failure")
    assert 'cat "$STAGE_FILE"' in issue and 'stage "' in LAND


def test_the_recheck_job_runs_apart_from_the_refresh():
    """It must not wait on the refresh (a held refresh would hide the date) nor
    block it, and it must run the script the tests cover."""
    job = REFRESH.split("\n  recheck:\n", 1)[1]
    assert "needs:" not in job
    assert "python3 scripts/recheck_due.py --out" in job
    assert "--state open" in job and "gh issue create --label recheck" in job


def test_a_refused_mp_download_is_reported_without_failing_the_run():
    """DECISIONS 2026-12-05: the 2026-11-03 fallback keeps a blocked run green, so
    this step must run after any outcome, never fail the run, and close the issue
    only when the download step itself succeeded."""
    step = _step("Report a refused MP download").split("\n  recheck:\n", 1)[0]
    assert "if: always()" in step and "continue-on-error: true" in step
    assert "data/raw/ca_mps.blocked" in step
    assert "DOWNLOAD_OUTCOME: ${{ steps.download.outcome }}" in step
    assert re.search(r'"\$DOWNLOAD_OUTCOME" = success \]; then\n\s+gh issue close', step)
    assert "id: download\n        run: python -m src.download" in REFRESH


def test_the_contact_check_runs_on_the_rebuild_before_anything_is_published():
    """T-20: it must read the scratch rebuild, sit before the copy into
    site/public/data, and fail the step (no continue-on-error) so it holds the run."""
    step = _step("Check each contact page names its holder")
    assert 'python -m src.check_contacts --officeholders "$SCRATCH/officeholders.json" --report "$REPORT"' in step
    assert "continue-on-error" not in step and "if:" not in step
    assert REFRESH.index("Check each contact page names its holder") < REFRESH.index("- name: Put the rebuild in place")
    assert 'head -c 20000 "$REPORT/contacts.md"' in _step("File the held change or failure")


def test_unchecked_mp_pages_are_reported_without_failing_the_run():
    step = _step("Report unchecked MP contact pages").split("\n  recheck:\n", 1)[0]
    assert "if: always()" in step and "continue-on-error: true" in step
    assert '"$REPORT/contacts.json"' in step and '["refused"]' in step
    assert "gh issue close" in step and "gh issue comment" not in step
