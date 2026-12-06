# AD361 test plan · Task Manager

## Test objective and baseline

Can two people trust the task list to count and update exactly the rows they selected? This review covers the existing React/Vite Task Manager that José published as a development assignment on April 18, 2026. The baseline is [2fd99fe](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754). The final-project branch keeps that baseline available for comparison. At that baseline, task titles and completion state lived in memory for the current page.

## Scope and observable requirements

| ID | Behavior | Failure that matters |
| --- | --- | --- |
| R1 | A fresh list displays an empty-state message. Blank and whitespace-only submissions add no rows. | A meaningless row counts as a task. |
| R2 | Add Task or an ordinary Enter adds one trimmed title, marks it Pending and clears the input. Interior spacing is retained. | A title is altered or a task is lost or duplicated. |
| R3 | Complete and Undo update only the selected row. Duplicate titles and adjacent submissions remain distinct. | The application marks work done that the user never completed. |
| R4 | The summary reflects the exact number of completed rows and the current total. | The summary misrepresents progress. |
| R5 | Enter used to confirm text during input-method composition preserves the draft. A separate deliberate submit adds the task. | Choosing a text candidate prematurely submits unfinished text. |
| R6 | Entry controls and row actions fit within the tested viewports from 320 through 1280 CSS px, with ordinary or long text. | A phone user must scroll horizontally or loses access to part of a control. |
| R7 | Selected normal-size task labels and action text reach a 4.5:1 contrast ratio in the tested states. | Users may struggle to read the task status or available action. |

R1–R4 derive from the original README and the visible interface. R5–R7 are usability acceptance criteria introduced during QA. The original audit covered session-local input, list behavior and the completion summary. There is no persistence, account service or external API in the original feature. The functional comparison covers Chromium and Firefox. OS-level input behavior requires an independent physical input-method check.

R6 uses 320 CSS pixels as the narrow vertical-layout reference. R7 uses the 4.5:1 criterion for the selected normal-size text. The experiments measure a defined subset of the app. [W3C reflow guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) · [W3C text contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

## Environment and tools

Use a clean checkout and install the locked JavaScript dependencies with `npm ci`. Run the Vite app on localhost. ESLint checks the source, Vitest and jsdom exercise component paths, V8 records coverage, and Playwright drives Chromium and Firefox for functional checks. The extended Chromium suite measures mobile layout and text contrast, including axe-core findings and sampled gradient backgrounds. The [white-box report](white-box.md) and [browser report](black-box.md) carry the executed commands and environments. The native input-method check is optional. The students can choose hands-on workflows that fit the devices they use.

## Execution order

1. Inspect the existing component line by line. Select reproducible behaviors before inspecting the results of the fix.
2. Design title partitions, a lower-boundary set and state transitions. Run the same public-interface cases against the original and corrected app. Keep both reports.
3. Exercise internal branches and zero, one and multiple loop iterations. Link each defect to the failing test or inspection and a confirmation test. Compare coverage against the actual source denominator.
4. Apply small fixes, rerun the behavioral cases, the static check and the production build. Review actual rows and counters as well as pass totals.
5. Compare the app with an independent ordered-row model after each seeded action. Reintroduce seven chosen faults in isolated copies to challenge the strength of the test assertions. Run the browser checks against production assets and run the component tests and mutations against source in continuous integration.
6. Have each partner independently verify part of the work, contribute a pull request and sign off on the assessment. Both operate the demonstration.

## Risks and controls

| Risk | Control and residual uncertainty |
| --- | --- |
| A timing-dependent defect rarely appears during a lecture | Hold only the wall-clock value constant during the collision case. Create two rows through normal UI actions. Report the special condition explicitly. |
| The correct total can hide a change to the wrong row | Check each row's status and the total after the toggle. |
| Synthetic input misses an OS-specific event sequence | Record the exact simulated check and arrange an independent physical-IME run. |
| A narrow coverage number could imply that every feature was exercised | Label coverage with its file scope. Use browser cases as separate evidence. |
| Contributions become hard to verify | Each partner owns an independently authored result, commits under their account and links their PR and cross-review in the contribution record. |

## Entry, exit and deliverables

**Entry.** The baseline is identifiable, the app renders from its lockfile, and an observer can add a task from the browser. Fix confirmation starts only after capturing an original failure or a specific source finding.

**Technical exit.** At least six designed browser cases and four internal automated cases execute. The report identifies statements, branches and applicable loops. Every reported defect has a disposition and a repeatable confirmation. Lint and build results are recorded. Any known failure is named in the final assessment.

**Team exit.** Each student reviews source, testing or documentation with a recorded outcome, contributes commits and a pull request, and takes a speaking and operating role. Before claiming completion, update the [contribution record](contributions.md) with dated evidence from both students.

**Deliverables.** The [project index](../README.md) links the static review, black-box design and run evidence, automated source-based cases and coverage, defects, AI prompt decisions, presentation and team contribution record.

## Study workspace extension

The upgraded application adds editing, deletion and browser-local storage. This round retains R1–R7 as regression checks and introduces the following acceptance criteria.

| Requirement | Observable acceptance criterion |
| --- | --- |
| R8 · Filter | Pending and Completed show only matching tasks. Counts continue to reflect the whole list and switching back to All preserves order. |
| R9 · Rename | A valid edit changes only its intended row and preserves status. A blank title shows a recoverable error. Escape cancels an edit and composition Enter preserves the draft. |
| R10 · Recover deletion | Undo deletion restores the last removed row, including its title, status and position relative to surviving neighbors. Deleting a second task replaces the first undo opportunity. |
| R11 · Persist | Titles, completion and order survive a reload on the same origin. Two same-origin tabs see saved changes. Ordinary concurrent edits to different rows are retained when Web Locks are available. |
| R12 · Degrade safely | An unreadable or unsupported store remains untouched. The user can continue working in memory. Storage failure is reported in the interface. |

Run the original regressions plus the [workspace browser scenarios](workspace-journeys.py), internal tests and lockfile production build. Check the [current evidence](workspace-release.md) before reporting results from this extension. Team exit requires personal observations and separate repository contributions from both students. Native input remains an unverified platform behavior.
