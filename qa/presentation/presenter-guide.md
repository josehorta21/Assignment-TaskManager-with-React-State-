# Presenting “One click completed two tasks”

Open the [editable PowerPoint](task-manager-testing.pptx) to revise the slides and speaker notes. The [PDF](task-manager-testing.pdf) is ready to project. For keyboard navigation, download and open the [standalone HTML slides](task-manager-testing.html). Arrow keys move one slide, Home jumps to the cover and End opens the quality assessment.

The cues below are suggested speaking roles for José and Nha. Each partner should add an observation from their own run and link it in the [contribution record](../contributions.md). Allow about eight minutes, including the live test.

## Before class

Use the QA branch that contains this guide and Node.js 22 or 24. Open two terminals at the repository root. Install dependencies and start the app before presenting.

```sh
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open the local address printed by Vite. If port 5173 is busy, choose a free port and use it consistently. Have the [original browser capture](../evidence/black-box-collision-baseline.png), [component](../../src/TaskManager.jsx) and [WB-06 test](../../tests/TaskManager.test.jsx) open in neighboring tabs. Leave the second terminal at the repository root, ready for Nha. For a remote demonstration, arrange the handoff so both people can operate their part.

## Speaking cues

| Slide | Speaker | What the audience should see or hear |
| --- | --- | --- |
| 1. One click completed two tasks | José | Ask the audience to predict what happens to Outline after clicking Complete on Slides. Introduce Task Manager as an app from an earlier React assignment. |
| 2. What should one click change? | José | Give the test oracle in one sentence. “After I click Complete, the selected row should change, the other row should stay pending, and the count should increase by one.” Explain why the original commit matters when reproducing a defect. |
| 3. When does text become a task? | Nha | Point to 0 and 1. Three typed spaces still leave zero characters after trimming. A single “A” crosses the boundary. Show how the decision table distinguishes ordinary Enter from composition, and how Complete and Undo form a state transition. |
| 4. Watch the untouched row | José | Point to Outline on each side. Both versions added the same two titles with the clock fixed. BB-09 clicked Slides. The baseline completed both rows because two equal IDs matched the update. The corrected counter identifies each row independently. |
| 5. Enter has two jobs | Nha | Ask, “Am I finished choosing a word, or am I finished creating a task?” The first Enter can confirm an IME candidate. In BB-10 the draft remains editable until the second Enter. State that these were simulated events, then mention any physical-input result you personally added. |
| 6. The form spilled past the screen | Nha | Use the two images at equal scale, then the magnified Add Task detail. At a 320 px viewport the 372 px document created 52 px of horizontal overflow. The button’s right edge was 19.52 px past the viewport. Cite the separate contrast result for Complete text, from 2.87:1 to 5.88:1 against a 4.5:1 target. |
| 7. What did coverage actually measure? | José | Explain that source inspection traced the handlers before the team-specific lint rule was added. The recorded review was AI-assisted. Name the V8 denominator, App.jsx and TaskManager.jsx. A middle-row toggle traversed three records and took both ID-match outcomes. |
| 8. Would a bad change be caught? | Nha | Point left for mutation testing. Restoring the clock-based ID in a temporary copy broke WB-06 again. Point right for the independent model. After each of 105 mixed operations, the browser matched its expected ordered rows, labels, draft and total. |
| 9. Three prompts changed the test design | Nha | Read the short quote, then pick one real decision. The timestamp prompt led to a fixed clock and a session-local counter. Random IDs added a global-uniqueness requirement the app did not need. Complete prompts and decisions are in [the AI record](../ai-use.md). |
| 10. Run the confirmation live | Both | Use the steps below. José operates the app, then Nha runs and explains the test. |
| 11. Four findings passed confirmation | Both | José reads the before-and-after totals by suite. Nha distinguishes what still requires direct verification, including Safari, screen readers and native input methods. The automated heading-contrast result over a gradient also remains inconclusive. |

## Live demonstration

1. **José operates the corrected application.** Reload the page. Add `Outline` using Add Task, then type `Slides` and press Enter. Click Complete on **Slides**. Point to **Outline / Pending**, **Slides / Completed** and **1 of 2 tasks completed**. A fresh page load clears the session-local list.
2. **José shows the recorded defect.** Open the [original BB-09 capture](../evidence/black-box-collision-baseline.png). The controlled browser clock had returned the same time for both additions. Completing Slides updated both rows. Compare with the [corrected capture](../evidence/black-box-collision-final.png), taken under the same condition.
3. **Nha executes the confirmation test** in the second terminal.

   ```sh
   npm test -- -t WB-06
   ```

   Expect **one test passed**. The name filter skips the other eight cases. Open WB-06 and point to the clock stub and the two per-row assertions. WB-06 clicks the **first** row, while BB-09 clicked the **second** row. Both expose a loss of row independence if IDs collide.
4. **Nha demonstrates the correction.** Show `id: nextTaskId.current` and the increment after an accepted add. Return to the browser, click Undo on Slides, and read **0 of 2 tasks completed**. Finish with the quality assessment on slide 11.

## Evidence for questions

| If someone asks… | Evidence to show |
| --- | --- |
| Which exact code and browser action caused each defect? | [Defect register](../defects.md) with the expected result, actual result, correction and retest |
| Did the suite detect intentional mistakes? | [Mutation study](../mutation.md) with all seven changes and the assertions that detected them |
| Which action sequences ran? | [State-model evidence](../state-model.md) with the three seeds and replay command |
| Which widths and page states were tested? | [Reflow study](../reflow.md) with six widths, three page states and exact element coordinates |
| Did every accessibility question receive a definitive answer? | [Contrast assessment](../contrast.md) with measured states, gradient evidence and the outstanding heading check |

If live execution fails, identify the [original test output](../evidence/white-box-baseline.txt), [corrected test output](../evidence/white-box-final.txt) and browser screenshots as recorded evidence. Arrange a live rerun to satisfy the demonstration requirement.
