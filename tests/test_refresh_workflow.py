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
    assert "GH_TOKEN: ${{ secrets.HEARTBEAT_TOKEN }}" in LAND, "a GITHUB_TOKEN PR starts no checks; its merge starts no deploy"
    assert "github.token" not in LAND
    for need in ("gh pr create", "gh pr checks", "gh pr merge", '!= "MERGED"', "git merge-base --is-ancestor"):
        assert need in LAND, f"landing step lost {need!r}"


def test_refresh_branch_is_per_run_so_a_leftover_pr_blocks_nothing():
    assert re.search(r'branch="bot/refresh-\$day-\$GITHUB_RUN_ID"', LAND)


def test_refresh_job_outlasts_the_check_wait():
    wait = int(re.search(r"deadline=\$\(\(SECONDS \+ (\d+)\)\)", LAND).group(1)) // 60
    timeout = int(re.search(r"timeout-minutes: (\d+)", REFRESH).group(1))
    assert timeout >= wait + 20, f"job timeout {timeout} min leaves under 20 min for the refresh before a {wait} min wait"


def test_failure_issue_names_the_stage_that_stopped():
    issue = _step("File the held change or failure")
    assert 'cat "$STAGE_FILE"' in issue and 'stage "' in LAND
