# White-box testing

This report records the [original audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned study workspace, see the [current verification and evidence](workspace-release.md).

The test suite mounts the real React application in jsdom and exercises the event handlers and state updates in `src/TaskManager.jsx`. The paths were selected from the guard in `addTask`, keyboard dispatch, the matching and nonmatching arms of the completion update, the list renderer, and the progress counter. Each case starts with a fresh mount. Only the clock is controlled in the two identity-related cases.

## Reproduce the results

The nine-case results below belong to the [audited revision](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). The workspace branch includes additional tests. From the root of the revision being checked, use Node.js 22 or 24 and run:

```sh
npm ci
npm test
npm run coverage
npm test -- -t WB-06
```

The last command selects the row-independence regression. On the workspace branch, coverage is written to `.qa-results/coverage/`. The dependency lock pins the test runner and coverage provider to Vitest 3.2.6. The recorded execution used Node.js 24.22.3, npm 11.19.1, React 18.3.1, Testing Library React 16.3.0 and jsdom 26.1.0 on Linux x86-64.

## Paths and observed results

| Case | Internal path exercised and assertion | Original | Corrected |
| --- | --- | --- | --- |
| WB-01 | The empty collection passes through the zero-length count and selects the empty-state render. No rows or summary appear. | Pass | Pass |
| WB-02 | An all-space title takes the early return. The list stays empty and the draft remains in the input. | Pass | Pass |
| WB-03 | A padded title takes the append path. The test checks the trimmed title, cleared input, pending control and singular summary. | Pass | Pass |
| WB-04 | With one row, toggling and undoing run the matching update twice. The count changes from zero to one and back to zero. | Pass | Pass |
| WB-05 | With three rows, toggling the middle row runs both arms of the ID comparison. The first and last stay pending and the summary shows one of three. | Pass | Pass |
| WB-06 | Two additions receive the same wall-clock reading, then the first is completed. The second must stay pending. | Fail — second row also completed | Pass |
| WB-07 | An Enter event with `isComposing=true` must preserve the draft. A later ordinary Enter commits it exactly once. | Fail — composing Enter created one row | Pass |
| WB-08 | The non-Enter branch receives Escape. The typed title remains a draft and zero rows appear. | Pass | Pass |
| WB-09 | Enter with `keyCode=229` and `isComposing=false` exercises the processing-key fallback. The draft must remain editable. | Fail — processing Enter created one row | Pass |

**Loop boundaries.** The completion counter operates on zero, one and three records in WB-01, WB-04 and WB-05. The task-list renderer skips the empty state and traverses one or three records. The toggle callback is reachable from a rendered row, so its update loop has one- and three-iteration cases. WB-05 makes its match occur between two nonmatches.

**Statement and branch evidence.** V8 reported 85 of 85 statements, 35 of 35 branches, 8 of 8 functions and 85 of 85 lines for `src/App.jsx` and `src/TaskManager.jsx` combined. These figures describe V8's instrumented counts for those two files. Browser mounting in `main.jsx`, styles, build configuration and platform behavior are outside the coverage denominator. Real Chromium execution is documented in [Black-box testing](black-box.md).

- [Test implementation for the nine-case audit](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/e7b71204994d2b066220b2fbe4202f4513de5f07/tests/TaskManager.test.jsx)
- [Workspace version](../tests/TaskManager.test.jsx), which extends WB-06 to complete the second row, undo that change and complete the first
- [Original run, 6 of 9 passed](evidence/white-box-baseline.txt)
- [Corrected run with coverage, 9 of 9 passed](evidence/white-box-final.txt)
- [Coverage table by source file](evidence/coverage/summary.txt)
- [Machine-readable coverage with line and branch hits](evidence/coverage/lcov.info)

The original application source came from commit `2fd99fe9c6d09f6c7e5fb36756bca241d5368754`. Both test runs used the same suite and tools. The saved transcripts replace the local working directory with `<project>` and omit npm's local proxy-configuration notice.
