"""Explain a pull request's failing tests using the history from the default branch."""
import hashlib
import json
import re
import urllib.request
from collections import defaultdict

from flaplog.analysis import FLAKY, TOGETHER, analyse, normalise
from flaplog.backfill import safe

MAX_ROWS = 50  # GitHub refuses comments over 65,536 characters


HIDDEN = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")  # terminal codes, and marks that turn text around


def code(name):
    """A test name as code in a Markdown table cell. Names can hold | and ` (parametrised tests)."""
<<<<<<< ours
    name = cell(name)
=======
    name = cell(name) or "(no name)"  # `` alone would open a code span that ends inside the next name
>>>>>>> theirs
    name = name if len(name) <= 200 else name[:199] + "…"
    if "`" not in name:
        return f"`{name}`"
    fence = "`" * (max(map(len, re.findall("`+", name))) + 1)  # a shorter one would end inside the name
    return f"{fence} {name} {fence}"


def cell(text):
    """Text for a Markdown table cell: labels can hold | too."""
    return HIDDEN.sub("", " ".join(text.split())).replace("|", "\\|")


def marker(env):
    """How a job finds its own comment again: every environment has one, or a green job would hide a red one."""
    if not env:
        return "<!-- flaplog -->"
    name = re.sub("-+", "-", safe(env))  # -- would end the comment
    return f"<!-- flaplog {name if name == env else name + '.' + hashlib.sha256(env.encode()).hexdigest()[:8]} -->"


def failed_tests(current):
    """(test, env) that ended this run as failures; passing on a retry is not a failure."""
    ended = {}
    for rec in current:
        outcome = normalise(rec)
        key, attempt = (rec["test"], rec.get("env", ""), rec.get("sample")), rec.get("attempt", 0)
        if outcome is None:
            continue
        before = ended.get(key, (-1, ""))
        if attempt > before[0] or (attempt == before[0] and outcome == "fail"):
            ended[key] = (attempt, outcome)
    return sorted({(test, env) for (test, env, _), (_, outcome) in ended.items() if outcome == "fail"})


def explain_failures(history, current, rates=None):
    """Markdown telling reviewers which of this run's failures are known flaky tests.

    rates: the result of compare(). If pass rates dropped, a known flaky failure may still come from the PR;
    a repeated test that did not drop must not be called a new failure.
    """
    envs = sorted({rec.get("env", "") for rec in current})
    # a test that flakes on Linux may be solid on Windows
    known = {(r.test, env): r for env in envs for r in analyse([rec for rec in history if rec.get("env", "") == env])}
    failed = failed_tests(current)
    crowds = defaultdict(set)  # (env, run) -> the tests that flaked in it
    for r in known.values():
        for key in r.flaked_in:
            crowds[key].add((r.test, key[0]))

    def outage(r):
        """Did this test only ever flake together with many others, most of which pass now?"""
        return all(len(tests) >= TOGETHER and 2 * len(tests & set(failed)) < len(tests) for tests in map(crowds.get, r.flaked_in))

    label = ", ".join(filter(None, envs))
    lines = [marker(label), f"### flaplog: {cell(label)}" if label else "### flaplog", ""]
    if not failed:
        ran = any(map(normalise, current))
        return "\n".join(lines + ["All tests passed in this run." if ran else "No test ran in this run."]) + "\n"

    flaky, new, proven = [], [], True
    dropped = bool(rates and rates.any_drop)
    # repeated tests that compare() does not call worse: (test, env) -> (failures, tries)
    steady = {(c.test, c.env): c.now for c in rates.changes if c.now[1] > 1 and not c.dropped} if rates else {}
    for test, env in failed:
        r, name = known.get((test, env)), code(test) + (f" [{cell(env)}]" if len(envs) > 1 else "")
        if r and r.verdict in FLAKY and outage(r):
            new.append(f"| {name} | **new failure** | failed before only in an outage, together with many tests that pass now |")
        elif r and r.verdict in FLAKY:
            lo, hi = r.interval
            proven = proven and r.verdict == "proven_flaky"
            rate = f"at least {r.flake_rate:.0%} of runs" if r.unclear_failures else f"{r.flake_rate:.0%} of runs (95% CI {lo:.0%}–{hi:.0%})"
            flaky.append(f"| {name} | known flaky ({'proven' if r.verdict == 'proven_flaky' else 'suspected'}) "
                         f"| fails by chance in {rate} |")
        elif r and r.verdict == "failing":
            new.append(f"| {name} | already failing before this PR | {cell(r.evidence[0])} |")
        elif r and r.verdict in ("recovered", "gone"):
            new.append(f"| {name} | **new failure** | {cell(r.evidence[0])} |")
        elif (test, env) in steady:
            f, n = steady[test, env]
            new.append(f"| {name} | no clear drop | failed {f} of {n} tries; see pass rates |")
        elif r:
            new.append(f"| {name} | **new failure** | {'passed in all' if not r.failures else 'passing again after failing in some of'} "
                       f"{r.runs} recorded runs |")
        else:
            new.append(f"| {name} | **new failure** | no history (new test?) |")

    lines.append(f"{len(failed)} test(s) failed in this run: {len(flaky)} known flaky, {len(failed) - len(flaky)} not known to be flaky.")
    if flaky and not new and not dropped:
        lines.append("Every failure is a known flaky test, so this pull request is probably not the cause. "
                     "Re-run the failed job, or ask a maintainer to." if proven else
                     "Every failure is a test that seems to be flaky, so this pull request may not be the cause. "
                     "To find out, re-run the failed job, or ask a maintainer to.")
    elif any("**new failure**" in row for row in new):
        lines.append("Check the rows marked **new failure** first: flaplog has no sign that they happen by chance.")
    rows = new + flaky
    lines += ["", "| Test | Status | History |", "|---|---|---|"] + rows[:MAX_ROWS]
    if len(rows) > MAX_ROWS:
        lines += ["", f"… and {len(rows) - MAX_ROWS} more."]
    lines += ["", "<sub>[flaplog](https://github.com/tarisoy/flaplog) compares failing tests with their results in earlier CI runs.</sub>"]
    return "\n".join(lines) + "\n"


def _request(method, url, token, body=None):
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {token}",
                                          "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or b"null")


def _ours(comment, mark):
    """Whether flaplog wrote this comment. Everybody can put the marker into one, but not as a bot or a collaborator."""
    trusted = (comment.get("user") or {}).get("type") == "Bot" or comment.get("author_association") in ("OWNER", "MEMBER", "COLLABORATOR")
    return trusted and (comment.get("body") or "").startswith(mark)


def upsert_comment(api, repo, number, token, body, create=True):
    """Update the flaplog comment on a PR that starts with the same marker; if there is none, create it unless create is False."""
    base = f"{api}/repos/{repo}/issues/{number}/comments"
    page = 1
    while True:
        comments = _request("GET", f"{base}?per_page=100&page={page}", token)
        for c in comments:
            if _ours(c, body.split("\n")[0]):
                return _request("PATCH", f"{api}/repos/{repo}/issues/comments/{c['id']}", token, {"body": body})
        if len(comments) < 100:
            return _request("POST", base, token, {"body": body}) if create else None
        page += 1
