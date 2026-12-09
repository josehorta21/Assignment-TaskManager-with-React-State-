# One click completed two tasks

**José Antonio Horta Herrera and Nha Pham**
AD361 · Application Testing

[Presentation PDF](task-manager-testing.pdf) · [Editable PowerPoint](task-manager-testing.pptx) · [Offline HTML presentation](task-manager-testing.html)

## Evidence shown in the presentation

| Slides | Finding | Supporting evidence |
| --- | --- | --- |
| 1–4 | In the original app, two tasks created at the same clock reading shared an ID. Completing Slides also completed Outline. After the fix, only Slides changed and the total was one of two. | [Original browser capture](../evidence/black-box-collision-baseline.png) · [Corrected capture](../evidence/black-box-collision-final.png) · [Browser test design](../black-box.md) |
| 5 | A composing Enter key preserved the draft in the simulated browser check. A separate Enter submitted it. | [BB-10 results](../black-box.md#executed-cases) |
| 6 | A 320 px viewport exposed horizontal overflow. The audit also measured insufficient contrast on task controls. | [Reflow study](../reflow.md) · [Contrast measurements](../contrast.md) |
| 7–9 | The audit covered both original components, detected seven deliberate faults and compared 105 observed states with an independent model. | [White-box results](../white-box.md) · [Mutation testing](../mutation.md) · [State model](../state-model.md) · [AI prompt record](../ai-use.md) |
| 10 | The corrected browser capture shows Outline pending and Slides completed. The current WB-06 regression test sets a fixed clock, completes the second row, undoes it and completes the first row. | [Corrected browser result](../evidence/black-box-collision-final.png) · [WB-06 implementation](../../tests/TaskManager.test.jsx) · [Verified run](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/runs/48241114525) |
| 11 | Four findings from the original audit passed confirmation. The audit identified outstanding platform and accessibility checks. | [Technical assessment and limitations](../quality-report.md) |
| 12 | Nha restored a deleted, completed task on Windows with Brave. After refresh, Slides was second, still completed, and the count was one of four. All six checkpoints in that workflow passed. | [Nha’s December 7 screenshot](../evidence/nha-rerun-2026-12-07.png) · [Manual observations](../black-box.md#hands-on-check-delete-and-undo-nha-pham) · [Independent automated replay](../pr6-verification.md) |
