# D-04 · Task status and action text are hard to distinguish from their backgrounds

This report records the [original audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned study workspace, see the [current verification and evidence](workspace-release.md).

| Field | Record |
| --- | --- |
| Related test | `qa/contrast.py` opens the app in Chromium and runs axe-core's `color-contrast` rule before and after adding and completing a task. |
| Baseline | Public QA revision `bde45de5413a8102433794f09d2a10bf8ef3d958`, served in a separate detached worktree. |
| Environment | Chromium 158.0.8127.0, Playwright 1.62.0, axe-core 4.10.3, Linux x86_64. Light appearance, 1280 × 800 viewport and device scale factor 1. |
| Expected | The measured normal-size text reaches 4.5:1 against its displayed background, including text on the Complete and Undo buttons. |
| Actual | On a pending row, axe measured 3.47:1 for the status and 2.87:1 for Complete. On a completed row, Undo measured 2.42:1. The empty message also blended into the page gradient. |
| Severity | **Medium.** Insufficient contrast can make the empty state, progress and primary controls difficult to read. |
| Priority | **High.** These elements appear along the main task workflow. |
| Location and correction | In [TaskManager.css](../src/TaskManager.css), darkened the gray labels, adjusted the Add gradient and button fills, and removed the opacity that faded every child of a completed row. The status text and strikethrough still communicate completion. |
| Status | **Fixed and confirmation-tested** for the normal-size text and controls tabulated below. |

## Test sequence and measurements

1. Open the app with an empty list. Read the empty-state message and examine the Add Task button.
2. Add “Read testing notes”. Check the summary, Pending status and Complete button. Hover the button to exercise its alternate fill.
3. Complete the task. Check the title, status and Undo button. Move the pointer off and back onto Undo to distinguish its two states.

Ratios are foreground-to-background. The axe rows use axe's own calculated ratios. The gradient rows show the **lowest** sampled ratio underneath the text in the specified state.

| Element | Measurement | Baseline | Corrected |
| --- | --- | ---: | ---: |
| Pending status | axe | 3.47:1 | 6.51:1 |
| Complete, default / hover | axe | 2.87 / 3.61:1 | 5.88 / 7.72:1 |
| Undo, default / hover | axe | 2.42 / 2.95:1 | 6.60 / 5.43:1 |
| Completed title and status | axe | Incomplete for both | 6.51:1 each |
| Empty message | Gradient sample, empty | 1.656:1 | 5.676:1 |
| Progress summary | Gradient sample, pending / completed | 3.032:1 | 5.680:1 |
| Add Task text | Gradient sample, pending / completed | 4.283:1 | 6.049:1 |

**What axe could establish.** With the pointer away from the control, the original empty, pending and completed states had 0, 2 and 1 conclusive violations respectively. The corrected run had zero conclusive violations in each state. Axe still marked three gradient-backed elements incomplete in each state.

**Gradient cross-check.** For the two normal-size gradient-backed labels visible in each state, the test captures the page with the glyphs transparent, black and white. Comparing the latter two images identifies pixels within the glyphs. The transparent image supplies the background at those coordinates. The script compares that background with the configured opaque text color, ignoring antialiased edge colors as foreground values. Both reports record the minimum, maximum, worst sampled background and number of sampled pixels below 4.5:1. This cross-check covers the empty message or progress summary and Add Task. The large heading remains an incomplete axe result. Focus rings, placeholder styling, other engines, other viewport sizes and other accessibility rules are outside this experiment.

[Baseline JSON](evidence/contrast-baseline.json) · [Corrected JSON](evidence/contrast-final.json) · [Test implementation](contrast.py)

## Reproduce

In the corrected checkout, run `npm ci`. Use the same Python environment as the browser suite. To create one from scratch:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r qa/black-box-requirements.txt
python -m playwright install chromium
```

Start the application with `npm run dev -- --port 5173 --strictPort`. From a second terminal in that checkout, using the same Python environment, run:

```bash
python qa/contrast.py --url http://127.0.0.1:5173 --label corrected --output /tmp/contrast-final.json
```

To reproduce the original failure, create a separate worktree and start its app on a second port:

```bash
git worktree add --detach ../task-manager-before-contrast bde45de5413a8102433794f09d2a10bf8ef3d958
cd ../task-manager-before-contrast
npm ci
npm run dev -- --port 5174 --strictPort
```

Run the **corrected checkout's** test runner against `http://127.0.0.1:5174`. Supply `--label baseline --output /tmp/contrast-baseline.json`. A failed contrast assertion or missing required measurement produces exit code 1. The textbox must receive an affirmative axe result. When a row exists, its title, status and toggle must also pass both the default and toggle-hover scans. Only the heading and the two separately sampled gradient labels may return the documented background-gradient indeterminacy. Both gradient labels require passing pixel samples. Use `--browser-executable` for an existing Chromium binary.

**Gate check.** In a disposable copy of the corrected app, giving only the hovered toggle a dark gradient made axe return an incomplete result. The runner exited with code 1 for both the pending and completed hover scans, identifying the missing affirmative toggle result. The unmodified app passed all three states.
