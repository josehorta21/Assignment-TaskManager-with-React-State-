"""Check that the downloadable app works from disk with HTTP access disabled."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--chromium-executable")
parser.add_argument("--file", type=Path, default=ROOT / "dist/task-manager-demo.html")
args = parser.parse_args()

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=args.chromium_executable,
                                         args=["--no-sandbox"])
    context = browser.new_context(offline=True)
    page = context.new_page()
    external_requests = []
    uncaught_errors = []
    page.on("request", lambda req: external_requests.append(req.url)
            if req.url.startswith(("http://", "https://")) else None)
    page.on("pageerror", lambda exc: uncaught_errors.append(str(exc)))
    page.goto(args.file.resolve().as_uri())
    draft = page.get_by_role("textbox", name="New task")
    for title in ("Outline", "Slides"):
        draft.fill(title)
        draft.press("Enter")
    slides = page.get_by_role("listitem").filter(has_text="Slides")
    slides.get_by_role("button", name="Complete", exact=True).click()
    expect(page.get_by_text("1 of 2 tasks completed", exact=True)).to_be_visible()
    page.get_by_role("button", name="Pending", exact=True).click()
    outline = page.get_by_role("listitem").filter(has_text="Outline")
    outline.get_by_role("button", name="Edit", exact=True).click()
    editor = page.get_by_role("textbox", name="Task title")
    editor.fill("Review outline")
    editor.press("Enter")
    page.get_by_role("button", name="Delete", exact=True).click()
    page.get_by_role("button", name="Undo deletion", exact=True).click()
    expect(page.get_by_role("listitem")).to_have_count(1)
    expect(page.get_by_role("listitem")).to_contain_text("Review outline")
    page.reload()
    expect(page.get_by_role("listitem")).to_have_count(2)
    expect(page.get_by_text("1 of 2 tasks completed", exact=True)).to_be_visible()
    assert not external_requests, f"External requests: {external_requests}"
    assert not uncaught_errors, f"Browser errors: {uncaught_errors}"
    print("PASS: opened from disk offline, added two tasks, completed, filtered, renamed, "
          "deleted, restored and reloaded. Zero HTTP(S) requests or page errors.")
    browser.close()
