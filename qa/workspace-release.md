# Study workspace release assessment

**Team:** José Antonio Horta Herrera and Nha Pham

The [study workspace](../README.md#try-the-study-workspace) is ready for a classroom demonstration. A student can rename a task, see it move between Pending and Completed, restore it after deletion, and recover the saved list after a reload. The [product revision](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/1479fb427c54359ae268d7e981a90a90049397c2) extends José’s existing React application. The [original audit](quality-report.md) retains the separate before-and-after evidence for its four defects.

## Results on the expanded application

| Check | Observed result | Evidence |
| --- | --- | --- |
| Core browser regression | 10/10 original cases passed in Chromium and 10/10 in Firefox. Under a fixed clock, completing one same-tick task left its neighbor pending. | [Chromium](evidence/workspace-regression-chromium.json) · [Firefox](evidence/workspace-regression-firefox.json) |
| Workspace scenarios | 12/12 passed in each engine. Each report includes expected and observed values at 44 checkpoints. The two engines ran the same scenarios. | [Chromium](evidence/workspace-chromium.json) · [Firefox](evidence/workspace-firefox.json) |
| Internal paths | 39/39 passed across four test files. Tests include edit validation, cancel, one-step recovery, stale controls, storage failures, ID allocation, and the application entry point. | [Run transcript](evidence/upgrade-white-box.txt) · [Automated tests](../tests) |
| V8 source coverage | 366/366 statements, 172/172 branches and 34/34 functions executed. The denominator is the four production JavaScript/JSX files. | [Per-file summary](evidence/upgrade-coverage/summary.txt) · [LCOV](evidence/upgrade-coverage/lcov.info) |
| Test sensitivity | All seven deliberately reintroduced core faults were detected. A separate controlled change to the stale Complete action made WB-21 fail. | [Mutations](evidence/upgrade-mutations.json) · [WB-21 failing trace](evidence/upgrade-stale-action.txt) |
| Narrow layouts and state changes | 18/18 combinations of width and list state fit. All 105 seeded state transitions also matched the independent list model. | [Responsive measurements](evidence/workspace-reflow.json) · [Model results](evidence/workspace-state-model.json) |
| Automated accessibility | Eight states at 320 and 1280 CSS px produced 16 axe scans. Across those scans the default enabled WCAG A/AA rules reported zero violations and zero incomplete results. | [Rule inventory and results](evidence/workspace-accessibility.json) · [Rendered contrast measurements](evidence/workspace-contrast.json) |
| Source inspection and delivery | ESLint reported zero warnings and errors. Vite built the production site. The standalone HTML opened from disk with network access disabled, completed its edit/delete/restore journey, then reloaded with both tasks intact. | [Source review](static-review.md) · [Offline test](portable-demo.py) · [Standalone app](demo/task-manager-demo.html) |

The [GitHub workflow](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/actions/workflows/ad361-qa.yml) runs the same verification on pull requests and attaches the full raw reports, including instruments, build output and the generated standalone HTML. Local reproduction commands are in the [README](../README.md#run-the-full-check).

## Show an edge case live

Open two tabs at the same local app address. In tab A, add **Review slides** and start editing its title. In tab B, delete that same task and add **Submit slides**. Return to tab A. The stale editor should close and **Submit slides** should retain its own title. This checks a failure a summary counter alone could miss. See WF-11 in the browser reports for the observed sequence.

## Boundaries of the result

- Storage belongs to a browser profile and origin. Same-origin tabs synchronize through storage events. Web Locks serialize simultaneous writes where supported. Without Web Locks, simultaneous changes in different tabs have best-effort ordering. Two edits to the same title use the last saved title.
- If storage is unreadable, blocked or full, the app warns that changes last only in the current tab. It preserves unreadable data. Undo deletion retains the most recent removal in that tab until it is used, replaced or the page reloads.
- Linux Chromium and Firefox covered the functional journeys. Chromium viewport emulation covered mobile widths. Physical phones, Safari, screen readers and native input-method behavior still need independent observations.
- José and Nha each need to record their own tests, commits, pull requests and presentation participation in the [contribution record](contributions.md).
