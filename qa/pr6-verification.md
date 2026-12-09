# PR #6 verification record

**Inspection date:** 2026-12-06. **Reviewed head:** [`802f9d0248ea1f06dc547da6d9dd6077a772cd42`](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/802f9d0248ea1f06dc547da6d9dd6077a772cd42).

The automated review reproduced WF-05 successfully and confirmed the six checkpoints in Nha Pham's Delete and Undo workflow. These checks were executed by the assistant during review. Nha's Windows/Brave observations remain her separately reported manual evidence. This record describes the inspected revisions before the integration follow-up; the [partner record](contributions.md) links the subsequent integration and Nha’s dated rerun.

## Focused production-build replay

The reviewed head was built with `npm run build` and served through Vite production preview. The replay used Linux, Node **v24.22.3**, Chromium **133.0.6943.0**, and Playwright **1.62.0**. Existing installed dependencies were reused; `package.json` and `package-lock.json` were unchanged from `ad361/final-qa` at `5254579a1435bbf7d55072299331add1425cdfd5`.

| Check | Recorded result | Execution time (UTC) |
| --- | --- | --- |
| Existing automated WF-05 | **1/1 workflow passed**, including all six assertions | 2026-12-06 20:15:11 |
| Replay of Nha's exact task sequence | **6/6 checkpoints passed** within one workflow | 2026-12-06 20:15:12 |

The existing WF-05 also verified focus after deletion, keyboard activation of Undo deletion, consumption of the undo action, and focus returning to the All filter. Its reload assertion checks restored order. The exact-sequence replay additionally checked the individual task statuses and the summary after reload.

| Step | Observed result |
| --- | --- |
| Add Outline, Slides, Review | All three pending, in that order; **0 of 3** completed. |
| Complete Slides | Only Slides completed; **1 of 3**. |
| Delete Slides | Outline and Review remain; Undo deletion available; **0 of 2**. |
| Add Rehearse | Outline, Review, Rehearse; Undo deletion still available; **0 of 3**. |
| Undo deletion | Outline, Slides, Review, Rehearse; only Slides completed; **1 of 4**; undo consumed. |
| Refresh | The same order, statuses and **1 of 4** summary persist. |

The complete expected and actual values are preserved in [the verification JSON](evidence/pr6-wf05-review.json). No functional failure was observed in this scope. The six manual checkpoints are not six independent test cases.

## Verified GitHub Actions evidence

[Run 47648273744](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/47648273744) succeeded. Its job was `146078188281`; the downloaded evidence artifact was `15986674793`. This run tested synthetic merge `7331ea3221c4652345e2b1d2871806c21558286e`, combining the inspected PR head with then-`main` at `2fd99fe9c6d09f6c7e5fb36756bca241d5368754`. Its result does not describe a later retargeted or updated revision.

| CI scope | Verified result |
| --- | --- |
| Runtime | Ubuntu Linux; Node **v22.23.5**; npm **10.9.9**. |
| Component tests | **39/39 passed** across four test files. |
| Instrumented coverage | **100% statements, branches, functions and lines** across `App.jsx`, `TaskManager.jsx`, `main.jsx` and `usePersistentTasks.js`; 366/366 statements and 172/172 branches. |
| Chromium **151.0.7922.34** | **10/10** original black-box cases and **12/12** workspace cases, including WF-05. |
| Firefox **153.0** | **10/10** original black-box cases and **12/12** workspace cases, including WF-05. |

The JSON records the artifact checksum and each browser's WF-05 observations. Coverage describes the four instrumented source files and does not establish universal platform compatibility.

## Scope of the December 6 evidence

Nha's [manual record at the inspected head](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/802f9d0248ea1f06dc547da6d9dd6077a772cd42/qa/black-box.md#hands-on-check-delete-and-undo-nha-pham) identifies Windows 11 Pro, Brave, `npm run dev`, and a fresh private window. Her exact Brave version and original tested commit SHA were not recorded. The Linux replay and CI results do not supply those missing details.

The [D-05 failure screenshot](evidence/nha-windows-node-failure.png) supports the observed Windows test-environment failure. Successful post-workaround output was not attached to the inspected revision, and the reviewer did not rerun that Windows environment. Its resolution therefore remains distinct from the successful browser workflow and Linux CI results. On December 7 Nha attached the successful Windows test and coverage output in [PR #7](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/7). The [defect register](defects.md) links both observations.
