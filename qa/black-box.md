# Black-box test design and execution

This report records the [original audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned study workspace, see the [current verification and evidence](workspace-release.md).

Ten cases exercise the Task Manager through its public page. The oracle checks the input text, empty message, ordered titles, status and action of each row, and the completion summary. Each case starts in a fresh Chromium browser context. The baseline passed 8 of 10. The corrected build passed all 10.

## Input partitions and boundary values

The title rule accepts at least one non-whitespace character after trimming. The lower boundary is the change from zero to one remaining character. The application specifies no maximum length. BB-05 checks the text content of the rendered title element so that CSS whitespace collapsing cannot conceal a string-normalization error.

| Partition                        | Representative                           | Trimmed length | Expected action                          | Case  |
| -------------------------------- | ---------------------------------------- | -------------: | ---------------------------------------- | ----- |
| Empty string                     | Empty field                              |              0 | Add no row                               | BB-02 |
| Whitespace alone                 | Three ordinary spaces                    |              0 | Add no row                               | BB-03 |
| Smallest valid title             | `A`                                      |              1 | Add a pending row                        | BB-04 |
| Multiple words with outer spaces | Two spaces + `study  notes` + two spaces |             12 | Keep inner spacing, remove outer spacing | BB-05 |

## Submission decision table

A nonblank title can be submitted by a click or ordinary Enter. While an input method editor (IME) is composing text, Enter can confirm a candidate word. The task should be submitted only when a separate submission action follows.

| Rule | Trimmed title nonempty | Action              | Composing | Result                                   | Cases                      |
| ---- | ---------------------- | ------------------- | --------- | ---------------------------------------- | -------------------------- |
| R1   | No                     | Add button or Enter | No        | Keep list unchanged                      | BB-02, BB-03               |
| R2   | Yes                    | Add button          | No        | Add once, clear field                    | BB-05                      |
| R3   | Yes                    | Enter               | No        | Add once, clear field                    | BB-04, BB-10 (second step) |
| R4   | Yes                    | ArrowLeft           | No        | Keep draft and list unchanged            | BB-06                      |
| R5   | Yes                    | Enter               | Yes       | Preserve draft and list until submission | BB-10 (first step)         |

## State transitions

| From              | Event                        | To                              | Observable effect                                 | Cases               |
| ----------------- | ---------------------------- | ------------------------------- | ------------------------------------------------- | ------------------- |
| Empty list        | Valid submission             | One pending task                | Empty message disappears, summary becomes 0 of 1  | BB-04, BB-05        |
| Pending task      | Complete its row             | Completed task                  | Action becomes Undo, count increases by one       | BB-07, BB-08, BB-09 |
| Completed task    | Undo its row                 | Pending task                    | Action becomes Complete, count decreases by one   | BB-07               |
| Two pending rows  | Complete the second row      | First pending, second completed | Row order and the first row's state are preserved | BB-08, BB-09        |
| Composing a title | Enter to confirm composition | Draft retained                  | No task until the next ordinary Enter             | BB-10               |

## Executed cases

| ID    | Steps                                                                                                   | Expected result                                                                                             | Baseline observation                                                                | After correction                                                          |
| ----- | ------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| BB-01 | Open a fresh page                                                                                       | Empty prompt, zero rows, no summary, empty field                                                            | Empty prompt and field, zero rows, no summary · PASS                                | Same · PASS                                                               |
| BB-02 | Click Add Task with an empty field                                                                      | Remain empty                                                                                                | Zero rows, prompt visible · PASS                                                    | Same · PASS                                                               |
| BB-03 | Type three spaces and press Enter                                                                       | Zero rows, three spaces remain in the field                                                                 | Draft retained, zero rows · PASS                                                    | Same · PASS                                                               |
| BB-04 | Type `A` and press Enter                                                                                | Pending A, 0 of 1, cleared field                                                                            | Pending A, 0 of 1, empty field · PASS                                               | Same · PASS                                                               |
| BB-05 | Type the padded title from the partition table and click Add Task                                       | Trim outer spaces, keep two internal spaces, 0 of 1                                                         | DOM title matched, 0 of 1, empty field · PASS                                       | Same · PASS                                                               |
| BB-06 | Type `draft` and press ArrowLeft                                                                        | Draft unchanged, zero rows                                                                                  | Field contained `draft`, zero rows · PASS                                           | Same · PASS                                                               |
| BB-07 | Add Ship, click Complete, then Undo                                                                     | Summary changes from 1 of 1 to 0 of 1, action returns to Complete                                           | Both checkpoints matched · PASS                                                     | Same · PASS                                                               |
| BB-08 | Add Read twice, complete only the second row                                                            | First Read pending, second completed, 1 of 2                                                                | Ordered states matched, 1 of 2 · PASS                                               | Same · PASS                                                               |
| BB-09 | Hold the browser wall clock fixed, add Outline and Slides, then complete Slides                         | Outline pending, Slides completed, 1 of 2                                                                   | Both completed, 2 of 2 · **FAIL**                                                   | Only Slides completed, 1 of 2 · **PASS**                                  |
| BB-10 | Type 下書き, dispatch composition start and composing Enter, end composition, then press ordinary Enter | First checkpoint retains draft and zero rows. Second checkpoint contains one pending row and an empty field | First Enter added the row and cleared the field. Final row count was one · **FAIL** | Draft stayed in the input until ordinary Enter created one row · **PASS** |

BB-09 controls the browser's clock to emulate two additions receiving the same time reading. BB-10 sends browser composition and keyboard events with the public `isComposing` property. Physical keyboards, operating-system IME integrations and other browsers require separate hands-on checks.

## Rerun the browser suite

From the repository root, run the application in one terminal.

```bash
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

In a second terminal, create a Python environment and install Chromium for Playwright. The commands below use macOS or Linux shell syntax.

```bash
python3 -m venv /tmp/ad361-ui-venv
source /tmp/ad361-ui-venv/bin/activate
python -m pip install -r qa/black-box-requirements.txt
python -m playwright install chromium
python qa/black-box.py
```

To rerun the row-identity case alone, use `python qa/black-box.py --case BB-09`. To use an existing compatible Chromium binary, add `--browser-executable /path/to/chromium`. To save a separate result, add `--output /tmp/ad361-ui-run.json`. The runner exits with code 1 for any failed or errored case. To reproduce the baseline, serve a separate checkout of `2fd99fe9c6d09f6c7e5fb36756bca241d5368754` on a second port and give the current runner its URL with `--url`.

## Evidence

| Run                   | Expected and actual values for every case         | BB-09 after clicking Slides                                  |
| --------------------- | ------------------------------------------------- | ------------------------------------------------------------ |
| Original application  | [Baseline JSON](evidence/black-box-baseline.json) | [Original screen](evidence/black-box-collision-baseline.png) |
| Corrected application | [Final JSON](evidence/black-box-final.json)       | [Corrected screen](evidence/black-box-collision-final.png)   |

Both runs used headless Chromium 158.0.8127.0 with Python Playwright 1.62.0. The reports record the build identifier, runtime versions, execution timestamp, observed values and case status.

## Firefox confirmation

The same ten case definitions ran against the original production build in Firefox 153.0 and against the corrected production build. BB-09 again completed both rows on the original. BB-10 again submitted the draft at the intermediate checkpoint. The corrected app passed all ten cases. The ten scenarios are counted once per browser.

| Engine       | Original                                 | Corrected                              |
| ------------ | ---------------------------------------- | -------------------------------------- |
| Chromium 158 | [8/10](evidence/black-box-baseline.json) | [10/10](evidence/black-box-final.json) |
| Firefox 153  | [8/10](evidence/firefox-baseline.json)   | [10/10](evidence/firefox-final.json)   |

Run `python -m playwright install firefox` and then `python qa/black-box.py --browser firefox` against the local application. [Full verification command](../README.md#run-the-full-check)

## Expanded workspace

The expanded application adds twelve scenarios, each executed against a production build in a fresh browser context. The archived workspace reports contain 44 checkpoints per browser. After the Firefox fix added a reload assertion to WF-10, [the verified run](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/48241114525) passed all 12 workflows and 45 checkpoints in each browser. Each report records the expected and observed values. The two-tab tests open a second page inside the same context so the pages share their origin and storage.

| ID    | Workflow                                                   | Decisive check                                                                                                                       |
| ----- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| WF-01 | Rename, complete and reload                                | The order, trimmed titles, status per row and global progress survive.                                                               |
| WF-02 | Save and cancel edits                                      | A blank draft stays editable with an error. Escape and Cancel discard drafts. A one-character title saves and focus returns to Edit. |
| WF-03 | Rename during text composition                             | Composition Enter and Escape preserve the draft. Ordinary Enter saves the selected Japanese text once.                               |
| WF-04 | Toggle in a filtered list                                  | The last completed task disappears from that view. Global counts and progress still include all three tasks.                         |
| WF-05 | Delete the middle row and add a task before undoing        | Undo restores the completed row between its original neighbors. The restored order survives reload.                                  |
| WF-06 | Rename one duplicate and delete twice                      | The other duplicate retains its state. Undo restores only the most recent deletion.                                                  |
| WF-07 | Use the keyboard at 320 CSS pixels                         | Tab reaches Edit. The editor fits the viewport. Escape restores keyboard focus and the title.                                        |
| WF-08 | Change a task in two open tabs                             | Creation, completion and deletion propagate across the open tabs.                                                                    |
| WF-09 | Open a workspace containing unreadable saved data          | The user sees a storage warning and can edit in memory. The existing stored bytes survive untouched.                                 |
| WF-10 | Submit from two tabs while the shared browser lock is held | Both submissions survive the lock release and page reload, with each task retaining its own status.                                      |
| WF-11 | Delete a task that is being edited in another tab          | The old draft closes and a subsequently created task keeps its own title.                                                            |
| WF-12 | Add from the Completed filter                              | The selected filter stays in place. A visible notice leads to the new task in Pending.                                               |

Against a running production build, execute `python qa/workspace-journeys.py --browser chromium` or `python qa/workspace-journeys.py --browser firefox`. Add `--case WF-05` to run the recoverable-deletion case alone. WF-03 uses synthetic browser composition events. WF-09 seeds an unreadable storage entry and WF-10 controls lock timing to make the recovery and concurrency conditions reproducible.

[Final Chromium observations](evidence/final-verification/workspace-chromium.json) · [Final Firefox observations](evidence/final-verification/workspace-firefox.json) · [Release assessment and earlier runs](workspace-release.md)

## Hands-on check: Delete and Undo (Nha Pham)

**Technique:** State transition testing (pending → completed → deleted → restored)
**Related automated case:** WF-05
**Date:** 2026-12-06 **OS:** Windows 11 Pro **Browser:** Brave (version not recorded)
**Build:** branch `ad361/final-qa`, `npm run dev`, fresh private window; exact tested commit SHA not recorded

**Traceability:** These are Nha's reported observations from her original run. The December 7 rerun below records its own browser version and tested commit. The original December 6 identifiers are unknown.

| Step | Action                      | Expected                                                         | Actual  | Pass/Fail |
| ---- | --------------------------- | ---------------------------------------------------------------- | ------- | --------- |
| 1    | Add Outline, Slides, Review | 3 pending rows in order, 0 of 3                                  | Matched | PASS      |
| 2    | Complete Slides             | Slides completed with Undo button; others pending; 1 of 3        | Matched | PASS      |
| 3    | Delete Slides               | Outline, Review remain; "Undo deletion" appears; 0 of 2          | Matched | PASS      |
| 4    | Add Rehearse                | Outline, Review, Rehearse; Undo deletion still available; 0 of 3 | Matched | PASS      |
| 5    | Click Undo deletion         | Outline, Slides, Review, Rehearse; only Slides completed; 1 of 4 | Matched | PASS      |
| 6    | Refresh the page            | Same order and status as step 5                                  | Matched | PASS      |

**Result:** All six manual checkpoints passed within this one Delete and Undo workflow. Undo deletion returned Slides to its original position between Outline and Review and kept its completed status, even after a new task was added before undoing. This matches the core functional sequence in automated WF-05.

**Independent confirmation:** A separate automated review replay of PR head `802f9d0248ea1f06dc547da6d9dd6077a772cd42` passed the same six-step sequence on a Linux/Chromium production build, including order, individual status and the `1 of 4` summary after refresh. The existing WF-05 also passed its focus and single-use undo checks. These results supplement Nha's Windows/Brave observations without filling in her missing environment identifiers. [Review report and execution evidence](pr6-verification.md)

**Dated rerun (2026-12-07):** I reran the same six steps to record the details missing from my first run. Windows 11 Pro, Brave v.1.100.62 Chromium: 158.0.8127.108, commit `b23a15d`, `npm run dev`, fresh private window. Result: 6/6 passed. [Screenshot](evidence/nha-rerun-2026-12-07.png)
