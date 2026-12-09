"""Exercise the running Task Manager through the browser and record its visible state."""

import argparse
import json
import platform
import re
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_observation import observe_until


EMPTY_MESSAGES = re.compile(r"^No tasks yet\. (?:Add one above!|Add your first task\.)$")
SUMMARY_TEXT = re.compile(r"^\d+ of \d+ tasks? completed$")


def state(page):
    """Read user-visible labels, titles and controls. Never inspect React state."""
    summary = page.get_by_text(SUMMARY_TEXT)
    items = []
    for item in page.get_by_role("listitem").all():
        items.append({
            "title": item.locator(".tm-item-title").text_content(),
            "status": item.locator(".tm-status").inner_text(),
            "action": item.get_by_role("button", name=re.compile(r"^(Complete|Undo)$")).inner_text(),
        })
    return {
        "items": items,
        "summary": summary.inner_text() if summary.count() else None,
        "empty_message": page.get_by_text(EMPTY_MESSAGES).is_visible(),
        "input": page.get_by_role("textbox").input_value(),
    }


def pending(title):
    return {"title": title, "status": "🕐 Pending", "action": "Complete"}


def complete(title):
    return {"title": title, "status": "✅ Completed", "action": "Undo"}


def expected(items=(), summary=None, draft=""):
    return {"items": list(items), "summary": summary, "empty_message": not items, "input": draft}


def add(page, title, by="click"):
    box = page.get_by_role("textbox")
    box.fill(title)
    if by == "click":
        page.get_by_role("button", name="Add Task").click()
    else:
        box.press("Enter")


def not_enter(page):
    page.get_by_role("textbox").fill("draft")
    page.get_by_role("textbox").press("ArrowLeft")


def toggle_twice(page):
    add(page, "Ship")
    page.get_by_role("button", name="Complete", exact=True).click()
    first = observe_until(lambda: state(page), expected([complete("Ship")], "1 of 1 task completed"))
    page.get_by_role("button", name="Undo", exact=True).click()
    return [first, observe_until(lambda: state(page), expected([pending("Ship")], "0 of 1 task completed"))]


def toggle_second(page, first_title, second_title):
    add(page, first_title)
    add(page, second_title)
    page.get_by_role("listitem").nth(1).get_by_role("button", name="Complete", exact=True).click()


def frozen_clock(page):
    # Browser environment only. Timers still run; wall-clock reads have identical timestamps.
    page.clock.set_fixed_time(datetime(2026, 1, 1, tzinfo=timezone.utc))
    toggle_second(page, "Outline", "Slides")


def confirm_input(page):
    box = page.get_by_role("textbox")
    box.fill("下書き")
    box.dispatch_event("compositionstart")
    box.dispatch_event("keydown", {"key": "Enter", "code": "Enter", "isComposing": True})
    during = observe_until(lambda: state(page), expected(draft="下書き"))
    box.dispatch_event("compositionend", {"data": "下書き"})
    box.press("Enter")
    return [during, observe_until(lambda: state(page), expected([pending("下書き")], "0 of 1 task completed"))]


CASES = [
    ("BB-01", "Fresh launch", lambda p: None, expected()),
    ("BB-02", "Empty string, click Add Task", lambda p: add(p, ""), expected()),
    ("BB-03", "Three spaces, press Enter", lambda p: add(p, "   ", "enter"), expected(draft="   ")),
    ("BB-04", "One character, press Enter", lambda p: add(p, "A", "enter"),
     expected([pending("A")], "0 of 1 task completed")),
    ("BB-05", "Surrounding and internal spaces, click Add Task", lambda p: add(p, "  study  notes  "),
     expected([pending("study  notes")], "0 of 1 task completed")),
    ("BB-06", "ArrowLeft while editing", not_enter, expected(draft="draft")),
    ("BB-07", "Complete a row and undo it", toggle_twice,
     [expected([complete("Ship")], "1 of 1 task completed"), expected([pending("Ship")], "0 of 1 task completed")]),
    ("BB-08", "Complete the second of two equal titles", lambda p: toggle_second(p, "Read", "Read"),
     expected([pending("Read"), complete("Read")], "1 of 2 tasks completed")),
    ("BB-09", "Complete the second of two distinct tasks with the same clock reading", frozen_clock,
     expected([pending("Outline"), complete("Slides")], "1 of 2 tasks completed")),
    ("BB-10", "Confirm input composition, then submit with ordinary Enter", confirm_input,
     [expected(draft="下書き"), expected([pending("下書き")], "0 of 1 task completed")]),
]


def collision_capture(browser, url, output):
    page = browser.new_page(viewport={"width": 960, "height": 680}, device_scale_factor=1.5)
    try:
        page.goto(url)
        frozen_clock(page)
        page.mouse.move(15, 15)
        page.locator(".tm-container").screenshot(path=str(output), animations="disabled")
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5173")
    parser.add_argument("--browser", choices=("chromium", "firefox"), default="chromium")
    parser.add_argument("--browser-executable", help="Optional path to a compatible browser executable")
    parser.add_argument("--case", choices=[case[0] for case in CASES], help="Run a single case")
    parser.add_argument("--label", default="local", help="Identify the build served at --url")
    parser.add_argument("--output", type=Path, help="Optional machine-readable report")
    parser.add_argument("--screenshot", type=Path, help="Optional cropped PNG of the BB-09 result")
    args = parser.parse_args()
    rows = []
    with sync_playwright() as playwright:
        engine = getattr(playwright, args.browser)
        browser = engine.launch(executable_path=args.browser_executable)
        browser_version = browser.version
        for case_id, title, act, oracle in CASES:
            if args.case and args.case != case_id:
                continue
            page = browser.new_page()
            try:
                page.goto(args.url)
                page.get_by_role("textbox").wait_for()
                observations = act(page)
                actual = observe_until(lambda: state(page), oracle) if observations is None else observations
                status = "PASS" if actual == oracle else "FAIL"
            except Exception as exc:
                actual = {"execution_error": str(exc)}
                status = "ERROR"
            finally:
                page.close()
            rows.append({"case": case_id, "test": title, "expected": oracle, "actual": actual, "status": status})
            print(f"{status:5} {case_id}  {title}")
            if status != "PASS":
                print("      observed", json.dumps(actual, ensure_ascii=False))
        if args.screenshot:
            collision_capture(browser, args.url, args.screenshot)
        browser.close()
    passed = sum(row["status"] == "PASS" for row in rows)
    print(f"{passed}/{len(rows)} passed")
    if args.output:
        report = {
            "build": args.label, "executed_utc": datetime.now(timezone.utc).isoformat(),
            "browser": f"{args.browser.capitalize()} {browser_version}", "platform": f"{platform.system()} {platform.machine()}",
            "python": platform.python_version(), "playwright": version("playwright"),
            "passed": passed, "executed": len(rows), "cases": rows,
        }
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return int(passed != len(rows))


if __name__ == "__main__":
    raise SystemExit(main())
