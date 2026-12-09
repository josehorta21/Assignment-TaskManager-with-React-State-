# Defect register

D-01 and D-02 were observed on the original React application at commit `2fd99fe9c6d09f6c7e5fb36756bca241d5368754`. Each confirmation uses the same stimulus and expected behavior as the original failing test. The reports describe the browser conditions explicitly so another reviewer can reproduce them.

| ID   | Tracked issue                                                                                                 | Baseline                   | Confirmation evidence                                                        |
| ---- | ------------------------------------------------------------------------------------------------------------- | -------------------------- | ---------------------------------------------------------------------------- |
| D-01 | [#2 · Row identity](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/2)         | Development version        | BB-09, WB-06                                                                 |
| D-02 | [#3 · Keyboard composition](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/3) | Development version        | BB-10, WB-07, WB-09                                                          |
| D-03 | [#4 · Mobile layout](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/4)        | First QA snapshot          | [Reproduction, severity, priority and 18 confirmations](reflow.md)           |
| D-04 | [#5 · Text contrast](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/5)        | First QA snapshot          | [Reproduction, severity, priority and contrast measurements](contrast.md)    |
| D-05 | Windows test setup failure with reported Node 26.13.0                                                         | Windows hands-on run (Nha) | [December 7 passing run](evidence/nha-d05-workaround-test.txt) and [coverage](evidence/nha-d05-workaround-coverage.txt) |
| D-06 | [#8 · Concurrent Firefox submissions](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/8) | Expanded workspace at `4dc07fa` | [Passing WF-10 and PS-07 after the fix](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/48241114525) |

D-01 to D-04 passed the documented tests on the QA branch. D-05 records a test-environment failure reported by Nha on a runtime outside the README's Node 22/24 guidance. Nha confirmed the workaround on December 7 and attached the Windows test and coverage transcripts. [PR #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1) records integration of the QA work into the main branch.

## D-01 · Completing one task also completes its neighbor

| Field            | Report                                                                                                                                               |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Related evidence | [Static review](static-review.md), BB-09, WB-06                                                                                                      |
| Environment      | Debian GNU/Linux 13 x86_64, Chromium 158.0.8127.0, Playwright 1.62.0. Two accepted adds receive the same browser clock reading.                      |
| Expected         | Completing “Slides” changes only that row. “Outline” stays pending, and the summary reads “1 of 2 tasks completed”.                                  |
| Baseline actual  | Both rows changed to Completed. The summary read “2 of 2 tasks completed”.                                                                           |
| Severity         | **High.** A single click changes another task's state and displays incorrect progress.                                                               |
| Priority         | **High.** Independent task updates are a core feature.                                                                                               |
| Root cause       | Line 16 uses millisecond time as the ID. The predicate at line 29 updates every row with that ID.                                                    |
| Correction       | Allocate a counter in the component instance and increment it once per accepted add. The ID remains stable throughout the in-memory task's lifetime. |
| Status           | **Fixed and confirmation-tested.** BB-09 and WB-06 reproduce the original failure and pass on the correction.                                        |

**Reproduction**

1. Start a fresh Task Manager page. Freeze the browser's wall clock for that page using Playwright's `page.clock.set_fixed_time(...)`. The test deliberately creates equal time readings.
2. Add “Outline”, then “Slides”, and click **Complete** on the second row.
3. Read both statuses and the progress summary. Compare with the expected and observed values above.

Run `python qa/black-box.py --case BB-09` against the app at its default local URL. The [original browser run](evidence/black-box-baseline.json) and [corrected browser run](evidence/black-box-final.json) record both rows and the summary.

## D-02 · Enter submits a draft while the user is composing text

| Field            | Report                                                                                                                                                                                            |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Related evidence | [Static review](static-review.md), BB-10, WB-07 and WB-09                                                                                                                                         |
| Environment      | Debian GNU/Linux 13 x86_64, Chromium 158.0.8127.0, Playwright 1.62.0. A synthetic browser keydown supplies the composition signal.                                                                |
| Expected         | The composition Enter leaves the draft in the textbox and creates zero tasks. A later ordinary Enter adds exactly one task and clears the textbox.                                                |
| Baseline actual  | The composition Enter immediately added “下書き” as a pending task, cleared the textbox and showed “0 of 1 task completed”. The later Enter operated on an empty input.                           |
| Severity         | **Medium.** People using an input method can prematurely store an unfinished title. The original app offered no title editing.                                                                              |
| Priority         | **High.** Enter is a documented submission method, and this affects a normal multilingual input workflow.                                                                                         |
| Root cause       | At line 39, the only condition for submitting is a key value of Enter.                                                                                                                            |
| Correction       | Guard the Enter path using the native event's `isComposing` flag and the fallback IME processing code 229.                                                                                        |
| Status           | **Fixed and confirmation-tested.** BB-10 and WB-07 cover the composition flag. WB-09 exercises the code-229 fallback. Physical keyboard and OS input-method combinations remain outside this run. |

**Reproduction**

1. Start with an empty list and enter “下書き” in the textbox.
2. Dispatch a keydown with `key: 'Enter'`, `code: 'Enter'` and `isComposing: true`. Inspect the textbox and list immediately.
3. Press an ordinary Enter and inspect both fields again. The intermediate observation distinguishes the faulty version from the correction, even though both end with one row.

Run `python qa/black-box.py --case BB-10` against the running app. See the two observations in the [original browser run](evidence/black-box-baseline.json) and [corrected browser run](evidence/black-box-final.json). For the source changes to both defects, compare the [original component](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/2fd99fe9c6d09f6c7e5fb36756bca241d5368754/src/TaskManager.jsx) with the [corrected component](../src/TaskManager.jsx).

## D-05 · Windows test setup failure with reported Node 26.13.0 (Nha Pham)

| Field | Report |
| --- | --- |
| Related evidence | Nha reported running `npm run lint`, `npm test` and `npm run coverage`. The attached screenshot shows the failing `npm run coverage` invocation. |
| December 6 environment | Nha reported Windows 11 Pro, Node.js v26.13.0, npm v11.20.0 and PowerShell on `ad361/final-qa`. The original run did not record a commit SHA. The December 7 rerun identifies `b23a15d`. |
| Expected | Reproduce the reference result of 39 passing tests and the recorded source coverage. The documented setup uses Node 22 or 24; this Windows run used a different major version. |
| Actual | The screenshot shows four failed test files and 39 failed tests. The visible failure is in `beforeEach`, at `window.localStorage.clear()` in `tests/TaskManager.upgrade.test.jsx:6`: `TypeError: Cannot read properties of undefined (reading 'clear')`. |
| Severity | **Medium.** Test setup failed in the reported environment. Nha's separate browser Delete and Undo workflow passed. |
| Priority | **High for test execution.** On the reported Windows configuration, all 39 tests failed before reaching their application assertions. |
| Likely explanation | Node's built-in Web Storage globals can interact with Vitest's jsdom global-copying behavior. The symptom matches the upstream report linked below; this review did not independently isolate the cause on Nha's Windows installation. |
| Existing runtime guidance | The [README](../README.md#start-the-application) already specifies Node 22 or 24, and [CI](../.github/workflows/ad361-qa.yml) explicitly selects Node 22. `package.json` does not declare an `engines` range. |
| Confirmed workaround | Nha set `$env:NODE_OPTIONS="--no-experimental-webstorage"` in PowerShell. On December 7, her [test output](evidence/nha-d05-workaround-test.txt) showed 39/39 passing and her [coverage report](evidence/nha-d05-workaround-coverage.txt) showed 100% for all four metrics. |
| Status | Workaround confirmed on Windows 11 Pro with Node v26.13.0 at commit `b23a15d`. The README recommends Node 22 or 24 for the standard setup. |

**Scope of the explanation**

[Node's documentation](https://nodejs.org/download/release/v25.9.0/docs/api/globals.html#localstorage) records Web Storage as introduced in Node 22.4.0 and enabled by default in Node 25.0.0. The [upstream Vitest report](https://github.com/vitest-dev/vitest/issues/10867) describes how existing Node globals can prevent jsdom's storage properties from being copied into the test environment. This supports the compatibility explanation, but the evidence here does not establish failure across every Node version 25 and newer.

**How to repeat the Windows check**

1. In the reported Windows environment, record `node -v`, `npm -v` and `git rev-parse HEAD` before running the tests.
2. Run `npm ci`, then `npm run coverage`, and retain the output to compare with the attached failure screenshot.
3. To repeat Nha's workaround on that environment, record the current `NODE_OPTIONS` value, set `$env:NODE_OPTIONS="--no-experimental-webstorage"`, and rerun `npm test` and `npm run coverage`. Restore the previous environment value afterward.
4. Compare the results with the December 7 transcripts linked below.

Screenshot of the failure: [nha-windows-node-failure.png](evidence/nha-windows-node-failure.png). Separate automated review evidence: [PR #6 verification](pr6-verification.md).

**Workaround confirmation (Nha, 2026-12-07):** Windows 11 Pro, Node v26.13.0, commit `b23a15d`. I set `$env:NODE_OPTIONS="--no-experimental-webstorage"` and reran the tests. Result: 39/39 passed, coverage 100%. Output: [test run](evidence/nha-d05-workaround-test.txt) · [coverage run](evidence/nha-d05-workaround-coverage.txt)

Screenshots of rerun evidence:

- Coverage [nha-rerun-coverage](evidence/nha-rerun-coverage.png)
- Test [nha-rerun-test](evidence/nha-rerun-test.png)


## D-06 · Concurrent Firefox submissions could lose a task

| Field | Record |
| --- | --- |
| Affected behavior | Two same-origin tabs can add separate tasks while sharing one saved list. Each task should keep its own ID and state after reloading. |
| Observed failure | In Firefox, WF-10 expected two rows after queued submissions from two tabs and found one. [Failing CI job](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/48010317518/job/147286372691) |
| Impact and priority | **High.** A successfully submitted task could disappear when another tab wrote at the same time. |
| Cause and correction | The next lock holder could read a Firefox storage snapshot before the preceding write became visible. Keeping the lock until a later event-loop task gives Firefox time to publish the write. [Fix and regression coverage](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/8) |
| Confirmation | PS-07 covers a delayed storage write. WF-10 passes when both tabs retain both rows, each task keeps its independent status, and both rows and statuses survive a reload. The [consolidated CI run](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/48241114525) passed in Firefox and Chromium. |
