# Final technical assessment

**Decision.** The audited version passed its technical demonstration criteria. The two functional regression cases failed on the original application in Chromium and Firefox, then passed with the corrections. Two additional defects affected people reading task controls or using a narrow phone. Both have measured before-and-after evidence. Team sign-off and native keyboard verification remain open.

The results below describe the [corrected audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned application, including editing, persistent tasks and recoverable deletion, see the [workspace release assessment](workspace-release.md).

## Findings that changed the application

| Defect | Impact observed | Confirmation on the QA branch |
| --- | --- | --- |
| [D-01 · Row identity](defects.md) | With an equal wall-clock reading, selecting Slides also completed Outline. | Outline remains Pending and the total is 1 of 2. The unit test also selects the opposite row. |
| [D-02 · Keyboard composition](defects.md) | Confirming a text candidate added an unfinished title and emptied the input. | A simulated composing Enter leaves the draft intact. Ordinary Enter then adds the title once. |
| [D-03 · Mobile layout](reflow.md) | At 320 CSS px, the document measured 372 px and clipped both entry controls. | The document and controls fit within 320 px. All six widths passed with empty, ordinary and long-title lists. |
| [D-04 · Text contrast](contrast.md) | Complete measured 2.87:1 and Undo measured 2.42:1 against their displayed backgrounds. | The same controls measured 5.88:1 and 6.60:1 in their default states. Hover and selected gradient-backed labels were measured separately. |

## Execution results

| Evidence | Baseline | Corrected branch |
| --- | --- | --- |
| [Chromium functional cases](black-box.md) | 8/10 passed | 10/10 passed |
| [Firefox functional cases](black-box.md#firefox-confirmation) | 8/10 passed | 10/10 passed |
| [Vitest component cases](white-box.md) | 6/9 passed | 9/9 passed |
| [ESLint on three production JSX files](static-review.md) | 1 error | 0 errors or warnings |
| [Mobile layout, six widths × three list states](reflow.md) | 12/18 passed | 18/18 passed |
| [Axe color-contrast findings, pointer away from controls](contrast.md) | Empty 0, pending 2, completed 1 | Zero conclusive violations in each state. Axe still marked gradient-backed elements incomplete. |
| [Three seeded action sequences](state-model.md) | Corrected branch only | 105/105 post-action comparisons passed, including 27 Undo actions |
| [Mutation experiment](mutation.md) | Unchanged reference passed 9/9 cases | 7/7 selected faults caused at least one test assertion to fail |
| [V8 coverage](evidence/coverage/summary.txt) | Original coverage was not recorded | 85/85 statements, 35/35 branches, 8/8 functions and 85/85 lines in App.jsx and TaskManager.jsx |

Functional comparisons use the original [development commit](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754). The layout and contrast comparisons use the [first corrected QA snapshot](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/bde45de5413a8102433794f09d2a10bf8ef3d958), which retained the original stylesheet. The two browser rows repeat the same ten case definitions. State comparisons and deliberate mutations measure different properties and are reported separately.

## Requirement traceability

| Behavior | Evidence | Result |
| --- | --- | --- |
| R1–R2 · Empty list, blank rejection, accepted titles | BB-01 to BB-06, WB-01 to WB-03, WB-08, model traces | Passed |
| R3–R4 · Selected row and summary stay consistent | BB-07 to BB-09, WB-04 to WB-06, 105 state comparisons, M04–M05 | D-01 confirmed fixed |
| R5 · Composition is distinct from submission | BB-10 in both engines, WB-07, WB-09, M06–M07 | D-02 confirmed for the tested events |
| R6 · Controls remain within narrow viewports | RF cases at 320, 375, 480, 481, 768 and 1280 CSS px | D-03 confirmed fixed |
| R7 · Selected normal-size labels and controls are legible | Three UI states, default/hover controls, gradient samples | D-04 confirmed for measured elements |

## What remains

The Chromium and Firefox functional runs used Linux. Mobile coverage used emulated Chromium viewports. Safari, a physical phone, a screen reader and a native OS input method require separate evidence. The contrast study was scoped to selected normal-size text and controls in light appearance. The large heading on the gradient remains an inconclusive axe finding. The seven hand-selected mutants evaluate the existing assertions for those faults. Each partner still needs to record their own contribution and participate in the demonstration. [Partner record](contributions.md) · [Reproduction instructions](../README.md#run-the-full-check)
