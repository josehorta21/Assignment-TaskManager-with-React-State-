# Final technical assessment

**Recommendation.** Use the corrected branch for the classroom demonstration of session-local task entry and completion. The two reported defects were reproduced on the original app and passed confirmation on the corrected version. Native input-method behavior on the partners' own computers remains an open verification item.

| Evidence | Original application | Corrected application |
| --- | --- | --- |
| Chromium public-interface tests | 8 passed, 2 failed | 10 passed, 0 failed |
| Vitest component cases | 6 passed, 3 failed | 9 passed, 0 failed |
| ESLint on the three production JSX files, including the project-specific ID rule | 1 error, 0 warnings | 0 errors, 0 warnings |
| V8 coverage on App.jsx and TaskManager.jsx | Original coverage was not recorded | 85/85 statements, 35/35 branches, 8/8 functions, 85/85 lines |
| Production build | Outside the baseline comparison | `npm run build` succeeded |

The three original component failures map to two defects. Two cases exercise different input signals for the same Enter-handling defect. These counts refer to executed cases within each suite and must not be added together as distinct defects.

## Requirements and evidence

| Behavior | Public-interface evidence | Source-based evidence | Disposition |
| --- | --- | --- | --- |
| R1 Empty state and blank rejection | BB-01 to BB-03 | WB-01, WB-02 | Passed on both versions |
| R2 Normal input, trimming and submission | BB-04 to BB-06 | WB-03, WB-08 | Passed on both versions |
| R3 Only the selected row changes | BB-07 to BB-09 | WB-04 to WB-06 | D-01 corrected. The fixed-time test now preserves the adjacent row. |
| R4 The summary agrees with row states | BB-07 to BB-09 | WB-04 to WB-06 | Confirmed after correcting D-01 |
| R5 Composition and submission are distinct actions | BB-10 | WB-07, WB-09 | D-02 corrected for the tested signals. Physical IME check pending. |

## Limits and release decision

The production app needs no backend. Its list lasts for the mounted session. The browser run used Chromium on Linux and exercised actual DOM controls. The IME inputs in that run were synthesized. Component coverage excludes the entry point and CSS. The results do not establish Safari, Firefox, screen-reader or physical IME behavior. The technical test criteria are met. Team exit remains open until both students record their contributions, independent review and demonstration.

[Browser evidence](black-box.md) · [Component results and coverage](white-box.md) · [Static findings](static-review.md) · [Defect register](defects.md) · [Team record](contributions.md)
