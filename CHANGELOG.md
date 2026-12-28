# Changelog

All notable changes are listed here. The project follows [Semantic Versioning](https://semver.org/).

## Unreleased

Found by six reviews of the whole project: accuracy, texts, code, safety, real use, value.

Security:

- Fixed: the action looked for Python modules and for git settings in the working directory. If the reports came from the artifact of a stranger's pull request and were unpacked there, a `json.py` or a `.git/config` among them could use the token. A job that tests and reports in one go was not affected.
- Fixed: in events such as `workflow_run` and `issue_comment`, the results of a pull request were recorded for the newest commit of the default branch, where they could look like proof of a flaky test. Only `push`, `schedule` and `workflow_dispatch` are recorded now.
- Added: the README says what the permissions allow, SECURITY.md what counts as a security problem.

Wrong answers:

- Fixed: after one outage, a pull request that broke one of its tests was told that it is probably not the cause.
- Fixed: a flaky test that broke for good stayed "flaky (proven)". It is "failing" once it has failed too often in a row for bad luck.
- Fixed: flake rates came out too low when failed jobs were re-run only once, with an interval that was wrong. They say "at least" now, and that number is the cautious end of the estimate.
- Fixed: "failed in x of y recorded runs" counted every job of a matrix as a run.
- Fixed: tests of an environment that was taken out of the matrix stayed on the list, and kept `fail-on-flaky` red.
- Fixed: `scan` listed a workflow with `run-name:` once for every run.
- Fixed: repeated tests that had not dropped were called "new failure" in the pull request comment.
- Fixed: `fail-on-drop` passed when a report was cut off, and when it was set to `yes` instead of `true`. Inputs that are neither true nor false stop the step.

Smaller things:

- The comment that cannot be posted on a pull request from a fork goes to the job summary, and it says what to do next.
- `scan` keeps what it has read when the rate limit is reached. Errors of the API are shown in GitHub's own words.
- Fixed: links that go in circles (pnpm workspaces) could make `**` search without end; one odd artifact stopped `backfill`; one odd line on the data branch turned every build red; a test without a name broke the formatting of the next one.
- A release runs the tests before it is published; Python 3.14 is tested.

## 0.3.0

Fixes for input as real CI systems write it, and for wrong or missing results.

If you read the JSON of `analyze`: `ci95` can be null now, `unclear_failures` is new, and so is the verdict `gone`.

- Fixed: on Windows, one test name with a letter outside the system's code page (`test_greets[✓ 你好]`) failed the action's step, and "–" was unreadable in the job summary. Redirected output is UTF-8 now.
- Fixed: terminal colours in an error message made the whole report unreadable, so the failures in it were lost. The JUnit reporter of Node.js writes such files.
- Fixed: a report in an encoding that Python does not know stopped `ingest`, and with it the reading of all other reports.
- Fixed: `backfill --env` kept only the first of several matching artifacts of a run, and one unreadable report made it drop the whole artifact.
- Fixed: a pull request comment with `compare` could be longer than GitHub accepts.
- Fixed: jobs whose labels are written in Chinese, Russian, Arabic, ... could overwrite each other's results on the data branch, because both labels became "______".
- Fixed: tests with two parameters (`test_grid[1-3]`, `[2-3]`, `[3-3]`) were taken for three tries of one test, so a bug in one of them was "proven flaky"; an id like `test_sum[1-1000000000]` used up all memory. Repetitions are recognised only if the whole report comes from `pytest --count N`.
- Fixed: with several jobs, a green job replaced the pull request comment of a red one. Every `env` has its own comment now.
- Fixed: the pull request comment excused a failure on Windows because the test is flaky on Linux.
- Fixed: jobs with the same label overwrote each other's results, or failed with "nothing to commit"; a dozen jobs that finished together failed because of their own race. A race can no longer make a build red.
- Fixed: a failure that was repeated on the same commit still counted as "flaky (suspected)".
- Fixed: `fail-on-drop` passed when no test ran.
- Fixed: without re-runs, flake rates were too low and their interval was wrong. They are lower bounds now ("at least 20%"; in JSON, `ci95` is null and `unclear_failures` says how many failures are open).
- Fixed: the interval for all tests together in `compare` was too narrow for few answers per test.
- Fixed: a flaky test that was deleted kept `fail-on-flaky` red. New verdict: no longer run (`gone`).
- Fixed: test names with backticks and labels with `|` could break out of the report; a comment by an outsider could be taken for flaplog's own.
- Fixed: labels that start with `-` or `.` or are very long, a branch whose name ends like the data branch, overlapping patterns, and several inputs that ended in a traceback.
- Fixed: missing folders and files that are not a history give a message with file and line instead of a traceback.

## 0.2.0

- Added: `flaplog scan owner/repo` finds unreliable CI jobs of any GitHub repository from its re-runs, without setting anything up.
- Added: `flaplog compare` and the action inputs `compare` and `fail-on-drop`: did pass rates drop compared with earlier runs? For tests that are not expected to pass every time, such as calls to a language model.
- Added: repetitions by pytest-repeat (`test_x[3-10]`) are recorded as results of one test instead of as ten tests.

## 0.1.0

First release on PyPI.

- Fixed: two tests with the same name in one run were reported as "proven flaky".
- Fixed: a test stayed flaky for ever after it was fixed (and kept `fail-on-flaky` red). New verdict: no longer flaky.
- Fixed: a commit that broke many tests made all of them "suspected flaky"; an outage made the red-build estimate jump to ~100%. The report now counts the runs in which flaky tests failed and names runs where many failed together.
- Fixed: `backfill` ignored the artifacts of re-run jobs (the best evidence) and mixed in pull request runs.
- Fixed: failing tests on feature branches were recorded; the action now records the default branch only.
- Fixed: PR comments broke on test names with `|` or backticks and failed above 65,536 characters; a network error looked like an empty history; an unreadable XML file stopped the action.
- Added: retries reported by Maven Surefire / Gradle count as proof; the action works on macOS and Windows runners and no longer runs pip; no PR comment while everything passes.
- Renamed from `flakestat` to `flaplog` (package, command, action, `FLAPLOG_TOKEN`, data branch `flaplog-data`), because `flakestat` is taken on PyPI by an unrelated project. Workflows using `tarisoy/flakestat@main` should switch to `tarisoy/flaplog@v0.1.0`.
- Added: verdicts proven / suspected flaky, failing and passing, with environments kept apart; flake rates with 95% Wilson intervals.
- Added: the commands `ingest`, `analyze`, `prune`, `backfill` and `pr-comment`.
- Added: the GitHub Action: history on a data branch, job summary, pull request comment, pruning.
