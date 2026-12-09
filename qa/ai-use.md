# AI-assisted testing record

The first three entries document AI-assisted test design for the original audit. The fourth records Nha’s use of AI to format and check her own contribution. Each entry identifies the decisions or observations that followed.

## 1 · Design input partitions and a row-specific oracle

**Complete prompt**

> The AD361 subject is a React task manager with a text input, an Add Task button, per-row Complete/Undo buttons and a completion summary. From those visible behaviors, propose equivalence partitions and boundary examples for a trimmed task title, then a short state-transition sequence that proves independence between two identically titled rows. Specify the observable oracle at each step. Do not assume a maximum length, persistence, or a backend.

**Activity and context.** Black-box design based on the public controls, the title rule and two separately actionable rows. The prompt gives the visible behavior without revealing the internal ID.

**Response and decision.** The reviewer proposed empty-after-trimming and nonempty partitions, the 0/1 boundary, an adjacent two-character input, and checking both row states and the count after toggles. The design accepted the 0/1 boundary, interior-spacing check and row-specific oracle. The suggested four-step sequence was split across BB-07 (Complete/Undo) and BB-08 (two equal titles). The two-character example was left out because BB-05 already covers a longer valid title. No upper limit was invented.

**Verification.** Both versions passed BB-02 to BB-05, BB-07 and BB-08. The distinct same-time case BB-09 still failed on the original. It shows why a successful ordinary duplicate-title case alone cannot establish ID independence under every tested condition. [Design and observations](black-box.md)

## 2 · Reproduce a suspected identity defect

**Complete prompt**

> Review these two lines from the existing React component for functional failure modes: a task gets `id: Date.now()` and its toggle maps all tasks whose id equals the selected id. Design a deterministic reproduction using a real browser and synthetic inputs, explain exactly what would falsify the hypothesis, and suggest a minimal fix that preserves the component’s session-only behavior. Give a reason to accept or reject a random ID generator.

**Activity and context.** Static review, defect isolation and regression-test design. The prompt supplies the creation and update logic and identifies the application's lifetime.

**Response and decision.** Hold the wall clock constant, add two distinguishable titles, toggle one, and check the other row. If both rows exist under that condition and only the intended one changes, the prediction is falsified. Accepted that criterion and the component-local counter. Used Playwright's fixed-time API for the browser and a Vitest clock stub for the component. Rejected a random ID and the added global-uniqueness requirement because the rows live only for the current component instance.

**Verification.** In the original audit, BB-09 selected the second row and [WB-06 at the audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/blob/e7b71204994d2b066220b2fbe4202f4513de5f07/tests/TaskManager.test.jsx) selected the first. Both exposed the unintended update and passed after the correction. The [current WB-06](../tests/TaskManager.test.jsx) also checks the two rows in turn. [D-01](defects.md#d-01--completing-one-task-also-completes-its-neighbor) · [White-box evidence](white-box.md)

## 3 · Challenge the coverage claim and design a physical-input check

**Complete prompt**

> For an in-memory React TaskManager, our internal tests exercise statement, branch and loop paths with Vitest/jsdom. Our Chromium checks synthesize an Enter keydown with isComposing set to true. Identify what a high component coverage percentage and a passing simulated event actually establish, name the most important remaining uncertainty, and give José and Nha one concrete independent manual verification with an expected result.

**Activity and context.** Coverage interpretation and final quality assessment. The reviewer knew the component test environment, the synthetic key event and the requirement for independent team participation.

**Response and decision.** Accepted the distinction between executed instrumented paths and real keyboard behavior. The browser test proves what happens when the event carries the tested signal. The order in which a real OS/browser emits composition end and Enter can differ. The original audit proposed a Japanese candidate-selection sequence with separate expected observations after candidate confirmation and after actual submission. It remains a possible future check. Rejected any claim of physical IME compatibility until someone records that run.

**Verification.** The original audit coverage report names the two instrumented component files. BB-10 captures the intermediate draft and the subsequent row, and WB-09 separately checks key code 229. Physical input remains unverified. [Coverage scope](white-box.md) · [Partner contributions](contributions.md)

## 4 · Formatting, cleanup and requirements check (Nha Pham)

**Complete prompt**

> give me a complete to do list of deliverables based on assignment requirements. 

I pasted the full Final Project requirements in the same message.

**Activity it supported.** Formatting and cleaning up my write-ups, and checking that my work was complete and met the requirements.

**Context I gave.** The Final Project instructions, our repo link and branch (`ad361/final-qa`).

**How I used it.** I used AI to format my results into clean tables that match the rest of our docs, to clean up my wording so it was clear and easy to read, and to go through the requirements one by one to make sure my part was complete and nothing was missing.

**What I accepted, revised or rejected.**
- **Accepted:** the table layouts and the cleaned-up wording, since they matched the format José already used.
- **Revised:** I filled in my own results, environment and details. The AI only helped with the format, not what I observed.
- **Rejected:** anything I couldn't confirm myself. I checked the requirements list against our actual files before trusting it.
