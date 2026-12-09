# Static review

## Manual review of the original component

**Review target.** [TaskManager.jsx at 2fd99fe](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/2fd99fe9c6d09f6c7e5fb36756bca241d5368754/src/TaskManager.jsx). The inspection traced a title from the input through storage and rendering, then traced a completion click back to the stored row. This is an AI-assisted source reading. Nha later inspected the ID correction and WB-06 as part of her [review of the shared QA branch](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1#pullrequestreview-6235373603).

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

## Current review of persistence and cross-tab edits

This AI-assisted review traced the upgraded component and its storage hook. The [contribution record](contributions.md) identifies the observations made by each partner.

| Source location | Finding from the current source | Confirmation |
| --- | --- | --- |
| `readSavedTasks` and `usePersistentTasks` in [usePersistentTasks.js](../src/usePersistentTasks.js) | Loading performs no writes. An unreadable or unsupported record keeps its original bytes. A failed write keeps the edited list in memory and sets the flag that displays the storage warning. | PS-02a–c, PS-04, PS-05 and WB-23 |
| `setTasks`, its `allocateId` callback and `addTask` | With Web Locks, each change reads the latest stored list, applies the update and writes inside one lock. The lock is released in a later task so Firefox can publish the change before the next writer reads. The highest issued ID survives deletion and reload. A delayed storage notification rereads the live key. Simultaneous writes lack that cross-tab guarantee when locks are unavailable. | PS-06, PS-07, PS-10, PS-11 and [WF-10 after the Firefox fix](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/8) |
| `toggleTaskCompletion`, `removeTask` and `restoreTask` in [TaskManager.jsx](../src/TaskManager.jsx) | A stale **Complete** click requests the completed state for its row. Deletion captures the row and neighbors from the revision actually updated. Undo uses a surviving neighbor to restore position and keeps a remotely updated title. | WB-14, WB-21 and WB-24 |

ESLint 9.39.1 reported **zero errors and zero warnings** across the four production JavaScript and JSX files with `npm run lint`. Run the focused behavioral checks with `npm test -- tests/Persistence.test.jsx tests/TaskManager.upgrade.test.jsx`. [Persistence tests](../tests/Persistence.test.jsx) · [Component regressions](../tests/TaskManager.upgrade.test.jsx)
