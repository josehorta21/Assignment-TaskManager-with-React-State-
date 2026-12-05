# Presenting Task Manager

Open [the slides](task-manager-testing.pdf) or download and open [the HTML presentation](task-manager-testing.html) in a browser. The HTML includes the images and works offline. Use the arrow keys to move, Home for the cover and End for the conclusion. Update the HTML with the team's final observations, then print it to PDF in landscape with backgrounds enabled, margins disabled, and browser headers and footers off.

The roles below are a suggested rehearsal plan. Both partners should replace the cues with observations from their own testing and record their work in [the contribution summary](../contributions.md). Allow around eight minutes for a full rehearsal, depending on the discussion.

## Prepare the live demo

Use the QA version of the repository that contains this guide, Node.js 22 or 24 and two terminals open at the repository root. Install dependencies before class.

```sh
npm ci
```

In the first terminal, start the application on a fixed loopback port. Open the address Vite prints. If the port is already occupied, stop the other local process or choose another port consistently.

```sh
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Set aside a browser tab with [the original browser failure](../evidence/black-box-collision-baseline.png), the source of [the confirmation test](../../tests/TaskManager.test.jsx) at WB-06, and [the corrected component](../../src/TaskManager.jsx) at `nextTaskId`. If both partners present remotely, arrange screen sharing so each can operate either the application or the test runner. A fresh page load clears tasks in this application.

## Speaking cues

| Slide | Speaker | Suggested cue |
| --- | --- | --- |
| 1. Task Manager | José | “This is a React application from an earlier assignment. Its main promise is easy to state. When I complete a task, only that task should change.” |
| 2. Test plan | José | Explain why the neighboring row matters. A tester who checks only that a click did *something* could miss an incorrect update. The original commit and predefined expectations made before-and-after comparisons possible. |
| 3. Black-box design | Nha | Compare three spaces with one visible character. Explain why the field can have a positive raw length and still be an empty title after trimming. Then name the two independent observations during a toggle: row status and total. |
| 4. D-01 | José | Point to Outline in both browser crops. BB-09 controls the clock and clicks Slides. The baseline updated both rows because both IDs were equal. Explain how allocating one ID per successful add removes the dependency on time. |
| 5. D-02 | Nha | Explain why Enter can mean “accept this text candidate.” In the original, the first Enter already added a task. The corrected handler checks the composition flag or processing key code and waits for a separate submission. Discuss any native IME evidence the team adds before presenting. |
| 6. Mobile usability | Nha | Point to the left edge of the title field in the 320 px captures. Compare the 52 px overflow at a 320 px viewport with the corrected 320 px width. Explain that readable button text required a separate contrast test. The ratios on the slide apply to the Complete button. |
| 7. Code and coverage | José | Walk through the guard, match/nonmatch branch and list traversal. The middle-row case visits both matching and nonmatching entries. The coverage denominator contains App.jsx and TaskManager.jsx. Source inspection identified the need for a focused ESLint rule. |
| 8. Test strength | Nha | Explain how M04 deliberately reintroduced clock-based IDs in an isolated copy. WB-06 failed as expected. Then contrast that experiment with the reference model, which predicted every row and the total after 105 mixed actions. Seven handpicked mutants and three seeds bound those claims. |
| 9. AI-assisted testing | Nha | Pick a prompt from [the AI record](../ai-use.md). Describe a suggestion that was kept, changed or rejected, and point to the browser or V8 evidence that supports the decision. |
| 10. Live demo | Both | Follow the sequence below. Each partner operates the app or the runner and explains the observation. |
| 11. Assessment | Both | José compares the Chromium and Firefox functional results. The original failed the same two cases in both browsers. Nha explains the tested reflow and contrast scope, then shares any independent physical-input check she has personally executed and documented. |

## Live sequence

1. **José operates the app.** Reload the local page and add `Outline` with the button. Add `Slides` with Enter. Click Complete on **Slides**. Read the two statuses and the summary: Outline pending, Slides completed, 1 of 2. This shows normal use.
2. **José opens the saved baseline capture.** Explain the special setup used in BB-09. The browser clock returned the same time for both additions. With the original code, clicking Slides completed both rows. Compare the [original](../evidence/black-box-collision-baseline.png) and [corrected](../evidence/black-box-collision-final.png) browser captures. These are recorded results.
3. **Nha executes the confirmation test live** in the second terminal.

   ```sh
   npm test -- -t WB-06
   ```

   The filtered run should show **one test passed**. Other cases are skipped by this name filter. Open WB-06 and point to the two independent assertions. This component test toggles the **first** row, while BB-09 toggles the **second**. Both check that the neighboring row stays pending when the clock repeats.
4. **Nha shows the correction and returns to the app.** In the component, find `id: nextTaskId.current` and the increment after task construction. Click Undo on Slides and confirm the summary returns to 0 of 2. End on slide 11.

For questions about the two failure mechanisms, open [the defect reports](../defects.md). For a full rerun of the nine component cases, run `npm run coverage` and show the [per-file summary](../evidence/coverage/summary.txt).

If the presentation device cannot run a live command, show the [original test output](../evidence/white-box-baseline.txt) and [corrected test output](../evidence/white-box-final.txt) alongside the two saved browser captures. Identify those as recorded evidence, and arrange a live rerun to meet the demonstration requirement.


## Evidence for discussion

| If the class asks about… | Show… |
| --- | --- |
| Why coverage alone is insufficient | [Mutation results](../mutation.md). Every proposed change has an ID and killing test. They are deliberate temporary changes rather than new defects found in the app. |
| Why repeated actions matter | [Model-based checks](../state-model.md). The selected seeds include duplicate titles and mixed adds, completions and undos. The recorded JSON preserves the steps for each seed. |
| Which viewport sizes and controls were checked | [Reflow study](../reflow.md). Six widths from 320 to 1280 CSS px were each tested with an empty list, ordinary titles and long titles. |
| What the contrast result establishes | [Corrected contrast measurements](../evidence/contrast-final.json). Discuss the tested text, control state, theme and browser. Axe marked the heading over a gradient inconclusive. See [the contrast assessment](../contrast.md) for the separate screenshot samples and remaining checks. |
