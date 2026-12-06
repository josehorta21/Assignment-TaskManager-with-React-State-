"""Compare the browser with an independent model after each generated action."""

import argparse
import json
import random
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_observation import observe_until


DEFAULT_SEEDS = [361, 2026, 51423]
# Each pair is (typed input, expected visible title). None means no new row.
TITLES = [("Plan", "Plan"), ("  Plan  ", "Plan"), ("R", "R"),
          ("Peer  review", "Peer  review"), ("  Café  ", "Café")]
INVALID = [("", None), (" ", None), ("   ", None)]


def expected_view(titles, completed, draft):
    rows = [
        [title, "✅ Completed", "Undo"] if index in completed
        else [title, "🕐 Pending", "Complete"]
        for index, title in enumerate(titles)
    ]
    count = len(titles)
    noun = "task" if count == 1 else "tasks"
    return {
        "rows": rows,
        "summary": f"{len(completed)} of {count} {noun} completed" if count else None,
        "empty": count == 0,
        "draft": draft,
    }


def read_view(page):
    # Snapshot the UI only. Read all rows together so large lists remain cheap to check.
    return page.evaluate("""() => ({
        rows: Array.from(document.querySelectorAll('li.tm-item'), row => [
            row.querySelector('.tm-item-title').textContent,
            row.querySelector('.tm-status').innerText,
            row.querySelector('.tm-toggle-button').innerText
        ]),
        summary: document.querySelector('.tm-summary')?.innerText ?? null,
        empty: Array.from(document.querySelectorAll('p')).some(
            p => ['No tasks yet. Add one above!', 'No tasks yet. Add your first task.'].includes(p.innerText)),
        draft: document.querySelector('.tm-input').value
    })""")


def actions(rng, titles, completed, steps):
    # Force duplicate-row selection, each submission control, and an Undo on every seed.
    yield ("enter", "   ", None)
    yield ("click", "Plan", "Plan")
    yield ("enter", "  Plan  ", "Plan")
    yield ("complete", 1)
    yield ("undo", 1)
    for _ in range(steps - 5):
        pending = [i for i in range(len(titles)) if i not in completed]
        choices = ["add", "invalid"]
        if pending:
            choices.extend(["complete", "complete"])
        if completed:
            choices.extend(["undo", "undo"])
        action = rng.choice(choices)
        if action in ("add", "invalid"):
            typed, normalized = rng.choice(TITLES if action == "add" else INVALID)
            yield (rng.choice(["click", "enter"]), typed, normalized)
        elif action == "complete":
            yield (action, rng.choice(pending))
        else:
            yield (action, rng.choice(sorted(completed)))


def run_seed(browser, args, seed):
    titles = []
    completed = set()
    draft = ""
    counts = Counter()
    trace = []
    result = {"seed": seed, "actions_verified": 0, "counts": counts, "trace": trace}
    page = browser.new_page()
    step = 0
    try:
        page.set_default_timeout(4000)
        page.goto(args.url)
        box = page.get_by_role("textbox")
        box.wait_for()
        expected = expected_view(titles, completed, draft)
        actual = observe_until(lambda: read_view(page), expected)
        if actual != expected:
            raise AssertionError("Initial state mismatch")
        for step, action in enumerate(actions(random.Random(seed), titles, completed, args.steps), 1):
            kind = action[0]
            if kind in ("click", "enter"):
                typed, normalized = action[1:]
                trace.append([kind, typed])
                box.fill(typed)
                if kind == "click":
                    page.get_by_role("button", name="Add Task", exact=True).click()
                else:
                    box.press("Enter")
                draft = typed if normalized is None else ""
                if normalized is None:
                    counts["invalid submission"] += 1
                else:
                    counts["add"] += 1
                    if normalized in titles:
                        counts["add with repeated title"] += 1
                    titles.append(normalized)
            else:
                index = action[1]
                trace.append([kind, index])
                row = page.get_by_role("listitem").nth(index)
                row.get_by_role("button", name="Complete" if kind == "complete" else "Undo",
                                exact=True).click()
                if kind == "complete":
                    completed.add(index)
                else:
                    completed.remove(index)
                counts[kind] += 1
            expected = expected_view(titles, completed, draft)
            actual = observe_until(lambda: read_view(page), expected)
            if actual != expected:
                raise AssertionError("Visible state disagrees with model")
            result["actions_verified"] += 1
        result["status"] = "PASS"
    except AssertionError as error:
        result.update(status="FAIL", step=step, reason=str(error), expected=expected, actual=actual)
    except Exception as error:
        result.update(status="ERROR", step=step, reason=str(error))
    finally:
        page.close()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5173")
    parser.add_argument("--label", default="local", help="Identify the build served at --url")
    parser.add_argument("--seed", type=int, action="append", help="repeat for multiple seeds")
    parser.add_argument("--steps", type=int, default=35)
    parser.add_argument("--browser-executable", help="path to a local Chromium installation")
    parser.add_argument("--output", type=Path, help="optional JSON evidence file")
    args = parser.parse_args()
    if args.steps < 5:
        parser.error("--steps must allow at least the five fixed opening actions")
    seeds = args.seed or DEFAULT_SEEDS
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser_executable)
        report = {
            "build": args.label, "executed_utc": datetime.now(timezone.utc).isoformat(),
            "browser": f"Chromium {browser.version}", "playwright": version("playwright"),
            "steps_per_seed": args.steps,
            "replay": "python qa/state-model.py --steps " + str(args.steps)
                      + "".join(f" --seed {seed}" for seed in seeds),
            "runs": [run_seed(browser, args, seed) for seed in seeds],
        }
        browser.close()
    for run in report["runs"]:
        print(f'{run["status"]} seed {run["seed"]}: {run["actions_verified"]}/{args.steps} actions')
        if run["status"] != "PASS":
            print(json.dumps(run, ensure_ascii=False))
    if args.output:
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return int(any(run["status"] != "PASS" for run in report["runs"]))


if __name__ == "__main__":
    raise SystemExit(main())
