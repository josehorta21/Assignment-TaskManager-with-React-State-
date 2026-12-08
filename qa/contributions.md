# Partner contributions and review record

**Team:** José Antonio Horta Herrera ([@josehorta21](https://github.com/josehorta21)) and Nha Pham ([@nhapham03](https://github.com/nhapham03)).

The [April development commit](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754) documents José's earlier application. The QA implementation and execution record were prepared with AI assistance at his request and are tracked in [PR #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1). On December 6, Nha recorded her own Windows observations and submitted four commits in [PR #6](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/6).

This record describes observed participation and available evidence. The posted review outcomes are linked below; the personal Mac check, presentation participation and final team decision still require their own evidence.

## Recorded contributions

| Contributor | Date | Recorded work | Evidence and limits |
| --- | --- | --- | --- |
| José Antonio Horta Herrera | Original application: 2026-04-18; QA work tracked in PR #1; PR #6 comment: 2026-12-06 | Earlier React application and the QA project opened under his account. At his request, the PR #6 review adds automated verification and updates the assessment. | [Original application](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754) · [PR #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1) · [PR #6 verification](pr6-verification.md) · [Posted review comment](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/6#issuecomment-7464899818). The assisted analysis and posted comment do not establish a personal Mac run. |
| Nha Pham | 2026-12-06 | Performed the Delete and Undo workflow on Windows 11 Pro in Brave and reported all six checkpoints passing. Added her contribution record, AI-use record and D-05 test-environment finding. | [Manual observations](black-box.md#hands-on-check-delete-and-undo-nha-pham) · [PR #6](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/6) · [AI-use record](ai-use.md) · [D-05](defects.md). Her original report does not identify the Brave version or tested commit SHA; the separate dated rerun below supplies those identifiers for the later run. |
| Nha Pham | 2026-12-07 (Pacific) | Reran Delete and Undo on Windows 11 Pro / Brave 1.100.62 (Chromium 158.0.8127.108), testing `b23a15de343d448152811d36d9a7dcc65d2cc3f8`. Reported 6/6 checkpoints, attached successful D-05 test/coverage output with the workaround, and formally approved PR #1 after checking lint, tests, WB-06, the ID fix and project documentation. | [PR #7](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/7) · [Follow-up commit ce2e6ae](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/ce2e6ae3d0572aa09566bf5c26161c3691d293b3) · [39/39 test output](evidence/nha-d05-workaround-test.txt) · [Coverage output](evidence/nha-d05-workaround-coverage.txt) · [PR #1 approval](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1#pullrequestreview-6235373603). The dated rerun remains separate from the original December 6 observations. |

### Nha's four original commits

These commits are preserved as her contributions. They were four commits ahead of `ad361/final-qa` at `5254579a1435bbf7d55072299331add1425cdfd5` when first reviewed.

| Commit | Contribution |
| --- | --- |
| [13718fa](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/13718faf9c04eb5de30c8dfb1e53c23fe82e3b6b) | Recorded the manual Delete and Undo result and updated the contribution table. |
| [e7063c4](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/e7063c4b91095fc85e52069e86a3973b640237b6) | Added the PR #6 reference to her contribution record. |
| [890572f](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/890572f26c02ce1440e77447b32547b39389ddb5) | Documented AI assistance with formatting and checking the assignment requirements. |
| [802f9d0](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/802f9d0248ea1f06dc547da6d9dd6077a772cd42) | Reported D-05 and attached the Windows test-setup failure screenshot. |

### Automated verification during review

On December 6, an automated review replay checked a production build at Nha's original PR head, `802f9d0248ea1f06dc547da6d9dd6077a772cd42`, on Linux with Node 24.22.3, Chromium 133.0.6943.0 and Playwright 1.62.0. The existing WF-05 case passed, and a separate replay of her exact six-step sequence passed all six checkpoints, including the order, status and summary after refresh. This is automated review evidence; it is separate from Nha's manual Windows run and José's pending personal Mac observations. [Review record](pr6-verification.md) · [Recorded values](evidence/pr6-wf05-review.json)

The review also inspected [GitHub Actions run 47648273744](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/47648273744) and its artifacts. Ubuntu / Node 22.23.5 passed 39/39 component tests, reported 100% coverage across the four measured production files, and passed 10/10 original browser cases and 12/12 workspace cases in each of Chromium and Firefox. These results do not confirm Nha's reported Node 26 Windows workaround.

## Repeating the independent Delete and Undo check

On a fresh list, add Outline, Slides and Review. Complete Slides, delete it, and add Rehearse. Select Undo deletion, then refresh. Expect the ordered list Outline, Slides, Review, Rehearse with only Slides completed and the count at 1 of 4. Record the date, OS, exact browser version, tested commit, actual order, restored status and counter. WF-05 is the automated reference. The six checkpoints describe one workflow, not six independent test cases. Include what you personally observed, even if it differs.

## Remaining individual and team evidence

- José: record his own Mac observation of row independence, including the tested revision, browser version and actual result. His review comment is linked above; automated execution does not fill this personal-observation entry.
- Nha's requested dated rerun, successful D-05 output and peer review of PR #1 are recorded above. Her presentation participation remains part of the shared item below.
- Both: rehearse and deliver the paired demonstration, with each person speaking and operating the application or test runner. Record the date, final slides, each person's participation and the agreed quality decision after completion.

Follow-up testing and documentation PRs target `ad361/final-qa`. PR #6 carries Nha's original contribution and PR #7 supplies her follow-up evidence; PR #1 is the consolidated review for integration into `main`. Technical integration does not, by itself, establish that the final-project team participation requirements are complete.
