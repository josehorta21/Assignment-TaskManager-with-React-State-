# Would the tests catch a regression?

This report records the [original audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned study workspace, see the [current verification and evidence](workspace-release.md).

The reference build passed all nine component tests. The same suite detected **7 of 7 deliberately introduced faults** in `src/TaskManager.jsx`. Each run changed a single behavior in an isolated copy of the corrected application. These experiments examine the strength of the test assertions and do not add to the count of defects found in the application.

| Mutant | Fault introduced | Test that failed | Observed mismatch |
| --- | --- | --- | --- |
| M01 | Allow a whitespace-only title | WB-02 | The task list gained a row. |
| M02 | Store the original title without trimming it | WB-03 | The saved title retained its leading and trailing spaces. |
| M03 | Leave the submitted title in the input | WB-03, WB-07 | The draft remained visible after submission. |
| M04 | Return to clock-based IDs | WB-06 | Completing the first of two same-clock tasks also completed the second. |
| M05 | Toggle every task | WB-05, WB-06 | A neighboring task lost its Pending state. |
| M06 | Ignore the active-composition flag | WB-07 | A composing Enter created a row. |
| M07 | Ignore the processing-key fallback | WB-09 | A processing-key Enter created a row. |

## Reproduce the experiment

The [audited revision](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07) reproduces the nine-case baseline above. The same command on the workspace branch exercises its expanded suite. From the project root:

```sh
npm ci
node qa/mutation.mjs
```

The [runner](mutation.mjs) copies the source, configuration and tests to a fresh temporary directory for each run. Each copy uses the installed dependencies. Before mutation, it requires a green reference run. Each mutation must match exactly one source location, and the test inventory must stay the same throughout. A mutant is killed when a test expectation fails, including a required element lookup. A timeout, collection error or unexpected runtime failure interrupts scoring. A mutant survives if all tests pass. The score is the number killed divided by the seven applied mutants.

On the workspace branch the default output is `.qa-results/mutations.json`. A positional path overrides that destination, for example `node qa/mutation.mjs /tmp/ad361-mutations.json`. The runner exits with a failure status if a selected mutant survives.

The [recorded output](evidence/mutation-results.json) contains the reference source digest, exact edits, failing test IDs, first line of each failure, runner versions and total. The score applies only to this hand-selected set of React behaviors. CSS layout, native input methods and faults outside this component require separate evidence.
