# Task Manager · AD361 final testing project

A small study workspace for writing tasks, editing their titles, and tracking what is still pending. The list survives a page reload in the same browser. Filter by status, complete a row, or remove it and undo the last deletion. José built the [original React assignment](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754) before AD361.

**Team:** José Antonio Horta Herrera and Nha Pham. [Submission index](#submission-index) · [Classroom slides (PDF)](qa/presentation/task-manager-testing.pdf) · [Partner contributions](qa/contributions.md)

## Try the study workspace

[Download the standalone app](qa/demo/task-manager-demo.html?raw=true), save it as `task-manager-demo.html`, then open the file in a browser. It includes the entire app and works offline. For two-tab use, open both tabs at the same local server address so they share an origin.

In the two-task regression, completing **Slides** leaves **Outline** pending and the total at **1 of 2 tasks completed**. In Nha’s Windows run, restoring a deleted task and reloading brought **Slides** back in second place, still completed, with a **1 of 4** total. [Recorded browser results](qa/black-box.md) · [Windows capture after reload](qa/evidence/nha-rerun-2026-12-07.png)

![Desktop study workspace showing one completed task and three pending tasks](qa/evidence/study-workspace-desktop.png)

[Mobile layout](qa/evidence/study-workspace-mobile.png) · [Verified release results](qa/workspace-release.md)

## Start the application

Use Node.js 22 or 24. The [Windows compatibility record](qa/defects.md#d-05--windows-test-setup-failure-with-reported-node-26130-nha-pham) documents Nha’s Node 26.13.0 test environment and verified workaround.

```sh
git clone https://github.com/josehorta21/Assignment-TaskManager-with-React-State-.git task-manager-final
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

Coverage output is written to `.qa-results/coverage/`. For a single confirmation test, run `npm test -- -t WB-06`. For the Chromium suite, follow the [browser setup and execution instructions](qa/black-box.md#rerun-the-browser-suite).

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

The [quality assessment](qa/quality-report.md) links findings, raw evidence, requirements and outstanding checks. The [defect register](qa/defects.md) links the four original issues and records Nha’s Windows test-environment failure and the Firefox two-tab write loss fixed in [PR #8](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/8). The screenshots show the actual UI before and after a single toggle and before and after the mobile layout fix. [Nha's manual Delete and Undo check](qa/black-box.md#hands-on-check-delete-and-undo-nha-pham) and the [PR #6 verification](qa/pr6-verification.md) add independent observations and a reproducible review record.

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
| Defect management | [Original defects, Windows test environment and Firefox concurrent writes](qa/defects.md) |
| Focused AI use | [Original review prompts and Nha's formatting/requirements record](qa/ai-use.md) |
| Assessment and presentation | [Quality report](qa/quality-report.md) · [Editable PowerPoint](qa/presentation/task-manager-testing.pptx) · [Classroom PDF](qa/presentation/task-manager-testing.pdf) · [Offline presentation](qa/presentation/task-manager-testing.html) |
| Team participation and demonstration | [Partner contribution record](qa/contributions.md) · [Presentation evidence](qa/presentation/presenter-guide.md) |

## Application structure

The entry point `src/main.jsx` mounts `App.jsx`, which renders the task workspace. `TaskManager.jsx` controls filters, inline editing and single-step undo. `usePersistentTasks.js` validates locally stored data and coordinates updates between tabs on the same origin. Vite builds the app, Vitest exercises internal code paths, and Playwright drives the production interface. Run `npm run build:demo` to regenerate the portable app in `dist/task-manager-demo.html`.
