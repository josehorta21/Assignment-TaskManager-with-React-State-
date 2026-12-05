# Defect register

D-01 and D-02 were observed on the original React application at commit `2fd99fe9c6d09f6c7e5fb36756bca241d5368754`. Each confirmation uses the same stimulus and expected behavior as the original failing test. The reports describe the browser conditions explicitly so another reviewer can reproduce them.

| ID | Tracked issue | Baseline | Confirmation evidence |
| --- | --- | --- | --- |
| D-01 | [#2 · Row identity](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/2) | Development version | BB-09, WB-06 |
| D-02 | [#3 · Keyboard composition](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/3) | Development version | BB-10, WB-07, WB-09 |
| D-03 | [#4 · Mobile layout](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/4) | First QA snapshot | [Reproduction, severity, priority and 18 confirmations](reflow.md) |
| D-04 | [#5 · Text contrast](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/issues/5) | First QA snapshot | [Reproduction, severity, priority and contrast measurements](contrast.md) |

All four fixes passed the documented tests on the QA branch. [PR #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1) tracks integration into main.

## D-01 · Completing one task also completes its neighbor

| Field | Report |
| --- | --- |
| Related evidence | [Static review](static-review.md), BB-09, WB-06 |
| Environment | Debian GNU/Linux 13 x86_64, Chromium 158.0.8127.0, Playwright 1.62.0. Two accepted adds receive the same browser clock reading. |
| Expected | Completing “Slides” changes only that row. “Outline” stays pending, and the summary reads “1 of 2 tasks completed”. |
| Baseline actual | Both rows changed to Completed. The summary read “2 of 2 tasks completed”. |
| Severity | **High.** A single click changes another task's state and displays incorrect progress. |
| Priority | **High.** Independent task updates are a core feature. |
| Root cause | Line 16 uses millisecond time as the ID. The predicate at line 29 updates every row with that ID. |
| Correction | Allocate a counter in the component instance and increment it once per accepted add. The ID remains stable throughout the in-memory task's lifetime. |
| Status | **Fixed and confirmation-tested.** BB-09 and WB-06 reproduce the original failure and pass on the correction. |

**Reproduction**

1. Start a fresh Task Manager page. Freeze the browser's wall clock for that page using Playwright's `page.clock.set_fixed_time(...)`. The test deliberately creates equal time readings.
2. Add “Outline”, then “Slides”, and click **Complete** on the second row.
3. Read both statuses and the progress summary. Compare with the expected and observed values above.

Run `python qa/black-box.py --case BB-09` against the app at its default local URL. The [original browser run](evidence/black-box-baseline.json) and [corrected browser run](evidence/black-box-final.json) record both rows and the summary.

## D-02 · Enter submits a draft while the user is composing text

| Field | Report |
| --- | --- |
| Related evidence | [Static review](static-review.md), BB-10, WB-07 and WB-09 |
| Environment | Debian GNU/Linux 13 x86_64, Chromium 158.0.8127.0, Playwright 1.62.0. A synthetic browser keydown supplies the composition signal. |
| Expected | The composition Enter leaves the draft in the textbox and creates zero tasks. A later ordinary Enter adds exactly one task and clears the textbox. |
| Baseline actual | The composition Enter immediately added “下書き” as a pending task, cleared the textbox and showed “0 of 1 task completed”. The later Enter operated on an empty input. |
| Severity | **Medium.** People using an input method can prematurely store an unfinished title. The app offers no title editing. |
| Priority | **High.** Enter is a documented submission method, and this affects a normal multilingual input workflow. |
| Root cause | At line 39, the only condition for submitting is a key value of Enter. |
| Correction | Guard the Enter path using the native event's `isComposing` flag and the fallback IME processing code 229. |
| Status | **Fixed and confirmation-tested.** BB-10 and WB-07 cover the composition flag. WB-09 exercises the code-229 fallback. Physical keyboard and OS input-method combinations remain outside this run. |

**Reproduction**

1. Start with an empty list and enter “下書き” in the textbox.
2. Dispatch a keydown with `key: 'Enter'`, `code: 'Enter'` and `isComposing: true`. Inspect the textbox and list immediately.
3. Press an ordinary Enter and inspect both fields again. The intermediate observation distinguishes the faulty version from the correction, even though both end with one row.

Run `python qa/black-box.py --case BB-10` against the running app. See the two observations in the [original browser run](evidence/black-box-baseline.json) and [corrected browser run](evidence/black-box-final.json). For the source changes to both defects, compare the [original component](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/2fd99fe9c6d09f6c7e5fb36756bca241d5368754/src/TaskManager.jsx) with the [corrected component](../src/TaskManager.jsx).
