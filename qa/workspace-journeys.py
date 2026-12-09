"""Verify Task Manager workflows through visible controls in isolated browser contexts."""

import argparse
import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from browser_observation import observe_until


def button(scope, name):
    return scope.get_by_role("button", name=name, exact=True)


def new_task(page):
    return page.get_by_role("textbox", name="New task", exact=True)


def add(page, *titles):
    for title in titles:
        total = button(page, "All").locator(".tm-filter-count")
        before = int(total.inner_text())
        new_task(page).fill(title)
        new_task(page).press("Enter")
        expect(total).to_have_text(str(before + 1))


def titles(page):
    return page.locator(".tm-item-title").all_text_contents()


def rows(page):
    return page.get_by_role("listitem")


def edit(page, index=0):
    button(rows(page).nth(index), "Edit").click()
    return page.get_by_role("textbox", name="Task title", exact=True)


def statuses(page):
    return page.locator(".tm-status").all_inner_texts()


def check(log, name, expected, observe):
    actual = observe_until(observe, expected)
    log.append({"checkpoint": name, "expected": expected, "actual": actual})
    if actual != expected:
        raise AssertionError(name)


def focused(locator):
    return locator.evaluate("(el) => document.activeElement === el")


def filter_counts(page):
    group = page.get_by_role("group", name="Filter tasks")
    return {name: int(button(group, name).locator(".tm-filter-count").inner_text())
            for name in ("All", "Pending", "Completed")}


def persisted(page, log):
    add(page, "Write outline", "Rehearse demo")
    button(rows(page).nth(1), "Complete").click()
    field = edit(page)
    field.fill("  Edit  slides  ")
    field.press("Enter")
    expect(page.locator(".tm-item-title").first).to_have_text("Edit slides")
    page.reload()
    expect(rows(page)).to_have_count(2)
    check(log, "Saved order and trimmed titles", ["Edit  slides", "Rehearse demo"], lambda: titles(page))
    check(log, "Individual statuses after reload", ["🕐 Pending", "✅ Completed"], lambda: statuses(page))
    check(log, "Saved global summary", "1 of 2 tasks completed", lambda: page.locator(".tm-summary").inner_text())


def edit_validation(page, log):
    add(page, "Agenda")
    field = edit(page)
    check(log, "Edit moves focus to the prefilled input", ["Agenda", True], lambda: [field.input_value(), focused(field)])
    field.fill("   ")
    button(rows(page).first, "Save").click()
    check(log, "Blank title keeps editor open and displays an error", [True, True],
          lambda: [field.is_visible(), page.get_by_role("alert").is_visible()])
    field.fill("Uncommitted")
    field.press("Escape")
    check(log, "Escape preserves original and returns focus", [["Agenda"], True],
          lambda: [titles(page), focused(button(rows(page).first, "Edit"))])
    field = edit(page)
    field.fill("Another draft")
    button(rows(page).first, "Cancel").click()
    check(log, "Cancel discards draft", ["Agenda"], lambda: titles(page))
    field = edit(page)
    field.fill("  R  ")
    field.press("Enter")
    check(log, "One-character boundary saves, then returns focus", [["R"], True],
          lambda: [titles(page), focused(button(rows(page).first, "Edit"))])


def composition(page, log):
    add(page, "Draft")
    field = edit(page)
    field.fill("議事録")
    field.dispatch_event("compositionstart")
    field.dispatch_event("keydown", {"key": "Enter", "code": "Enter", "isComposing": True})
    check(log, "Candidate confirmation leaves composing editor open", "議事録", lambda: field.input_value())
    field.dispatch_event("keydown", {"key": "Escape", "code": "Escape", "isComposing": True})
    check(log, "Composing Escape keeps the draft", "議事録", lambda: field.input_value())
    field.dispatch_event("compositionend", {"data": "議事録"})
    field.press("Enter")
    check(log, "Ordinary Enter commits the final candidate to a single row", ["議事録"], lambda: titles(page))


def filtering(page, log):
    add(page, "Outline", "Slides", "Demo")
    button(rows(page).nth(1), "Complete").click()
    button(page, "Completed").click()
    check(log, "Completed filter shows only Slides", [["Slides"], "true"],
          lambda: [titles(page), button(page, "Completed").get_attribute("aria-pressed")])
    check(log, "Filtered list retains global totals", {"All": 3, "Pending": 2, "Completed": 1}, lambda: filter_counts(page))
    check(log, "Global progress while one of three rows is visible", "1 of 3 tasks completed",
          lambda: page.locator(".tm-summary").inner_text())
    button(rows(page).first, "Undo").click()
    check(log, "No matches distinguishes the empty filter from an empty workspace",
          [[], True, "0 of 3 tasks completed"],
          lambda: [titles(page), page.get_by_text("No completed tasks.", exact=True).is_visible(),
           page.locator(".tm-summary").inner_text()])
    button(page, "Pending").click()
    check(log, "Pending preserves original order", ["Outline", "Slides", "Demo"], lambda: titles(page))
    check(log, "Live counts track the reverse transition", {"All": 3, "Pending": 3, "Completed": 0}, lambda: filter_counts(page))


def restore(page, log):
    add(page, "Alpha", "Bravo", "Charlie")
    button(rows(page).nth(1), "Complete").click()
    button(rows(page).nth(1), "Delete").click()
    check(log, "Only the chosen row disappears", ["Alpha", "Charlie"], lambda: titles(page))
    undo = button(page, "Undo deletion")
    check(log, "Keyboard focus moves to Undo deletion", True, lambda: focused(undo))
    add(page, "Delta")
    undo.press("Enter")
    check(log, "Undo restores original position despite later addition",
          ["Alpha", "Bravo", "Charlie", "Delta"], lambda: titles(page))
    check(log, "Restored completion and global counts", [["🕐 Pending", "✅ Completed", "🕐 Pending", "🕐 Pending"],
          {"All": 4, "Pending": 3, "Completed": 1}], lambda: [statuses(page), filter_counts(page)])
    check(log, "One-shot undo returns focus to current filter", [0, True], lambda: [undo.count(), focused(button(page, "All"))])
    page.reload()
    expect(rows(page)).to_have_count(4)
    check(log, "Restoration persists", ["Alpha", "Bravo", "Charlie", "Delta"], lambda: titles(page))


def duplicates(page, log):
    add(page, "Review", "Review", "Finish")
    button(rows(page).nth(1), "Complete").click()
    field = edit(page, 1)
    field.fill("Review slides")
    field.press("Enter")
    check(log, "Renaming the completed duplicate leaves its sibling pending",
          [["Review", "Review slides", "Finish"], ["🕐 Pending", "✅ Completed", "🕐 Pending"]],
          lambda: [titles(page), statuses(page)])
    button(rows(page).first, "Delete").click()
    button(rows(page).last, "Delete").click()
    button(page, "Undo deletion").click()
    check(log, "Only the last deletion is restored", ["Review slides", "Finish"], lambda: titles(page))
    check(log, "Undo is consumed after restoring the last deletion", 0, lambda: button(page, "Undo deletion").count())
    page.reload()
    expect(rows(page)).to_have_count(2)
    check(log, "Persisted survivors", ["Review slides", "Finish"], lambda: titles(page))


def small_keyboard(page, log):
    page.set_viewport_size({"width": 320, "height": 640})
    add(page, "Keyboard workflow")
    action = button(rows(page).first, "Edit")
    # Reach the action by traversing the document's actual tab order.
    for _ in range(12):
        page.keyboard.press("Tab")
        if focused(action):
            break
    check(log, "Tab reaches Edit on a narrow viewport", True, lambda: focused(action))
    page.keyboard.press("Enter")
    field = page.get_by_role("textbox", name="Task title")
    check(log, "Activating Edit by keyboard focuses the draft", True, lambda: focused(field))
    rects = rows(page).first.locator("input, button").evaluate_all(
        "(els) => els.map(el => {const r = el.getBoundingClientRect(); "
        "return r.width > 0 && r.left >= -1 && r.right <= document.documentElement.clientWidth + 1;})")
    check(log, "All visible editor controls fit the 320 CSS pixel viewport", True, lambda: bool(rects) and all(rects))
    page.keyboard.press("Escape")
    check(log, "Escape returns to Edit without changing the visible title", [True, ["Keyboard workflow"]],
          lambda: [focused(action), titles(page)])


def two_tabs(page, log):
    second = page.context.new_page()
    second.goto(page.url)
    new_task(second).wait_for()
    add(page, "One shared task")
    expect(second.locator(".tm-item-title")).to_have_text(["One shared task"])
    check(log, "Second open tab receives new row", ["One shared task"], lambda: titles(second))
    button(rows(second).first, "Complete").click()
    expect(page.locator(".tm-status")).to_have_text(["✅ Completed"])
    check(log, "Originating tab receives status change", ["✅ Completed"], lambda: statuses(page))
    button(rows(page).first, "Delete").click()
    expect(rows(second)).to_have_count(0)
    check(log, "Second tab displays overall empty state after deletion", True,
          lambda: second.get_by_text("No tasks yet. Add your first task.", exact=True).is_visible())


def unreadable_storage(page, log):
    key = "ad361.task-manager.v1"
    corrupt = "{unfinished workspace"
    page.evaluate("([key, raw]) => localStorage.setItem(key, raw)", [key, corrupt])
    page.reload()
    add(page, "Session draft")
    check(log, "Session-only persistence is explained on screen", True,
          lambda: page.get_by_text("Changes last only in this tab.", exact=False).is_visible())
    field = edit(page)
    field.fill("Session revision")
    field.press("Enter")
    button(rows(page).first, "Complete").click()
    check(log, "Session continues with edited text and status",
          [["Session revision"], ["✅ Completed"]], lambda: [titles(page), statuses(page)])
    check(log, "Unreadable original remains byte-for-byte intact", corrupt,
          lambda: page.evaluate("(key) => localStorage.getItem(key)", key))


def concurrent_add(page, log):
    second = page.context.new_page()
    second.goto(page.url)
    new_task(page).fill("From A")
    new_task(second).fill("From B")
    # Hold the origin's task lock to stage both real UI submissions before either can write.
    # Inspect only the browser lock queue, never React state or persisted task objects.
    key = "ad361.task-manager.v1"
    page.evaluate("""key => new Promise(acquired => {
        navigator.locks.request(key, () => new Promise(release => {
            window.releaseTestLock = release;
            acquired();
        }));
    })""", key)
    try:
        button(page, "Add Task").click()
        button(second, "Add Task").click()
        page.wait_for_function("async key => (await navigator.locks.query()).pending.filter(l => l.name === key).length === 2", arg=key)
    finally:
        page.evaluate("() => window.releaseTestLock()")
    expect(rows(page)).to_have_count(2)
    expect(rows(second)).to_have_count(2)
    check(log, "Both queued submissions survive in each tab",
          [["From A", "From B"], ["From A", "From B"]], lambda: [sorted(titles(page)), sorted(titles(second))])
    button(rows(second).filter(has_text="From B"), "Complete").click()
    target = rows(page).filter(has_text="From B").locator(".tm-status")
    expect(target).to_have_text("✅ Completed")

    def submission_statuses():
        return [rows(page).filter(has_text=name).locator(".tm-status").inner_text() for name in ("From A", "From B")]

    expected = ["🕐 Pending", "✅ Completed"]
    check(log, "Each concurrent submission has independent status", expected, submission_statuses)
    page.reload()
    expect(rows(page)).to_have_count(2)
    check(log, "Reload preserves both submissions and their independent status", expected, submission_statuses)


def removed_draft(page, log):
    add(page, "Original task")
    second = page.context.new_page()
    second.goto(page.url)
    field = edit(page)
    field.fill("Uncommitted rename")
    button(rows(second).first, "Delete").click()
    expect(rows(page)).to_have_count(0)
    add(second, "Replacement task")
    expect(rows(page)).to_have_count(1)
    check(log, "Replacement cannot inherit the remote task's unsaved editor",
          [0, ["Replacement task"]], lambda: [page.get_by_role("textbox", name="Task title", exact=True).count(), titles(page)])
    page.reload()
    expect(rows(page)).to_have_count(1)
    check(log, "Only the replacement survived", ["Replacement task"], lambda: titles(page))


def add_while_filtered(page, log):
    add(page, "Already complete")
    button(rows(page).first, "Complete").click()
    button(page, "Completed").click()
    add(page, "New pending task")
    check(log, "Completed stays selected and still shows only the completed task",
          ["true", ["Already complete"]], lambda: [button(page, "Completed").get_attribute("aria-pressed"), titles(page)])
    check(log, "Notice locates the newly created task", True,
          lambda: page.get_by_text("Added “New pending task” to Pending.", exact=True).is_visible())
    button(page, "Show pending tasks").click()
    check(log, "Notice opens Pending and focuses that filter", [["New pending task"], True],
          lambda: [titles(page), focused(button(page, "Pending"))])


CASES = [
    ("WF-01", "Reload a renamed and partially completed list", persisted),
    ("WF-02", "Validate, cancel and commit a title using keyboard and buttons", edit_validation),
    ("WF-03", "Confirm an IME candidate while renaming a task", composition),
    ("WF-04", "Filter a mixed list and transition the last matching row", filtering),
    ("WF-05", "Undo deletion after another addition and reload", restore),
    ("WF-06", "Keep duplicate tasks independent across rename and successive deletes", duplicates),
    ("WF-07", "Edit and cancel with a keyboard on a 320 px viewport", small_keyboard),
    ("WF-08", "Synchronize create, complete and delete between two open tabs", two_tabs),
    ("WF-09", "Preserve unreadable saved data while continuing in memory", unreadable_storage),
    ("WF-10", "Queue two simultaneous tab submissions on the browser lock", concurrent_add),
    ("WF-11", "Delete an actively edited task from another tab and add its replacement", removed_draft),
    ("WF-12", "Find a new pending task added from the Completed filter", add_while_filtered),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5173")
    parser.add_argument("--browser", choices=["chromium", "firefox"], default="chromium")
    parser.add_argument("--browser-executable")
    parser.add_argument("--case", choices=[case[0] for case in CASES])
    parser.add_argument("--label", default="local production build")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    cases = []
    with sync_playwright() as playwright:
        browser = getattr(playwright, args.browser).launch(executable_path=args.browser_executable)
        browser_version = browser.version
        for scenario, title, act in CASES:
            if args.case and args.case != scenario:
                continue
            context = browser.new_context(reduced_motion="reduce")
            context.set_default_timeout(4000)
            result = {"id": scenario, "test": title, "checkpoints": []}
            try:
                page = context.new_page()
                page.goto(args.url)
                new_task(page).wait_for()
                act(page, result["checkpoints"])
                result["status"] = "PASS"
            except Exception as exc:
                result["status"] = "FAIL"
                result["error"] = str(exc)
                print(result["error"])
            finally:
                context.close()
            cases.append(result)
            print(f'{result["status"]:4}  {scenario}  {title}', flush=True)
        browser.close()
    passed = sum(case["status"] == "PASS" for case in cases)
    print(f"{passed}/{len(cases)} passed")
    if args.output:
        report = {"build": args.label, "executed_utc": datetime.now(timezone.utc).isoformat(),
                  "engine": args.browser, "browser_version": browser_version,
                  "playwright": version("playwright"), "platform": platform.system(),
                  "executed": len(cases), "passed": passed, "cases": cases}
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return int(passed != len(cases))


if __name__ == "__main__":
    raise SystemExit(main())
