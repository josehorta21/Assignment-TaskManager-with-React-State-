# Partner contributions and review record

**Team:** José Antonio Horta Herrera ([@josehorta21](https://github.com/josehorta21)) and Nha Pham ([@nhapham03](https://github.com/nhapham03)).

The AI-assisted QA [pull request #1](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/pull/1) was opened under José's GitHub account. GitHub sent a collaborator invitation to Nha. The invitation and automated test output establish the starting point for teamwork.

The [April development commit](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/commit/2fd99fe9c6d09f6c7e5fb36756bca241d5368754) documents José's earlier application. The QA branch contains an AI-assisted implementation and execution record prepared at José's request. The entries below describe work for the students to carry out and record under their own accounts. An assignment or speaking cue is not evidence of completed work.

| Team member | Proposed hands-on contribution | Evidence to add after participation |
| --- | --- | --- |
| José Antonio Horta Herrera | Inspect the ID fix against the original source, confirm row independence on his Mac, and explain how the clock fixture works. Review Nha's PR and revise the final assessment using her results. | His dated observations, browser version, a personally authored commit or PR update, and link to his review. |
| Nha Pham | Independently review the Enter handler and execute BB-10 with a physical IME. Add a new case such as a canceled composition followed by editing and ordinary Enter, with an explicit oracle. Update the test documentation and corresponding slide from her own findings. | Her case design, actual result, environment, commits, PR, and review of the original QA changes. |
| Both | Rehearse and deliver the paired demo. Each person operates the app or test runner and explains one finding. Agree on remaining limits before submission. | Presentation date, final slides, and the agreed quality decision. |

### Suggested independent IME check

On macOS with Japanese – Romaji enabled, start with an empty list. Type `nihon`, press Space and select 日本. Press Return once to confirm the candidate. At this point the input should still contain 日本 and the list should be empty. Press Return again after composition ends. Expect one Pending 日本 row and a summary of 0 of 1. Record the actual event behavior, OS, browser version and input method even if it differs. A different input method can be used if its candidate-confirmation sequence is documented.

### Recording collaboration on GitHub

José and Nha can each branch from the QA changes, commit their own observations, tests or edits and open a PR in their own account. Target the branch containing the QA source when adding follow-up tests. If Nha forks the public repo, her PR can target the same branch from her fork. For example, a partner PR title could be “Verify task entry with a physical Japanese input method.” Include the steps, actual result, associated case, and what changed in the report or slides.

| Member | Date | Commit or PR | Independent test or document change | Review or demo evidence |
| --- | --- | --- | --- | --- |
| José Antonio Horta Herrera | Pending student verification | Pending personal follow-up | Pending | Pending |
| Nha Pham | Pending student verification | Pending personal follow-up | Pending | Pending |
