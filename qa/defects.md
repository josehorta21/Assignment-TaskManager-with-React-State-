# Defect register

D-01 and D-02 were observed on the original React application at commit `2fd99fe9c6d09f6c7e5fb36756bca241d5368754`. Each confirmation uses the same stimulus and expected behavior as the original failing test. The reports describe the browser conditions explicitly so another reviewer can reproduce them.

| ID   | Tracked issue                                                                                                 | Baseline                   | Confirmation evidence                                                     |
| ---- | ------------------------------------------------------------------------------------------------------------- | -------------------------- | ------------------------------------------------------------------------- |
| D-01 | [#2 · Row identity](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/2)         | Development version        | BB-09, WB-06                                                              |
| D-02 | [#3 · Keyboard composition](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/3) | Development version        | BB-10, WB-07, WB-09                                                       |
| D-03 | [#4 · Mobile layout](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/4)        | First QA snapshot          | [Reproduction, severity, priority and 18 confirmations](reflow.md)        |
| D-04 | [#5 · Text contrast](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/5)        | First QA snapshot          | [Reproduction, severity, priority and contrast measurements](contrast.md) |
| D-05 | Test suite fails on Node 25+                                                                                  | Windows hands-on run (Nha) | `npm test` with Node 24 or the workaround flag                            |

D-01 to D-04 passed the documented tests on the QA branch. D-05 is a test-environment issue found during the Windows run (-Nha). [PR #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1) tracks integration into main.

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
| Severity         | **Medium.** People using an input method can prematurely store an unfinished title. The app offers no title editing.                                                                              |
| Priority         | **High.** Enter is a documented submission method, and this affects a normal multilingual input workflow.                                                                                         |
| Root cause       | At line 39, the only condition for submitting is a key value of Enter.                                                                                                                            |
| Correction       | Guard the Enter path using the native event's `isComposing` flag and the fallback IME processing code 229.                                                                                        |
| Status           | **Fixed and confirmation-tested.** BB-10 and WB-07 cover the composition flag. WB-09 exercises the code-229 fallback. Physical keyboard and OS input-method combinations remain outside this run. |

**Reproduction**

1. Start with an empty list and enter “下書き” in the textbox.
2. Dispatch a keydown with `key: 'Enter'`, `code: 'Enter'` and `isComposing: true`. Inspect the textbox and list immediately.
3. Press an ordinary Enter and inspect both fields again. The intermediate observation distinguishes the faulty version from the correction, even though both end with one row.

Run `python qa/black-box.py --case BB-10` against the running app. See the two observations in the [original browser run](evidence/black-box-baseline.json) and [corrected browser run](evidence/black-box-final.json). For the source changes to both defects, compare the [original component](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/2fd99fe9c6d09f6c7e5fb36756bca241d5368754/src/TaskManager.jsx) with the [corrected component](../src/TaskManager.jsx).

## D-05 · Test suite fails on Node 25 and newer (Nha Pham)

| Field            | Report                                                                                                                                                                                                                       |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Related evidence | My Windows run of `npm run lint`, `npm test` and `npm run coverage` (all 39 automated tests)                                                                                                                                 |
| Environment      | Windows 11 Pro, Node.js v26.13.0 npm v11.20.0 VS Code terminal (PowerShell), branch `ad361/final-qa`                                                                                                                                     |
| Expected         | All 39 tests pass and coverage reports 100%, the same as the recorded Linux runs.                                                                                                                                            |
| Actual           | All 4 test files and all 39 tests failed before any test logic ran. Error: `TypeError: Cannot read properties of undefined (reading 'clear')` at `tests/TaskManager.upgrade.test.jsx:6`, `window.localStorage.clear()`.      |
| Severity         | **Medium.** The app itself still works, but nobody on this Node version can verify it with the test suite.                                                                                                                   |
| Priority         | **High.** Our live demo runs `npm test -- -t WB-06`, so this would break the demo on a newer Node version.                                                                                                                   |
| Root cause       | Node 25 adds its own built-in `localStorage`, which conflicts with the jsdom test environment, so `window.localStorage` is undefined in the tests. The project does not say which Node version is required.                  |
| Correction       | Workaround: run `$env:NODE_OPTIONS="--no-experimental-webstorage"` before `npm test`. Long-term fix: use Node 24 LTS, and add `"engines": { "node": ">=22 <25" }` to `package.json` so the required version is written down. |
| Status           | **Workaround found.** With the workaround, 39/39 passed and coverage was 100%                                                                                                                                                |

**Reproduction**

1. Install Node.js 25 or newer and check it with `node -v`.
2. On the `ad361/final-qa` branch, run `npm ci`, then `npm test`.
3. All 39 tests fail with the `localStorage` error above.
4. Run `$env:NODE_OPTIONS="--no-experimental-webstorage"`, then run `npm test` again and compare the results.

Screenshot of the failure: [nha-windows-node-failure.png](evidence/nha-windows-node-failure.png)
