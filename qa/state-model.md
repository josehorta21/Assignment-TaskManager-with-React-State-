# Model-based browser testing

This report records the [original audit milestone](https://github.com/josehorta21/Assignment-TaskManager-with-React-State-/tree/e7b71204994d2b066220b2fbe4202f4513de5f07). For the redesigned study workspace, see the [current verification and evidence](workspace-release.md).

A user can enter the same title twice and complete either row independently. A completion count alone could look correct even if the app changed the wrong row. The model compares the entire ordered task list after every action in a sequence.

## Design

The Python model stores expected titles in insertion order and a set of completed row positions. Each title fixture supplies its intended display text explicitly. The model never reads the component, task IDs or React state. Playwright drives the textbox and buttons in Chromium. After each action the script checks the title, status and next available button on **every** row, the exact summary text, the empty message and the current draft.

Each seed starts in a fresh page. A five-action opening submits whitespace, adds two identically titled rows through different controls, completes only the second one and undoes it. A seeded generator then mixes valid and invalid submissions with Complete and Undo on eligible rows. Titles include a one-character boundary, surrounding spaces, internal spaces and accented text. The generator and model choose from expected positions, independently of the browser's output.

## Recorded run

| Seed | Adds | Invalid submissions | Complete | Undo | State comparisons passed |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 361 | 8 | 7 | 11 | 9 | 35 / 35 |
| 2026 | 9 | 5 | 12 | 9 | 35 / 35 |
| 51423 | 10 | 5 | 11 | 9 | 35 / 35 |
| **Total** | **27** | **17** | **34** | **27** | **105 / 105** |

Eighteen of the 27 accepted adds repeated an existing title. All three initial empty-state checks also passed. The results cover these finite traces in Chromium 158.0.8127.0. They do not establish behavior with physical input methods or other browser engines.

## Replay

From the repository root, install the app and the browser harness, then start the app.

```bash
npm ci
python -m venv .venv
source .venv/bin/activate
python -m pip install -r qa/black-box-requirements.txt
python -m playwright install chromium
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

In a second terminal from the same directory, run all three seeds or isolate one.

```bash
source .venv/bin/activate
python qa/state-model.py --steps 35 --seed 361 --seed 2026 --seed 51423
python qa/state-model.py --steps 35 --seed 2026 --output /tmp/task-manager-seed-2026.json
```

Use `--url` to select another local server and `--browser-executable` to select an installed Chromium binary. The runner returns a nonzero status on a mismatch or execution error. The [recorded JSON](evidence/state-model-final.json) contains each action in order. Toggle positions are zero-based. A failed comparison reports the step and both full views, making it possible to replay the divergent prefix.
