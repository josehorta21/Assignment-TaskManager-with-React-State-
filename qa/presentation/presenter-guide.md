# Presenting “One click completed two tasks”

Open the [editable PowerPoint](task-manager-testing.pptx) to revise the slides and speaker notes. The [PDF](task-manager-testing.pdf) is ready to project. For keyboard navigation, download and open the [standalone HTML slides](task-manager-testing.html). Arrow keys move one slide, Home jumps to the cover and End opens Nha’s Delete and Undo result on slide 12.

**José Antonio Horta Herrera and Nha Pham** share the presentation. Allow about eight minutes. Slides 1–9 and 11 cover the original audit. On slide 10, José explains the corrected two-task result and Nha explains the regression test. Nha’s Windows run closes the presentation on slide 12.

## Before class

Open the slide PDF or PowerPoint. Slides 4, 10 and 12 contain the evidence for the classroom walkthrough. The supporting captures and test reports below are available for questions.

## Speaking cues

| Slide | Speaker | What the audience should see or hear |
| --- | --- | --- |
| 1. One click completed two tasks | José | Ask the audience to predict what happens to Outline after clicking Complete on Slides. Introduce Task Manager as an app from an earlier React assignment. |
| 2. What should one click change? | José | Give the test oracle in one sentence. “After I click Complete, the selected row should change, the other row should stay pending, and the count should increase by one.” Explain why the original commit matters when reproducing a defect. |
| 3. When does text become a task? | Nha | Point to 0 and 1. Three typed spaces still leave zero characters after trimming. A single “A” crosses the boundary. Show how the decision table distinguishes ordinary Enter from composition, and how Complete and Undo form a state transition. |
| 4. Completing Slides also completed Outline | José | Point to Outline on each side. Both versions added the same two titles with the clock fixed. BB-09 clicked Slides. The baseline completed both rows because two equal IDs matched the update. The corrected counter identifies each row independently. |
| 5. Enter has two jobs | Nha | Ask, “Am I finished choosing a word, or am I finished creating a task?” The first Enter can confirm an IME candidate. In BB-10 the draft remains editable until the second Enter. Explain that the recorded test used simulated events. A native input-method run remains unverified. |
| 6. The form spilled past the screen | Nha | Use the two images at equal scale, then the magnified Add Task detail. At a 320 px viewport the 372 px document created 52 px of horizontal overflow. The button’s right edge was 19.52 px past the viewport. Cite the separate contrast result for Complete text, from 2.87:1 to 5.88:1 against a 4.5:1 target. |
| 7. What did coverage actually measure? | José | Explain that source inspection traced the handlers before the team-specific lint rule was added. The recorded review was AI-assisted. Name the V8 denominator, App.jsx and TaskManager.jsx. A middle-row toggle traversed three records and took both ID-match outcomes. |
| 8. Would a bad change be caught? | Nha | Point left for mutation testing. Restoring the clock-based ID in a temporary copy broke WB-06 again. Point right for the independent model. After each of 105 mixed operations, the browser matched its expected ordered rows, labels, draft and total. |
| 9. Three prompts changed the test design | Nha | Explain how the first prompt shaped what to check after a click. The team checked both row labels, their statuses and the total. Another prompt led to holding the clock fixed so the problem could be reproduced. The original wording and decisions are in [the AI record](../ai-use.md). |
| 10. One click changes one task | Both | José points to Outline (Pending) and Slides (Completed) after completing Slides. Nha explains how WB-06 forces both additions to share a clock reading and then checks the rows independently. |
| 11. Four findings passed confirmation | Both | José reads the before-and-after totals by suite. Nha distinguishes what still requires direct verification, including Safari, screen readers and native input methods. The automated heading-contrast result over a gradient also remains inconclusive. |
| 12. Undo restores the task in its original place | Both | José introduces the saved workspace. Nha explains her Windows/Brave check. After she restored Slides and refreshed, it was second and still completed, with one of four tasks complete. José closes. |

## Evidence for the two walkthroughs

**Slide 10.** In the [original capture](../evidence/black-box-collision-baseline.png), completing Slides also completed Outline. In the [corrected capture](../evidence/black-box-collision-final.png), Outline is pending and the summary reads **1 of 2 tasks completed**. Both browser runs used a fixed clock. The [WB-06 component test](../../tests/TaskManager.test.jsx) adds two distinguishable rows with the clock fixed, completes the second, undoes that change and then completes the first. The [recorded output](../evidence/white-box-final.txt) shows the test passing.

**Slide 12.** In her December 7 [Windows/Brave rerun](../contributions.md), Nha began with Outline, Slides and Review. She completed and deleted Slides, then added Rehearse. After Undo deletion and a refresh, the list read **Outline, Slides, Review, Rehearse**. Only Slides was completed. The [automated replay](../pr6-verification.md) separately records the same final order, statuses and count.

## Evidence for questions

| If someone asks… | Evidence to show |
| --- | --- |
| What backs the current release? | [Chromium workspace runs](../evidence/workspace-chromium.json) and [Firefox workspace runs](../evidence/workspace-firefox.json). Each suite records its expected and observed checkpoints. The separate [Vitest run](../evidence/upgrade-white-box.txt) passed all 39 component and storage tests. |
| Which exact code and browser action caused each defect? | [Defect register](../defects.md) with the expected result, actual result, correction and retest |
| Did the suite detect intentional mistakes? | [Mutation study](../mutation.md) with all seven changes and the assertions that detected them |
| Which action sequences ran? | [State-model evidence](../state-model.md) with the three seeds and replay command |
| Which widths and page states were tested? | [Reflow study](../reflow.md) with six widths, three page states and exact element coordinates |
| Did every accessibility question receive a definitive answer? | [Contrast assessment](../contrast.md) with measured states, gradient evidence and the outstanding heading check |

To reproduce WB-06 separately, use the [project setup instructions](../../README.md#start-the-application), then run `npm test -- -t WB-06` from the repository root.
