# Static review

## Manual review of the original component

**Review target.** [TaskManager.jsx at 2fd99fe](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/2fd99fe9c6d09f6c7e5fb36756bca241d5368754/src/TaskManager.jsx). The inspection traced a title from the input through storage and rendering, then traced a completion click back to the stored row. This is an AI-assisted source reading. José and Nha can independently review the cited lines and record their observations in their pull requests.

| Baseline lines | Inspection question | Finding and recommended action | Disposition |
| --- | --- | --- | --- |
| 12–22, 25–30, 75–86 | Can two independent rows respond to a single click? | D-01. Both the React list key and the toggle predicate use the creation timestamp. If two reads return the same value, both rows match the predicate. Assign an independent ID to each accepted add. | Corrected. BB-09 and WB-06 exercise two rows under a fixed clock. |
| 34–40, 57–64 | Does every Enter keydown represent an instruction to add? | D-02. The handler reads the key alone. An input method can send Enter to confirm an unfinished text composition. Inspect composition state before dispatching the add. | Corrected. BB-10 and WB-07 exercise the composing event. |
| 12–22 | Can whitespace create an unnamed task? | The early return rejects a title whose trimmed length is zero. Accepted titles are trimmed before storage, and only an accepted add clears the input. | Retained. |
| 25–31, 42, 48–53 | Can the summary drift away from the list? | The count is derived from the same task array on each render. The toggle copies the matching object and preserves the others when IDs are distinct. | Retained. Unique IDs are a precondition of row isolation. |

## Automated static analysis

The same ESLint configuration was applied to the original and corrected contents of all three JSX files under `src/`. It enables React's recommended checks and JSX-runtime settings alongside undefined-variable, unused-variable and unreachable-code checks. A project-specific `no-restricted-syntax` rule flags exactly `id: Date.now()` in the task component. This rule was added **after** inspection identified the identity problem. It guards against reintroducing that expression. The keyboard defect required inspection and a behavioral test.

| Check | Original 2fd99fe | Corrected source |
| --- | --- | --- |
| src/TaskManager.jsx | 1 error, 0 warnings. Line 16, column 11 assigns the timestamp as an ID. | 0 errors, 0 warnings |
| src/App.jsx and src/main.jsx | 0 errors, 0 warnings | 0 errors, 0 warnings |

The reports include tool versions, file digests and the ESLint diagnostic. [Baseline report](evidence/static-baseline.json) · [Corrected report](evidence/static-final.json) · [ESLint configuration](../eslint.config.js) · [Defects and confirmation evidence](defects.md)

## Reproduce

From the repository root, run `npm ci`. The following commands use the same local ESLint installation and rule set. The original component returns exit code 1 because the finding is present. The corrected source returns exit code 0.

```bash
git show 2fd99fe9c6d09f6c7e5fb36756bca241d5368754:src/TaskManager.jsx |
  ./node_modules/.bin/eslint --stdin --stdin-filename src/TaskManager.jsx --max-warnings=0
npm run lint
```
