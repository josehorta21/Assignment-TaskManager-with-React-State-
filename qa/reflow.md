# Mobile reflow and D-03

This report records the [original audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned study workspace, see the [current verification and evidence](workspace-release.md).

A user at 320 CSS pixels could add a task only with a partially clipped input and Add Task button. The original page measured 372 pixels wide. The corrected page fits the 320-pixel viewport, including both controls and both row actions.

## Design and execution

Six viewport widths × three page states produce 18 cases. Widths 320 and 375 represent narrow phones. The neighboring values 480 and 481 exercise both sides of the corrected CSS breakpoint. Widths 768 and 1280 check larger layouts. Each case opens a fresh Chromium context at the selected width and a height of 780 CSS pixels.

| Page state | Test data | User action |
| --- | --- | --- |
| Empty | No tasks | Open the app |
| Ordinary | Read the test plan, Review results | Add both tasks and complete the first |
| Long | A 69-character phrase and a 59-character identifier without spaces | Add both tasks and complete the first |

The oracle checks that document width fits the viewport and that the heading, input, buttons, task titles and statuses have positive width and stay within the viewport horizontally. A tolerance of one CSS pixel accommodates fractional layout rounding. For populated lists it also checks the row count and the resulting summary, “1 of 2 tasks completed.” Vertical scrolling is permitted. Viewport width is measured using `document.documentElement.clientWidth`. Each report records the actual `scrollWidth` and element coordinates.

| Viewport | Expected document width | Baseline actual | Corrected actual | Baseline pass | Corrected pass |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 320 px | 320 px | 372 px | 320 px | 0/3 | 3/3 |
| 375 px | 375 px | 399 px | 375 px | 0/3 | 3/3 |
| 480 px | 480 px | 480 px | 480 px | 3/3 | 3/3 |
| 481 px | 481 px | 481 px | 481 px | 3/3 | 3/3 |
| 768 px | 768 px | 768 px | 768 px | 3/3 | 3/3 |
| 1280 px | 1280 px | 1280 px | 1280 px | 3/3 | 3/3 |
| **All widths** | | | | **12/18** | **18/18** |

The three states produced the same document width at each viewport. The JSON files retain the individual measurements for every case.

## D-03 — Task entry controls extend past a narrow viewport

| Field | Record |
| --- | --- |
| Related cases | RF-320-empty, RF-320-ordinary, RF-320-long, RF-375-empty, RF-375-ordinary, RF-375-long |
| Environment | Headless Chromium 158.0.8127.0, Playwright 1.62.0, Linux x86_64, device scale factor 1 |
| Baseline | AD361 project snapshot `bde45de5413a8102433794f09d2a10bf8ef3d958` |
| Reproduction | Open Task Manager at a 320 × 780 viewport. Add “Read the test plan” and “Review results.” Complete the first. Return the horizontal scroll position to zero and inspect the title input and Add Task button. The same defect also appears on the initial empty page. |
| Expected | Both task entry controls fit completely within the visible width. The page has no horizontal scroll. |
| Actual | The document is 372 px wide, exceeding the viewport by 52 px. The input begins at x = −19.50 and Add Task ends at x = 339.52. At 375 px, the page still exceeds the viewport by 24 px. |
| Severity | Medium. The primary task entry controls are partially clipped on a narrow phone. Users can still add tasks. |
| Priority | P2. Correct the phone layout before students present or share the app for mobile use. |
| Cause and correction | The centered panel uses content-driven width with generous padding, and the input resists shrinking in its flex row. At widths up to 480 px the panel now uses a border-box width and smaller padding, and the entry controls wrap onto separate lines when their combined width exceeds the available space. Task cards place the title above the status/action row so long text can wrap. |
| Confirmation | At 320 px the input begins at x = 32 and Add Task ends at x = 288. Document width equals viewport width at all six widths. |
| Status | Fixed and verified in Chromium. Physical-device testing and other browser engines remain outside this run. |

## Reproduce the measurements

Use the browser test environment in [Black-box testing](black-box.md#rerun-the-browser-suite) and start the Vite server on port 5173. From a second terminal at the repository root, with the Python environment active, run:

```bash
python qa/reflow.py --url http://127.0.0.1:5173 --output /tmp/ad361-reflow.json --screenshot /tmp/ad361-reflow.png
```

For CI, launch the same server before the command and wait until it responds. The script runs headlessly and exits with code 1 if any case fails. To replay the baseline, serve a separate checkout of the baseline SHA and point the current runner to its URL. An existing Chromium executable can be selected with `--browser-executable`.

| Evidence | Baseline | Corrected |
| --- | --- | --- |
| Widths and element coordinates for all 18 cases | [Baseline JSON](evidence/reflow-baseline.json) | [Corrected JSON](evidence/reflow-final.json) |
| Original-size 320 px viewport, ordinary state | [Before screenshot](evidence/reflow-baseline.png) | [After screenshot](evidence/reflow-final.png) |
