# Task Manager · AD361 final testing project

This React application lets a user add a task, mark it complete, undo that change and see the completed count. It stores tasks for the lifetime of the page. José previously developed the [original application](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754) for a React assignment. The AD361 branch uses that application to evaluate independent row updates and keyboard submission.

**Team:** José Antonio Horta Herrera and Nha. The [contribution record](qa/contributions.md) distinguishes the prepared QA work from the independent work each partner still needs to document.

## Start the application

Use Node.js 22 or 24. From a terminal:

```sh
git clone --branch ad361/final-qa https://github.com/josehorta21/Assignment-TaskManager-with-React-State-.git task-manager-final
cd task-manager-final
npm ci
npm run dev
```

Open the local URL printed by Vite. In a second terminal, run these commands from the same project folder:

```sh
npm run lint
npm test
npm run coverage
npm run build
```

For a single confirmation test, run `npm test -- -t WB-06`. For the Chromium suite, follow the [browser setup and execution instructions](qa/black-box.md#rerun-the-browser-suite).

## Test results

| Measure | Original | Corrected |
| --- | --- | --- |
| Browser cases | 8/10 passed | **10/10 passed** |
| Component cases | 6/9 passed | **9/9 passed** |
| ESLint findings on production JSX | 1 error | **0 errors** |

Completing one task used to mark a second task complete when both creations had the same timestamp. Enter could also submit a draft during text composition. Both fixes are confirmed under the documented conditions. See the [quality assessment](qa/quality-report.md) for coverage scope and the outstanding physical keyboard check.

## Submission index

| Deliverable | Repository artifact |
| --- | --- |
| Plan, risks, criteria and requirements | [Test plan](qa/test-plan.md) |
| Source inspection and automated static analysis | [Static review and lint reports](qa/static-review.md) |
| Equivalence partitions, boundary values, decision table and state transitions | [Browser cases, expected/actual results and screenshots](qa/black-box.md) |
| Internal paths, branches and loop iterations | [White-box report](qa/white-box.md) · [Automated tests](tests/TaskManager.test.jsx) |
| Code coverage | [Coverage summary](qa/evidence/coverage/summary.txt) · [LCOV report](qa/evidence/coverage/lcov.info) |
| Defect management | [D-01 and D-02 with repro steps, severity and confirmations](qa/defects.md) |
| Focused AI use | [Three complete prompts, decisions and verification](qa/ai-use.md) |
| Assessment and presentation | [Quality report](qa/quality-report.md) · [Slides (PDF)](qa/presentation/task-manager-testing.pdf) · [Slides (HTML)](qa/presentation/task-manager-testing.html) |
| Team participation and demonstration | [Partner contribution record](qa/contributions.md) · [Live demo guide](qa/presentation/presenter-guide.md) |

## Application structure

The entry point `src/main.jsx` mounts `App.jsx`, which renders `TaskManager.jsx`. The component owns the controlled text field and the array of task records. Each accepted task receives an instance-local counter ID. Completion updates use an immutable array map and the summary is derived from the current tasks. Vite builds the application, Vitest exercises component paths, and Playwright drives the running UI.
