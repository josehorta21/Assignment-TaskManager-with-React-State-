# Task Manager · AD361 final testing project

A small study workspace for writing tasks, editing their titles, and tracking what is still pending. The list survives a page reload in the same browser. Filter by status, complete a row, or remove it and undo the last deletion. José built the [original React assignment](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754) before AD361.

**Team:** José Antonio Horta Herrera and Nha Pham. [Partner contribution record](qa/contributions.md)

## Try the study workspace

[Download the standalone app](https://raw.githubusercontent.com/josehorta21/Assignment-TaskManager-with-React-State-/ad361/final-qa/qa/demo/task-manager-demo.html), save it as `task-manager-demo.html`, then open the file in a browser. It includes the entire app and works offline. For the two-tab and persistence demonstrations, run the local server below so both tabs share the same origin.

A useful first run is to add **Outline** and **Slides**, complete **Slides**, then select **Pending**. Only **Outline** should remain visible and the total should still read **1 of 2 tasks completed**. Rename **Outline**, delete it and select **Undo deletion**. Reload the page to check the saved title and completion state.

![Desktop study workspace showing one completed task and three pending tasks](qa/evidence/study-workspace-desktop.png)

[Mobile layout](qa/evidence/study-workspace-mobile.png) · [Verified release results](qa/workspace-release.md)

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

## Original defect audit

These before-and-after measurements describe the [audited revision](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). The [study workspace verification](qa/workspace-release.md) covers the expanded application and its current coverage.

| Check | Baseline | Audited revision |
| --- | --- | --- |
| Core UI in Chromium and Firefox | 8/10 in each browser | **10/10 in each browser** |
| Component tests | 6/9 | **9/9** |
| Mobile layout, six widths × three states | 12/18 | **18/18** |
| Complete / Undo text contrast | 2.87:1 / 2.42:1 | **5.88:1 / 6.60:1** |
| Independent state model | Tested on the corrected branch | **105/105** post-action comparisons |
| Mutation testing | Unchanged reference passed 9/9 | **7/7** selected faults detected |

The [quality assessment](qa/quality-report.md) links findings, raw evidence, requirements and outstanding checks. The [defect register](qa/defects.md) links the four original tracked issues and records Nha's additional Windows test-environment finding, D-05. The screenshots show the actual UI before and after a single toggle and before and after the mobile layout fix. [Nha's manual Delete and Undo check](qa/black-box.md#hands-on-check-delete-and-undo-nha-pham) and the [PR #6 verification](qa/pr6-verification.md) add independent observations and a reproducible review record.

## Run the full check

From the cloned QA branch, use Node 22 or 24 and Python 3.12. On macOS or Linux:

```bash
npm ci
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r qa/black-box-requirements.txt
python -m playwright install chromium firefox
python qa/verify.py --output /tmp/ad361-results
```

The runner builds the app, serves the production assets on a temporary local port and writes fresh reports to the requested directory. It runs lint, component tests with coverage, the mutation experiment, both browser engines, workspace journeys, mobile layout, contrast and model-based checks. On a fresh Linux runner, install browser system libraries with `python -m playwright install --with-deps chromium firefox`. GitHub executes the same verification on pull requests and uploads a report bundle. [Automated runs](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/workflows/ad361-qa.yml)

## Submission index

| Deliverable | Repository artifact |
| --- | --- |
| Plan, risks, criteria and requirements | [Test plan](qa/test-plan.md) |
| Source inspection and automated static analysis | [Static review and lint reports](qa/static-review.md) |
| Equivalence partitions, boundary values, decision table and state transitions | [Browser cases, expected/actual results and screenshots](qa/black-box.md) |
| Browser and CSS stress cases | [Model-based testing](qa/state-model.md) · [Mobile reflow](qa/reflow.md) · [Text contrast](qa/contrast.md) |
| Test sensitivity | [Mutation experiment and killing tests](qa/mutation.md) |
| Internal paths, branches and loop iterations | [White-box report](qa/white-box.md) · [Automated tests](tests/TaskManager.test.jsx) |
| Expanded workspace | [Current results and limits](qa/workspace-release.md) · [Persistence, filters, editing and recovery](qa/workspace-journeys.py) |
| Code coverage at the audit milestone | [Coverage summary](qa/evidence/coverage/summary.txt) · [LCOV report](qa/evidence/coverage/lcov.info) |
| Defect management | [Four original tracked defects and the additional Windows test-environment finding](qa/defects.md) |
| Focused AI use | [Original review prompts and Nha's formatting/requirements record](qa/ai-use.md) |
| Assessment and presentation | [Quality report](qa/quality-report.md) · [Editable PowerPoint](qa/presentation/task-manager-testing.pptx) · [Classroom PDF](qa/presentation/task-manager-testing.pdf) · [Offline presentation](qa/presentation/task-manager-testing.html) |
| Team participation and demonstration | [Partner contribution record](qa/contributions.md) · [Presenter guide](qa/presentation/presenter-guide.md) |

## Application structure

The entry point `src/main.jsx` mounts `App.jsx`, which renders the task workspace. `TaskManager.jsx` controls filters, inline editing and single-step undo. `usePersistentTasks.js` validates locally stored data and coordinates updates between tabs on the same origin. Vite builds the app, Vitest exercises internal code paths, and Playwright drives the production interface. Run `npm run build:demo` to regenerate the portable app in `dist/task-manager-demo.html`.
