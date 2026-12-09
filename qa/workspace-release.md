# Study workspace release assessment

**Team:** José Antonio Horta Herrera and Nha Pham

The [study workspace](../README.md#try-the-study-workspace) supports task editing, filtering, completion, recoverable deletion and browser-local persistence. The [first workspace release](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/1479fb427c54359ae268d7e981a90a90049397c2) extended José’s original React application. The [original audit](quality-report.md) preserves the before-and-after evidence for the four original defects.

## Firefox concurrent-write verification

In Firefox, two tabs adding tasks at the same time could lose one of the submissions. WF-10 detected the missing row. The fix in [PR #8](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/8) holds the write lock until the previous tab’s storage update is visible. The extended regression checks both titles and their independent states after a reload.

The December 8 consolidated workflow at QA head `c115bb4` passed all 39 component tests. V8 measured 376/376 statements and lines, 174/174 branches and 35/35 functions across four production files. Chromium 151.0.7922.34 and Firefox 153.0 each passed all 10 original cases and all 12 workspace scenarios (45 checkpoints per browser). WF-05 passed all six Delete and Undo checkpoints, and WF-10 passed all three concurrent-write checkpoints. [Passing workflow](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/48241114525)

The final independent automated rerun at QA head `2ffa389` repeated all 45 checkpoints in each browser. The checked-in reports include each expected and observed value, the tested revision and the browser version. [Chromium](evidence/final-verification/workspace-chromium.json) · [Firefox](evidence/final-verification/workspace-firefox.json) · [V8 coverage by file](evidence/final-verification/coverage.txt)

## First workspace release measurements

| Check | Observed result | Evidence |
| --- | --- | --- |
| Core browser regression | 10/10 original cases passed in Chromium and 10/10 in Firefox. Under a fixed clock, completing one same-tick task left its neighbor pending. | [Chromium](evidence/workspace-regression-chromium.json) · [Firefox](evidence/workspace-regression-firefox.json) |
| Workspace scenarios | 12/12 passed in each engine. Each report includes expected and observed values at 44 checkpoints. The two engines ran the same scenarios. | [Chromium](evidence/workspace-chromium.json) · [Firefox](evidence/workspace-firefox.json) |
| Internal paths | 39/39 passed across four test files. Tests include edit validation, cancel, one-step recovery, stale controls, storage failures, ID allocation, and the application entry point. | [Run transcript](evidence/upgrade-white-box.txt) · [Automated tests](../tests) |
| V8 source coverage | 366/366 statements, 172/172 branches and 34/34 functions executed. The denominator is the four production JavaScript/JSX files. | [Per-file summary](evidence/upgrade-coverage/summary.txt) · [LCOV](evidence/upgrade-coverage/lcov.info) |
| Test sensitivity | All seven deliberately reintroduced core faults were detected. A separate controlled change to the stale Complete action made WB-21 fail. | [Mutations](evidence/upgrade-mutations.json) · [WB-21 failing trace](evidence/upgrade-stale-action.txt) |
| Narrow layouts and state changes | 18/18 combinations of width and list state fit. All 105 seeded state transitions also matched the independent list model. | [Responsive measurements](evidence/workspace-reflow.json) · [Model results](evidence/workspace-state-model.json) |
| Automated accessibility | Eight states at 320 and 1280 CSS px produced 16 axe scans. Across those scans the default enabled WCAG A/AA rules reported zero violations and zero incomplete results. | [Rule inventory and results](evidence/workspace-accessibility.json) · [Rendered contrast measurements](evidence/workspace-contrast.json) |
| Source inspection and delivery | ESLint reported zero warnings and errors. Vite built the production site. The standalone HTML opened from disk with network access disabled, completed its edit/delete/restore journey, then reloaded with both tasks intact. | [Source review](static-review.md) · [Offline test](portable-demo.py) · [Standalone app](demo/task-manager-demo.html) |

The checked-in measurements above describe the first workspace release. The [GitHub workflow](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/workflows/ad361-qa.yml) runs the same verification on pull requests and attaches the full raw reports, including instruments, build output and the generated standalone HTML. Local reproduction commands are in the [README](../README.md#run-the-full-check).

## December 6 partner verification and review

Nha's [PR #6](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/6) contributes her manual observations, participation record, AI-use record and D-05 environment finding. Its four original commits changed documentation and evidence; they did not change the application or automated test implementation. The [contribution record](contributions.md#nhas-four-original-commits) links each commit.

| Evidence | Verified scope | Limit |
| --- | --- | --- |
| [Nha's Delete and Undo check](black-box.md#hands-on-check-delete-and-undo-nha-pham) | Nha reported six of six manual checkpoints passing on Windows 11 Pro in Brave. The restored order was Outline, Slides, Review, Rehearse, with only Slides completed and progress at 1 of 4 after refresh. | One workflow with six checkpoints. The original report does not identify the Brave version or tested commit SHA. |
| [Focused production-build replay](pr6-verification.md) | At PR head `802f9d0`, automated review on Linux / Node 24.22.3 / Chromium 133.0.6943.0 passed existing WF-05 and all six checkpoints of Nha's exact sequence. The replay explicitly checked restored status and progress after refresh. | Independent automated corroboration in a different environment; it is not a personal run on either student's computer. |
| [Actions run 47648273744](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/47648273744) | The downloaded reports confirm 39/39 component tests, 100% coverage across four measured production files, 10/10 original cases and 12/12 workspace cases in each of Chromium and Firefox, including WF-05. | Ubuntu / Node 22.23.5 tested the original PR head through merge revision `7331ea3`. This run does not certify later commits or Nha's Node 26 Windows workaround. |

The [review evidence](evidence/pr6-wf05-review.json) records exact revisions, runtime versions, expected and observed values, and the CI artifact identity. Together, these results support the Delete and Undo workflow, including restoring the middle row after a later addition and preserving the restored state on reload.

[D-05](defects.md) remains a test-environment compatibility finding. The attached Windows screenshot supports the failure in test setup at `window.localStorage.clear()`. Successful workaround output was absent from the original PR #6 review and was subsequently supplied in PR #7, as recorded below. The standard project runtime is Node 22 or 24. The workaround was verified on the reported Windows configuration.

## December 7 follow-up evidence and peer review

In [PR #7](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/7), Nha recorded a separate dated rerun on Windows 11 Pro, Brave 1.100.62 (Chromium 158.0.8127.108), at commit `b23a15de343d448152811d36d9a7dcc65d2cc3f8`. All six Delete and Undo checkpoints passed. With the reported Node 26.13.0 workaround set, the attached [test transcript](evidence/nha-d05-workaround-test.txt) shows 39/39 passing tests, and the [coverage transcript](evidence/nha-d05-workaround-coverage.txt) reports 100%: 378/378 statements and lines, 172/172 branches and 34/34 functions. These are the Windows run's measured totals; the earlier Linux coverage totals above remain historical evidence.

Nha also submitted an [official approval of PR #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1#pullrequestreview-6235373603), reporting lint, the full test suite, coverage, WB-06, the ID-fix inspection and a review of the project documents. The [contribution record](contributions.md) links her follow-up commit and José's posted PR #6 review comment. The original December 6 observations remain unchanged; the new browser and commit identifiers describe the December 7 rerun.

## Stale editor across tabs

In WF-11, one tab was editing a title when a second tab deleted that task and added a replacement. The first tab closed the stale editor and the replacement retained its own title. The [Chromium](evidence/workspace-chromium.json) and [Firefox](evidence/workspace-firefox.json) reports include the expected and observed states.

## Boundaries of the result

- Storage belongs to a browser profile and origin. Same-origin tabs synchronize through storage events. Web Locks serialize simultaneous writes where supported. Without Web Locks, simultaneous changes in different tabs have best-effort ordering. Two edits to the same title use the last saved title.
- If storage is unreadable, blocked or full, the app warns that changes last only in the current tab. It preserves unreadable data. Undo deletion retains the most recent removal in that tab until it is used, replaced or the page reloads.
- Linux Chromium and Firefox covered the functional journeys. Nha added a manual Windows/Brave observation for Delete and Undo. Chromium viewport emulation covered mobile widths. Physical phones, Safari, screen readers and native input-method behavior still need independent observations.
- The [contribution record](contributions.md) identifies the platform, author and evidence for each manual observation and review.
